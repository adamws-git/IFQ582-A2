"""Routes for public discovery and staff collection management."""
from functools import wraps
from pathlib import Path
import re
from flask import abort, current_app, flash, redirect, render_template, request, session, url_for
from flask_wtf import FlaskForm
from wtforms import BooleanField, HiddenField, SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, Optional
from itsdangerous import BadSignature, URLSafeTimedSerializer
from MySQLdb import Error as DatabaseError
from .models import get_user_roles
from . import collection_models as catalog


def trim(value):
    return value.strip() if isinstance(value, str) else value


class CollectionForm(FlaskForm):
    title = StringField('Collection title', filters=[trim], validators=[DataRequired(), Length(max=100)])
    description = TextAreaField('Collection description', filters=[trim], validators=[Optional(), Length(max=255)])
    image = SelectField('Collection image', validators=[Optional()])
    revision = HiddenField()
    submit = SubmitField('Save collection')


class DeleteCollectionForm(FlaskForm):
    title = StringField('Type the collection title to confirm', filters=[trim], validators=[DataRequired()])
    confirm = BooleanField('I understand this removes the empty collection.', validators=[DataRequired()])
    submit = SubmitField('Delete empty collection')


def roles_now():
    return get_user_roles(session['userID']) if session.get('userID') else []


def collection_access(*allowed):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if not session.get('userID'):
                flash('Please log in to manage collections.', 'info')
                return redirect(url_for('main.login'))
            if not set(roles_now()).intersection(allowed):
                abort(403)
            return view(*args, **kwargs)
        return wrapped
    return decorator


def database_feedback(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        try:
            return view(*args, **kwargs)
        except DatabaseError:
            current_app.logger.exception('Collection database operation failed')
            return render_template('collection-error.html', code=503,
                message='Collections are temporarily unavailable. Please try again later.'), 503
    return wrapped


def image_options():
    folder = Path(current_app.static_folder) / 'img'
    filenames = sorted(path.name for path in folder.glob('*') if path.is_file()
                       and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]*\.(?:jpg|jpeg|png|webp)', path.name, re.I))
    return [('', 'No image — use the collection illustration')] + [(name, name) for name in filenames]


def image_url(filename):
    if filename and filename in dict(image_options()):
        return url_for('static', filename='img/' + filename)
    return None


def parse_filters(options, item_page=False):
    defaults = {'q':'', 'community':'', 'format':'', 'sort':'title'}
    defaults.update({'year_from':'', 'year_to':''} if item_page else {'available':''})
    filters = {name: request.args.get(name, default).strip() for name, default in defaults.items()}
    errors = []
    if any(len(request.args.getlist(name)) > 1 for name in list(defaults) + ['page']):
        errors.append('Use each search or filter field only once.')
    if len(filters['q']) > 100:
        errors.append('Search must be 100 characters or fewer.')
        filters['q'] = filters['q'][:100]
    if filters['community'] and filters['community'] not in {str(c['communityID']) for c in options['communities']}:
        errors.append('Choose a community from the list.')
    if filters['format'] and filters['format'] not in options['formats']:
        errors.append('Choose a format from the list.')
    sorts = {'title','newest','oldest'} if item_page else {'title','title_desc','most_items'}
    if filters['sort'] not in sorts:
        errors.append('Choose a sort order from the list.')
        filters['sort'] = 'title'
    if not item_page and filters['available'] not in ('','yes'):
        errors.append('Choose a valid availability filter.')
    if item_page:
        for name in ('year_from','year_to'):
            if filters[name] and (not re.fullmatch(r'\d{1,4}', filters[name]) or not 1 <= int(filters[name]) <= 9999):
                errors.append('Years must be numbers between 1 and 9999.')
        if not errors and filters['year_from'] and filters['year_to'] and int(filters['year_from']) > int(filters['year_to']):
            errors.append('The start year must not be after the end year.')
    page_value = request.args.get('page', '1')
    if not re.fullmatch(r'[1-9]\d{0,5}', page_value):
        errors.append('Choose a valid page number.')
    return filters, int(page_value) if not errors else 1, errors


def register_collection_routes(bp):
    @bp.route('/collections')
    @database_feedback
    def collections():
        options = catalog.filter_options()
        filters, page, errors = parse_filters(options)
        rows, total = catalog.browse_collections(filters, page) if not errors else ([], 0)
        pages = max(1, (total+5)//6)
        if page > pages:
            abort(404)
        manager_roles = roles_now()
        return render_template('collections.html', collections=rows, total=total, filters=filters,
            options=options, page=page, pages=pages, errors=errors, image_url=image_url,
            can_manage=bool(set(manager_roles) & {'Admin','Library Staff'})), 400 if errors else 200

    @bp.route('/collections/<int:collectionID>')
    @database_feedback
    def collection_items(collectionID):
        collection = catalog.collection_record(collectionID)
        if collection is None:
            abort(404)
        options = catalog.filter_options(collectionID)
        filters, page, errors = parse_filters(options, True)
        items, total = catalog.browse_items(collectionID, filters, page) if not errors else ([],0)
        pages = max(1, (total+11)//12)
        if page > pages:
            abort(404)
        current_roles = roles_now()
        return render_template('collection-items.html', collection=collection, items=items,
            total=total, filters=filters, options=options, page=page, pages=pages, errors=errors,
            image_url=image_url, can_manage=bool(set(current_roles) & {'Admin','Library Staff'}),
            can_delete='Admin' in current_roles), 400 if errors else 200

    @bp.route('/collections/new', methods=['GET','POST'])
    @database_feedback
    @collection_access('Admin','Library Staff')
    def collection_create():
        form = CollectionForm()
        form.image.choices = image_options()
        if form.validate_on_submit():
            try:
                collection_id = catalog.save_collection({name:getattr(form,name).data for name in ('title','description','image')})
            except catalog.CollectionConflict as exc:
                form.title.errors.append(str(exc))
            else:
                flash('Collection created. Add or assess items through the team’s item workflow before public release.', 'success')
                return redirect(url_for('main.collection_items', collectionID=collection_id))
        return render_template('collection-form.html', form=form, collection=None), 400 if request.method=='POST' else 200

    @bp.route('/collections/<int:collectionID>/edit', methods=['GET','POST'])
    @database_feedback
    @collection_access('Admin','Library Staff')
    def collection_edit(collectionID):
        collection = catalog.collection_record(collectionID)
        if collection is None:
            abort(404)
        form = CollectionForm(data=collection if request.method=='GET' else None)
        form.image.choices = image_options()
        if request.method == 'GET':
            form.image.data = collection.get('image') or ''
            if form.image.data not in dict(form.image.choices):
                form.image.data = ''
            form.revision.data = URLSafeTimedSerializer(current_app.secret_key).dumps(
                [collectionID, catalog.revision(collection)], salt='collection-edit')
        status = 200
        if form.validate_on_submit():
            try:
                signed_id, expected = URLSafeTimedSerializer(current_app.secret_key).loads(
                    form.revision.data, salt='collection-edit', max_age=3600)
                if signed_id != collectionID:
                    raise BadSignature('Wrong collection')
                catalog.save_collection({name:getattr(form,name).data for name in ('title','description','image')}, collectionID, expected)
            except BadSignature:
                form.revision.errors.append('This edit session expired or is invalid. Reload the page and try again.')
                status = 400
            except catalog.CollectionConflict as exc:
                form.title.errors.append(str(exc))
                status = 409
            else:
                flash('Collection updated successfully.', 'success')
                return redirect(url_for('main.collection_items', collectionID=collectionID))
        elif request.method == 'POST':
            status = 400
        return render_template('collection-form.html', form=form, collection=collection), status

    @bp.route('/collections/<int:collectionID>/delete', methods=['GET','POST'])
    @database_feedback
    @collection_access('Admin')
    def collection_delete(collectionID):
        collection = catalog.collection_record(collectionID)
        if collection is None:
            abort(404)
        form = DeleteCollectionForm()
        item_count = catalog.fetch_one('SELECT COUNT(*) AS total FROM Item WHERE collectionID=%s', (collectionID,))['total']
        status = 200
        if form.validate_on_submit():
            if form.title.data != collection['title']:
                form.title.errors.append('The confirmation title must match the collection title exactly.')
                status = 400
            else:
                try:
                    catalog.delete_empty_collection(collectionID)
                except catalog.CollectionConflict as exc:
                    form.title.errors.append(str(exc))
                    status = 409
                else:
                    flash('Empty collection deleted. No item records were removed.', 'success')
                    return redirect(url_for('main.collections'))
        elif request.method == 'POST':
            status = 400
        return render_template('collection-delete.html', form=form, collection=collection, item_count=item_count), status
