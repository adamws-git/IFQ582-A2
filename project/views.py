from flask import ( 
    Blueprint, render_template, redirect, url_for, flash, session 
    )
from werkzeug.security import generate_password_hash, check_password_hash

from functools import wraps
from .forms import RegisterForm, LoginForm
from .models import get_user_by_email, get_user_roles, create_user, pull_collections, collection_count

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
        flash("Invalid email or password", "warning")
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

@bp.route("/item")
def item():
    return "Item coming soon"

@bp.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("main.index"))