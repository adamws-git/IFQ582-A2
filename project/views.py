from functools import wraps

from flask import ( 
    Blueprint, render_template, redirect, url_for, flash, session, abort
    )
from werkzeug.security import generate_password_hash, check_password_hash

from .forms import RegisterForm, LoginForm, AccessRequest, CommentForm
from .models import (get_user_by_email, get_user_roles, create_user, pull_collections, collection_count, 
                     get_item_by_id, get_item_record, get_item_communities, get_user_item_communities,
                     get_comments, submit_access_request, add_comment)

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

from .collection_routes import register_collection_routes
register_collection_routes(bp)

@bp.route("/item/<int:itemID>", methods=["GET", "POST"])
def item(itemID):

    item = get_item_by_id(itemID)

    # if the item does not exist, then return a 404
    if item is None: 
        abort(404) 

    # this builds the form functionality

    form = AccessRequest()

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
    
    return render_template("item.html", item=item, form=form)

@bp.route("/item-assessment/<int:itemID>", methods=["GET", "POST"])
@role_required("Admin", "Elder")
def item_assessment(itemID):

    item = get_item_record(itemID)
    communities = get_item_communities(itemID)
    comments = get_comments(itemID)
    comment_form = CommentForm()
    comment_form.communityID.choices = comment_choices(itemID)

    # if the item doesn't exist, return a 404
    if item is None: 
        abort(404) 

    return render_template("item-assessment.html", item=item, communities=communities,
                            comments=comments, comment_form=comment_form)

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
