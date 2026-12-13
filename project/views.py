from functools import wraps

from flask import ( 
    Blueprint, render_template, redirect, url_for, flash, session, abort
    )
from werkzeug.security import generate_password_hash, check_password_hash

from .forms import RegisterForm, LoginForm, AccessRequest
from .models import get_user_by_email, get_user_roles, create_user, pull_collections, collection_count, get_item_by_id, submit_access_request

PUBLIC_USER_ROLE_ID = 4

bp = Blueprint("main", __name__)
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

@bp.route("/admin/users")
@role_required("Admin")
def manage_users():
    return "User management coming soon"

@bp.route("/collections")
def collections():
    return "Collections coming soon"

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

@bp.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("main.index"))