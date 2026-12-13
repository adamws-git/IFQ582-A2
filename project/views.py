from flask import ( 
    Blueprint, render_template, redirect, url_for, flash, session, abort
    )
from werkzeug.security import generate_password_hash, check_password_hash

from .forms import RegisterForm, LoginForm, AccessRequest
from .models import get_user_by_email, create_user, pull_collections, collection_count, get_item_by_id, submit_access_request
from .models import get_collection_by_id, get_public_items_by_collection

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
            session["email"] = user["email"]
            session["firstName"] = user["firstName"]
            flash("Welcome back, " + user["firstName"] + "!", "success")
            return redirect(url_for("main.index"))
        flash("Invalid email or password", "error")
    return render_template("login.html", form=form)

@bp.route("/collections")
def collections():
    collection_data = pull_collections()
    return render_template(
        "collections.html",
        collections=collection_data
    )

@bp.route("/collections/<int:collectionID>")
def collection_items(collectionID):
    collection = get_collection_by_id(collectionID)
    if collection is None:
        abort(404)
    items = get_public_items_by_collection(collectionID)
    return render_template("collection-items.html", collection=collection, items=items)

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
