from functools import wraps

from flask import ( 
    Blueprint, render_template, redirect, url_for, flash, session, abort, request, current_app
    )
from werkzeug.security import generate_password_hash, check_password_hash
from MySQLdb import Error as DatabaseError

from .forms import RegisterForm, LoginForm, AccessRequest, CommentForm
from .models import (get_user_by_email, get_user_roles, create_user, pull_collections, collection_count, 
                     get_item_by_id, get_item_record, get_item_communities, get_user_item_communities,
                     get_comments, submit_access_request, add_comment, get_item_protocols,
                     get_collection, get_collection_filters, search_collections, get_collection_items, get_decision)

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
        flash("Invalid email or password", "error")
    return render_template("login.html", form=form)

def role_required(*allowed):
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

def comment_choices(itemID):
    return [(0, "No community")] + [
        (c["communityID"], c["name"]) for c in user_communities_for(itemID)
    ]

@bp.route("/admin/users")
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

    latest = {} # create variable for latest decision
    for decision in get_decision(userID, itemID):
        if decision["communityID"] not in latest: #if no decision in there, then insert the decision (line below)
            latest[decision["communityID"]] = decision # store the communties latest decision in 'decision'

    for community in communities:
        decision = latest.get(community["communityID"]) # gets the latest decisions communityID
        if decision is None: # if no decision, False
            return False
        if decision["outcomeID"] != 2: # if the decision is not 2 (approved), then false
            return False

    return True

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

    communities = get_item_communities(itemID)
    comments = get_comments(itemID)
    comment_form = CommentForm()
    comment_form.communityID.choices = comment_choices(itemID)
    protocols = get_item_protocols(itemID)

    return render_template("item-assessment.html", item=item, communities=communities,
                            comments=comments, comment_form=comment_form,
                            protocols=protocols)

@bp.route("/item-assessment/<int:itemID>/comment", methods=["POST"])
@role_required("Admin", "Elder")
def post_comment(itemID):
    form = CommentForm()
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
        flash("There was an error with your comment submission", "error")
    return redirect(url_for("main.item_assessment", itemID=itemID))

@bp.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("main.index"))
