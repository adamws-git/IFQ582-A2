from datetime import datetime, time
from functools import wraps

from flask import (
    Blueprint, render_template, redirect, url_for, flash, session, abort, request, current_app
)
from MySQLdb import Error as DatabaseError
from werkzeug.security import generate_password_hash, check_password_hash

from .forms import (
    RegisterForm, LoginForm, AccessRequest, CommentForm, CulturalMetadataForm,
    ProtocolForm, ReleaseDecisionForm, RequestDecisionForm
)
from .models import (
    get_user_by_email, get_user_roles, create_user, pull_collections, collection_count, 
    get_item_by_id, get_item_record, get_item_communities, get_user_item_communities,
    get_comments, record_request_decision, submit_access_request, add_comment, get_item_protocols,
    get_collection, get_collection_filters, search_collections, get_collection_items, 
    update_item_community, get_decision, get_all_protocols, replace_item_protocols,
    get_decision_history, record_release_decision, get_access_requests, get_request_decisions
)

PUBLIC_USER_ROLE_ID = 4

bp = Blueprint("main", __name__)
@bp.app_template_filter("datetime")
def format_datetime(value):
    hour = value.hour % 12 or 12
    return f"{value.day} {value:%B %Y}, {hour}:{value:%M} {value:%p}".replace("AM", "am").replace("PM", "pm")

@bp.route("/")
def index():
    collections = pull_collections()
    count = collection_count()
    return render_template("index.html", collections=collections, count=count)


@bp.route("/register", methods=["GET", "POST"])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        create_user(
            PUBLIC_USER_ROLE_ID,
            form.firstName.data,
            form.lastName.data,
            form.traditionalName.data or None,
            form.email.data,
            generate_password_hash(form.password.data),
            )
        flash("Account created. Please login", "success")
        return redirect(url_for("main.login"))
    return render_template("register.html", form=form)

@bp.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = get_user_by_email(form.email.data)
        if user and check_password_hash(user["password_hash"], form.password.data):
            session.clear()
            session["userID"] = user["userID"]
            session["roles"] = get_user_roles(user["userID"])
            session["email"] = user["email"]
            session["firstName"] = user["firstName"]
            flash("Welcome back, " + user["firstName"] + "!", "success")
            return redirect(url_for("main.index"))
        flash("Invalid email or password", "danger")
    return render_template("login.html", form=form)

def role_required(*allowed): # Decorator that limits a route to users holding at least one of the given roles.
    def decorator(view):
        @wraps(view)
        def wrapped_view(*args, **kwargs):
            if not set(session.get("roles", [])) & set(allowed):
                flash("Sorry, you do not have permission to access this page.", "warning")
                return redirect(url_for("main.index"))
            return view(*args, **kwargs)
        return wrapped_view
    return decorator

def user_communities_for(itemID):
    if "Admin" in session.get("roles", []):
        return get_item_communities(itemID)
    return get_user_item_communities(session.get("userID"), itemID)

def can_assess(itemID):
    if "Admin" in session.get("roles", []) or bool(user_communities_for(itemID)):
        return True
    
def comment_choices(itemID):
    return [(0, "No community")] + [
        (c["communityID"], c["name"]) for c in user_communities_for(itemID)
    ]

def decision_choices(itemID):
    return [(c["communityID"], c["name"]) for c in user_communities_for(itemID)]

def request_outcome(decisions, community_ids):
    """Determine the overall outcome of an access request based on decisions."""
    latest = {}
    for d in decisions:  # newest first, so the first one per community is its latest
        latest.setdefault(d["communityID"], d)

    # One entry per linked community: its latest decision, or None if it hasn't decided
    per_community = [latest.get(cid) for cid in community_ids]

    if any(d and d["outcomeID"] == 3 for d in per_community):
        return "Declined"
    if not per_community or any(d is None or d["outcomeID"] == 1 for d in per_community):
        return "Under review"
    now = datetime.now()
    if any(d["expiresAt"] and d["expiresAt"] < now for d in per_community):
        return "Expired"
    return "Approved"

@bp.route("/admin/users") # This would be required to adminster changing users over time, but is not a requirement at this stage.
@role_required("Admin")
def manage_users():
    return "User management coming soon"

@bp.route("/collections")
def collections():
    return collection_catalogue()


@bp.route("/collections/<int:collectionID>")
def collection_items(collectionID):
    return collection_catalogue(collectionID)


def collection_catalogue(collectionID=None):
    """Display the catalogue or public items within one selected collection."""
    try:
        collection = get_collection(collectionID) if collectionID is not None else None
        if collectionID is not None and collection is None:
            abort(404)
        options = get_collection_filters(collectionID)
        filters = {name: request.args.get(name, "").strip() for name in ("q", "format", "community")}
        errors = []
        if any(len(request.args.getlist(name)) > 1 for name in filters):
            errors.append("Use each search or filter field only once.")
        if len(filters["q"]) > 100:
            errors.append("Search must be 100 characters or fewer.")
            filters["q"] = filters["q"][:100]
        if filters["format"] and filters["format"] not in options["formats"]:
            errors.append("Choose an item format from the list.")
        community_ids = {str(row["communityID"]) for row in options["communities"]}
        if filters["community"] and filters["community"] not in community_ids:
            errors.append("Choose a community from the list.")
        records = []
        if not errors:
            args = (filters["q"], filters["format"], int(filters["community"]) if filters["community"] else None)
            records = get_collection_items(collectionID, *args) if collection else search_collections(*args)
        return render_template(
            "collections.html", collection=collection, records=records,
            filters=filters, options=options, errors=errors,
        ), 400 if errors else 200
    except DatabaseError:
        current_app.logger.exception("Unable to load the collection catalogue")
        return render_template(
            "error.html", code=503, title="Collections temporarily unavailable",
            message="Please try again later.",
        ), 503

def decision_approved(userID, itemID): #has the user's decision to access been approved?
    communities = get_item_communities(itemID)
    if not communities: # if item has no communities, then no decision on access - returns a False
        return False

    community_ids = {c["communityID"] for c in communities} # create a list of community IDs

    return request_outcome(get_decision(userID, itemID), community_ids) == "Approved" # pass to request_outcome and return approved

def item_access(item): # can the user access an item?
    if item["statusID"] == 2: # 2 is Public status
        return "full"
    if "userID" not in session:
        return "none"

    roles = session.get("roles", []) # if user is admin, allow full access
    if "Admin" in roles:
        return "full"
    
    if "Elder" in roles and get_user_item_communities((session["userID"]), item["itemID"]): #if user community == item community, then allow access
        return "full"

    if decision_approved(session["userID"], item["itemID"]): # uf user access request approved, then return full access
        return "full"
    
    return "limited" # if none of the above true, then limited access only

@bp.route("/item/<int:itemID>", methods=["GET", "POST"])
def item(itemID):

    item = get_item_by_id(itemID)

    # if the item does not exist, then return a 404
    if item is None: 
        abort(404) 

    # access validation

    access = item_access(item)
    if access == "none":
        abort(403)

    form = AccessRequest()     # this is the form to request access, for logged in users with a limited view.

    if access == "limited":
        if form.validate_on_submit():
            if "userID" not in session:
                flash("Please log in to request access.", "info")
                return redirect(url_for("main.login"))

            submit_access_request(
                itemID,
                session["userID"],
                form.statement.data.strip()
            )
            flash("Your access request has been submitted", "success")
            return(redirect(url_for("main.item", itemID=itemID)))
        
    return render_template("item.html", item=item, form=form, access=access)

@bp.route("/item-assessment/<int:itemID>", methods=["GET", "POST"])
@role_required("Admin", "Elder")
def item_assessment(itemID):

    item = get_item_record(itemID)
    # if the item doesn't exist, return a 404
    if item is None: 
        abort(404) 

    if not can_assess(itemID): # Check access first
        flash("You don't have access to assess this item.", "warning")
        return redirect(url_for("main.index"))

    # Handle functionality built mostly in models.py
    communities = get_item_communities(itemID)
    comments = get_comments(itemID)
    comment_form = CommentForm()
    comment_form.communityID.choices = comment_choices(itemID)
    protocols = get_item_protocols(itemID)
    editable_ids = {c["communityID"] for c in user_communities_for(itemID)}
    metadata_forms = {
        c["communityID"]: CulturalMetadataForm(
            prefix=f"c{c['communityID']}",
            data={
                "traditionalName": c["traditionalName"],
                "communityDescription": c["communityDescription"],
            }
        ) for c in communities
        if c["communityID"] in editable_ids
    }

    is_admin = "Admin" in session.get("roles", [])
    protocol_form = None
    if is_admin or editable_ids:
        protocol_form = ProtocolForm(data={"protocols": [p["protocolID"] for p in protocols]})
        protocol_form.protocols.choices = protocol_choices()

    history = get_decision_history(itemID)
    decision_form = None
    choices = decision_choices(itemID)
    if choices:
        decision_form = ReleaseDecisionForm()
        decision_form.communityID.choices = choices

    requests = get_access_requests(itemID)
    decisions = get_request_decisions(itemID)
    community_ids = [c["communityID"] for c in communities]
    for r in requests:
        r["decisions"] = [d for d in decisions if d["requestID"] == r["requestID"]]
        r["overall"] = request_outcome(r["decisions"], community_ids)
        r["form"] = None
        if choices:
            r["form"] = RequestDecisionForm(prefix=f"r{r['requestID']}")
            r["form"].communityID.choices = choices

    return render_template("item-assessment.html", item=item, communities=communities,
                            comments=comments, comment_form=comment_form,
                            protocols=protocols, metadata_forms=metadata_forms,
                            protocol_form=protocol_form, history=history,
                            decision_form=decision_form, requests=requests
                        )       

@bp.route("/item-assessment/<int:itemID>/comment", methods=["POST"])
@role_required("Admin", "Elder")
def post_comment(itemID):
    if not can_assess(itemID): # Check access first
        flash("You don't have access to assess this item.", "warning")
        return redirect(url_for("main.index"))
    
    form = CommentForm() # build comment form
    form.communityID.choices = comment_choices(itemID)
    if form.validate_on_submit():
        add_comment(
            itemID,
            session["userID"],
            form.communityID.data,
            form.body.data.strip()
        )
        flash("Your comment has been posted", "success")
    else:
        flash("There was an error with your comment submission", "danger")
    return redirect(url_for("main.item_assessment", itemID=itemID))

@bp.route("/item-assessment/<int:itemID>/metadata/<int:communityID>", methods=["POST"])
@role_required("Admin", "Elder")
def update_metadata(itemID, communityID):
    if not can_assess(itemID): # Check access first
        flash("You don't have access to assess this item.", "warning")
        return redirect(url_for("main.index"))
    
    form = CulturalMetadataForm(prefix=f"c{communityID}") # Build metadata form
    allowed = {c["communityID"] for c in user_communities_for(itemID)}

    if communityID not in allowed: # Handle permissions
        flash("You don't have permission to edit that community's metadata.", "danger")
        return redirect(url_for("main.item_assessment", itemID=itemID))
    
    if form.validate_on_submit(): # Handle form submission
        update_item_community(
            itemID,
            communityID,
            (form.traditionalName.data or "").strip() or None,
            (form.communityDescription.data or "").strip() or None
        )
        flash("Cultural metadata updated", "success")
        return redirect(url_for("main.item_assessment", itemID=itemID, _anchor="metadata"))
    else:
        flash("Please check the metadata fields.", "danger")
    return redirect(url_for("main.item_assessment", itemID=itemID))

def protocol_choices(): # Manage protocols
    return [(p["protocolID"], p["label"]) for p in get_all_protocols()]

@bp.route("/item-assessment/<int:itemID>/protocols", methods=["POST"])
@role_required("Admin", "Elder")
def update_protocols(itemID):
    if not can_assess(itemID): # Check access first
        flash("You don't have access to assess this item.", "warning")
        return redirect(url_for("main.index"))

    # Handle permissions for these protocols
    is_admin = "Admin" in session.get("roles", [])
    if not is_admin and not user_communities_for(itemID):
        flash("You don't have permission to edit this item's protocols.", "danger")
        return redirect(url_for("main.item_assessment", itemID=itemID))

    # Build the form and check what was posted
    form = ProtocolForm()
    form.protocols.choices = protocol_choices()
    if not form.validate_on_submit():
        flash("There was an error updating the protocols.", "danger")
        return redirect(url_for("main.item_assessment", itemID=itemID, _anchor="metadata"))

    # Rule - Elders can add but not remove (protects against editing between communinities)
    current = {p["protocolID"] for p in get_item_protocols(itemID)}
    chosen = set(form.protocols.data)
    if not is_admin:
        chosen |= current

    # Save all
    replace_item_protocols(itemID, chosen)
    flash("Cultural protocols updated", "success")
    return redirect(url_for("main.item_assessment", itemID=itemID, _anchor="metadata"))

@bp.route("/item-assessment/<int:itemID>/decision", methods=["POST"])
@role_required("Admin", "Elder")
def record_decision(itemID):
    if not can_assess(itemID): # Check access first
        flash("You don't have access to assess this item.", "warning")
        return redirect(url_for("main.index"))
    
    form = ReleaseDecisionForm() # Build decision form
    form.communityID.choices = decision_choices(itemID)
    back = url_for("main.item_assessment", itemID=itemID, _anchor="decision")

    if not form.validate_on_submit():
        flash("Please choose a community and an outcome.", "danger")
        return redirect(back)

    notes = (form.notes.data or "").strip() or None

    if "Admin" in session.get("roles", []) and not notes: # Admins are allowed to record a decision, but they must be acting on someone's instructions
        flash("Admins must add notes saying whose decision this is.", "danger")
        return redirect(back)

    # Record the decision and notify user
    new_status = record_release_decision( 
        itemID, session["userID"], form.communityID.data, form.outcome.data, notes
    )
    status_names = {1: "Pending review", 2: "Public", 3: "Restricted"}
    flash(f"Decision recorded. The item is now {status_names[new_status]}.", "success")
    return redirect(back)

@bp.route("/item-assessment/<int:itemID>/request/<int:requestID>/decision", methods=["POST"])
@role_required("Admin", "Elder")
def decide_request(itemID, requestID):
    if not can_assess(itemID): # Check access first
        flash("You don't have access to assess this item.", "warning")
        return redirect(url_for("main.index"))
    
    back = url_for("main.item_assessment", itemID=itemID, _anchor="requests")

    # Check requestID
    if requestID not in {r["requestID"] for r in get_access_requests(itemID)}:
        flash("That access request does not belong to this item.", "danger")
        return redirect(url_for("main.item_assessment", itemID=itemID, _anchor="requests"))

    # Build form
    form = RequestDecisionForm(prefix=f"r{requestID}")
    form.communityID.choices = decision_choices(itemID)

    # Notify user on any issues with the form
    if not form.validate_on_submit():
        flash("Please choose a community and an outcome.", "danger")
        return redirect(back)

    notes = (form.notes.data or "").strip() or None

    if "Admin" in session.get("roles", []) and not notes:
        flash("Admins must add notes saying whose decision this is.", "danger")
        return redirect(back)

    if form.expiresAt.data and form.expiresAt.data < datetime.now().date():
        flash("Expiry date cannot be in the past.", "danger")
        return redirect(back)

    if form.expiresAt.data and form.outcome.data != 2:
        flash("Only an approval can have an expiry date.", "danger")
        return redirect(back)

    expires_at = None
    if form.expiresAt.data:
        expires_at = datetime.combine(form.expiresAt.data, time(23, 59, 59))

    record_request_decision(
        requestID, session["userID"], form.communityID.data,
        form.outcome.data, notes, expires_at
    )
    flash("Decision recorded.", "success")
    return redirect(back)

@bp.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("main.index"))
