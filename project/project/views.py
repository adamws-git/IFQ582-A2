"""Routes coordinate validated forms, permissions and model transactions."""
from functools import wraps
from pathlib import Path
from uuid import uuid4

from flask import (Blueprint, render_template, redirect, url_for, flash, session,
                   g, request, abort, current_app, send_file)
from werkzeug.security import generate_password_hash, check_password_hash
from . import models as db
from .forms import (RegisterForm, LoginForm, RequestForm, ItemForm, CommentForm,
                    CulturalForm, DecisionForm, RequestDecisionForm,
                    DeleteForm, RoleForm, LogoutForm)

bp = Blueprint('main', __name__)
PUBLIC_USER_ROLE_ID = db.PUBLIC

@bp.before_app_request
def load_user():
    g.user = db.get_user(session['userID']) if session.get('userID') else None
    if session.get('userID') and not g.user:
        session.clear()

@bp.app_context_processor
def common_context():
    return dict(user=getattr(g,'user',None), logout_form=LogoutForm(), status_labels=db.STATUS_LABELS)

def roles_required(*roles):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if not g.user:
                flash('Please log in to continue.', 'info')
                # Only locally generated return targets are accepted at login.
                return redirect(url_for('main.login', next=request.path))
            if roles and g.user['roleID'] not in roles:
                abort(403)
            return view(*args, **kwargs)
        return wrapped
    return decorator

def item_or_404(item_id):
    item = db.get_item(item_id)
    if not item:
        abort(404)
    if item['effectiveStatus']==db.PENDING and not db.may_read_internal(g.user,item):
        abort(404)
    return item

def assessment_item(item_id):
    item = db.get_item(item_id)
    if not item:
        abort(404)
    if not db.reviewer_communities(g.user,item):
        abort(403)
    return item

def checked_write(action):
    try:
        return action()
    except PermissionError:
        abort(403)
    except LookupError:
        abort(404)
    except ValueError as error:
        flash(str(error), 'warning')
        return None

@bp.route('/')
def index():
    filters = {key: request.args.get(key,'').strip() for key in ('search','collection','community','access','format_name')}
    items = db.list_items(g.user, **filters)
    for item in items:
        item['image_available'] = bool(item['can_read_full'] and image_path(item))
    choices = db.lookups()
    # Filter options are drawn from visible records, never pending secret formats.
    formats = sorted({i['format'] for i in db.list_items(g.user) if i['format']})
    return render_template('index.html', items=items, filters=filters, choices=choices, formats=formats)

@bp.route('/register', methods=['GET','POST'])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        try:
            db.create_user(PUBLIC_USER_ROLE_ID, form.firstName.data, form.lastName.data,
                           (form.traditionalName.data or '').strip() or None,
                           form.email.data, generate_password_hash(form.password.data))
        except Exception:
            # The unique DB constraint also handles concurrent registrations.
            if db.get_user_by_email(form.email.data.strip().lower()):
                form.email.errors.append('That email is already registered.')
            else:
                raise
        else:
            flash('Account created. Please log in.', 'success')
            return redirect(url_for('main.login'))
    return render_template('register.html', form=form)

@bp.route('/login', methods=['GET','POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        account = db.get_user_by_email(form.email.data.strip().lower())
        if account and check_password_hash(account['password_hash'], form.password.data):
            session.clear()
            session['userID'] = account['userID']
            target = request.args.get('next','')
            # Reject external, protocol-relative and backslash redirects.
            if not target.startswith('/') or target.startswith('//') or '\\' in target:
                target = url_for('main.index')
            flash('Welcome back, '+account['firstName']+'.', 'success')
            return redirect(target)
        form.password.errors.append('Invalid email or password.')
    return render_template('login.html', form=form)

@bp.route('/logout', methods=['POST'])
@roles_required()
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('main.index'))

@bp.route('/items/<int:item_id>')
def item_details(item_id):
    item = item_or_404(item_id)
    full_access = item['effectiveStatus']==db.PUBLIC_ACCESS or db.may_read_internal(g.user,item)
    return render_template('item-details.html', item=item, full_access=full_access,
                           form=RequestForm(), image_available=bool(full_access and image_path(item)),
                           can_review=bool(db.reviewer_communities(g.user,item)))

@bp.route('/items/<int:item_id>/requests', methods=['POST'])
@roles_required(db.PUBLIC)
def request_access(item_id):
    item = item_or_404(item_id)
    if item['effectiveStatus'] != db.RESTRICTED:
        abort(403)
    form = RequestForm()
    if form.validate_on_submit():
        request_id = checked_write(lambda: db.create_request(item_id,g.user['userID'],form.statement.data))
        if request_id:
            flash('Request #'+str(request_id)+' received and awaiting community assessment.', 'success')
            return redirect(url_for('main.requests'))
    return render_template('item-details.html', item=item, full_access=False,
                           image_available=False, form=form, can_review=False), 422

@bp.route('/requests')
@roles_required()
def requests():
    return render_template('requests.html', requests=db.list_requests(g.user))

@bp.route('/assessments')
@roles_required(db.ADMIN,db.ELDER)
def assessments():
    return render_template('assessments.html', items=db.list_items(g.user,workspace=True),
                           requests=db.list_requests(g.user))

@bp.route('/items/<int:item_id>/assessment', methods=['GET','POST'])
@roles_required(db.ADMIN,db.ELDER)
def assessment(item_id):
    item = assessment_item(item_id)
    allowed = db.reviewer_communities(g.user,item)
    choices = [(c['communityID'],c['name']) for c in allowed]
    comment_form = CommentForm(prefix='comment')
    cultural_form = CulturalForm(prefix='culture')
    decision_form = DecisionForm(prefix='decision')
    cultural_form.communityID.choices = decision_form.communityID.choices = choices
    active = request.form.get('action')
    forms = {'comment':comment_form,'culture':cultural_form,'decision':decision_form}
    if request.method=='POST':
        form = forms.get(active)
        if not form:
            abort(400)
        if form.validate_on_submit():
            actor = g.user['userID']
            if active=='comment':
                checked_write(lambda: db.add_comment(item_id,actor,form.body.data))
            elif active=='culture':
                checked_write(lambda: db.update_cultural_metadata(item_id,actor,form.communityID.data,
                                                                  form.traditionalName.data or '',form.communityDescription.data))
            else:
                checked_write(lambda: db.record_item_decision(item_id,actor,form.communityID.data,form.outcome.data,form.notes.data))
            flash('Review record saved.', 'success')
            return redirect(url_for('main.assessment',item_id=item_id))
    return render_template('item-assessment.html', item=item, comments=db.comments(item_id),
                           history=db.item_history(item_id), comment_form=comment_form,
                           cultural_form=cultural_form, decision_form=decision_form,
                           requests=[r for r in db.list_requests(g.user) if r['itemID']==item_id],
                           image_available=bool(image_path(item))), (422 if request.method=='POST' else 200)

@bp.route('/requests/<int:request_id>/assessment', methods=['GET','POST'])
@roles_required(db.ADMIN,db.ELDER)
def request_assessment(request_id):
    access_request = db.get_request(request_id)
    if not access_request:
        abort(404)
    item = assessment_item(access_request['itemID'])
    form = RequestDecisionForm()
    form.communityID.choices = [(c['communityID'],c['name']) for c in db.reviewer_communities(g.user,item)]
    if form.validate_on_submit():
        checked_write(lambda: db.record_request_decision(request_id,g.user['userID'],form.communityID.data,form.outcome.data,form.notes.data))
        flash('Request and item access decisions recorded. The item status follows every associated community.', 'success')
        return redirect(url_for('main.request_assessment',request_id=request_id))
    return render_template('request-assessment.html', item=item, access_request=access_request,
                           form=form, image_available=bool(image_path(item))), (422 if request.method=='POST' else 200)

def item_form_choices(form):
    choices = db.lookups()
    form.collectionID.choices = [(c['collectionID'],c['title']) for c in choices['collections']]
    form.communities.choices = [(c['communityID'],c['name']) for c in choices['communities']]
    form.protocols.choices = [(p['protocolID'],p['label']) for p in choices['protocols']]

def image_path(item):
    filename = item.get('image')
    if not filename or Path(filename).name != filename:
        return None
    for folder in (Path(current_app.instance_path)/'uploads', Path(current_app.root_path)/'sample_images'):
        path = folder/filename
        if path.is_file() and path.suffix.lower() in ('.jpg','.jpeg','.png','.webp'):
            return path
    return None

def store_image(upload):
    if not upload or not upload.filename:
        return None
    data = upload.read()
    extension = Path(upload.filename).suffix.lower()
    valid = ((extension in ('.jpg','.jpeg') and data.startswith(b'\xff\xd8\xff') and data.endswith(b'\xff\xd9'))
             or (extension=='.png' and data.startswith(b'\x89PNG\r\n\x1a\n'))
             or (extension=='.webp' and data[:4]==b'RIFF' and data[8:12]==b'WEBP'))
    if not valid or len(data)<32 or len(data)>5*1024*1024:
        raise ValueError('Choose a valid PNG, JPEG or WebP image smaller than 5 MB.')
    folder = Path(current_app.instance_path)/'uploads'
    folder.mkdir(parents=True,exist_ok=True)
    name = uuid4().hex+extension
    (folder/name).write_bytes(data)
    return name

@bp.route('/items/new', methods=['GET','POST'])
@bp.route('/items/<int:item_id>/edit', methods=['GET','POST'])
@roles_required(db.ADMIN,db.STAFF)
def edit_item(item_id=None):
    item = db.get_item(item_id) if item_id else None
    if item_id and not item:
        abort(404)
    form = ItemForm(data=item if request.method=='GET' else None)
    item_form_choices(form)
    if item and request.method=='GET':
        form.communities.data = [c['communityID'] for c in item['communities']]
        form.protocols.data = [p['protocolID'] for p in item['protocols']]
    if form.validate_on_submit():
        filename = None
        try:
            filename = store_image(form.image.data)
            values = (form.collectionID.data,form.title.data.strip(),form.description.data.strip(),
                      (form.creator.data or '').strip() or None,form.year.data,bool(form.circa.data),
                      form.format.data.strip(),filename or (item['image'] if item else None))
            saved_id = db.save_item(g.user['userID'],values,form.communities.data,form.protocols.data,item_id)
        except ValueError as error:
            if filename:
                (Path(current_app.instance_path)/'uploads'/filename).unlink(missing_ok=True)
            form.image.errors.append(str(error))
        except Exception:
            if filename:
                (Path(current_app.instance_path)/'uploads'/filename).unlink(missing_ok=True)
            raise
        else:
            flash('Item saved. Associated communities must review the updated metadata.', 'success')
            return redirect(url_for('main.item_details',item_id=saved_id))
    return render_template('item-edit.html', form=form, item=item), (422 if request.method=='POST' else 200)

@bp.route('/items/<int:item_id>/delete', methods=['GET','POST'])
@roles_required(db.ADMIN)
def delete_item(item_id):
    item = db.get_item(item_id)
    if not item:
        abort(404)
    form = DeleteForm()
    if form.validate_on_submit():
        checked_write(lambda: db.delete_item(g.user['userID'],item_id))
        flash('Item deleted.', 'success')
        return redirect(url_for('main.index'))
    return render_template('delete-item.html',item=item,form=form), (422 if request.method=='POST' else 200)

@bp.route('/items/<int:item_id>/image')
def item_image(item_id):
    item = item_or_404(item_id)
    if item['effectiveStatus'] != db.PUBLIC_ACCESS and not db.may_read_internal(g.user,item):
        abort(403)
    path = image_path(item)
    if not path:
        abort(404)
    response = send_file(path)
    response.headers['Cache-Control'] = 'private, no-store'
    response.headers['X-Content-Type-Options'] = 'nosniff'
    return response

@bp.route('/admin/users', methods=['GET'])
@roles_required(db.ADMIN)
def users():
    return render_template('users.html',accounts=db.all_users(),form=RoleForm())

@bp.route('/admin/users/<int:user_id>/role', methods=['POST'])
@roles_required(db.ADMIN)
def update_role(user_id):
    form = RoleForm()
    if form.validate_on_submit():
        checked_write(lambda: db.set_role(g.user['userID'],user_id,form.roleID.data))
    else:
        flash('Choose a valid role.', 'warning')
    return redirect(url_for('main.users'))
