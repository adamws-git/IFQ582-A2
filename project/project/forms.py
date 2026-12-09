from datetime import datetime
from flask_wtf import FlaskForm
from flask_wtf.file import FileField
from wtforms import (StringField, PasswordField, SubmitField, TextAreaField,
                     SelectField, SelectMultipleField, IntegerField, BooleanField)
from wtforms.validators import DataRequired, Email, Length, EqualTo, Optional, NumberRange, ValidationError
from .models import get_user_by_email

def not_blank(form, field):
    if not field.data or not field.data.strip():
        raise ValidationError('Enter a value; spaces alone are not valid.')

class RegisterForm(FlaskForm):
    firstName = StringField('First name', validators=[DataRequired(), not_blank, Length(max=100)])
    lastName = StringField('Last name', validators=[DataRequired(), not_blank, Length(max=100)])
    traditionalName = StringField('Traditional name (optional)', validators=[Optional(), Length(max=100)])
    email = StringField('Email', validators=[DataRequired(), Email(), Length(max=100)])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=8, max=128)])
    confirm = PasswordField('Confirm password', validators=[DataRequired(), EqualTo('password', message='Passwords must match.')])
    submit = SubmitField('Create account')
    def validate_email(self, field):
        if get_user_by_email(field.data.strip().lower()):
            raise ValidationError('That email is already registered.')

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email(), Length(max=100)])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Log in')

class RequestForm(FlaskForm):
    statement = TextAreaField('Purpose of access (required)', validators=[DataRequired(), not_blank, Length(max=255)])
    submit = SubmitField('Send access request')

class ItemForm(FlaskForm):
    title = StringField('Title', validators=[DataRequired(), not_blank, Length(max=255)])
    description = TextAreaField('Description', validators=[DataRequired(), not_blank, Length(max=5000)])
    collectionID = SelectField('Collection', coerce=int, validators=[DataRequired()])
    format = StringField('Format / category', validators=[DataRequired(), not_blank, Length(max=100)])
    creator = StringField('Creator (optional)', validators=[Optional(), Length(max=255)])
    year = IntegerField('Year (optional)', validators=[Optional(), NumberRange(min=1, max=datetime.now().year)])
    circa = BooleanField('Approximate year')
    communities = SelectMultipleField('Associated communities', coerce=int, validators=[DataRequired()])
    protocols = SelectMultipleField('Cultural protocols', coerce=int)
    image = FileField('Item image (PNG, JPEG or WebP; optional)')
    submit = SubmitField('Save item for community review')
    def validate_circa(self, field):
        if field.data and not self.year.data:
            raise ValidationError('Enter a year before marking it approximate.')

class CommentForm(FlaskForm):
    body = TextAreaField('Discussion note', validators=[DataRequired(), not_blank, Length(max=5000)])
    submit = SubmitField('Post discussion note')

class CulturalForm(FlaskForm):
    communityID = SelectField('Community', coerce=int, validators=[DataRequired()])
    traditionalName = StringField('Community name for this item (optional)', validators=[Optional(), Length(max=100)])
    communityDescription = TextAreaField('Community description and cultural guidance', validators=[DataRequired(), not_blank, Length(max=5000)])
    submit = SubmitField('Save guidance and reopen this community review')

class DecisionForm(FlaskForm):
    communityID = SelectField('Community whose decision you are recording', coerce=int, validators=[DataRequired()])
    outcome = SelectField('Item access decision', coerce=int, choices=[(2,'Public — approve access'),(3,'Restricted — decline public access')])
    notes = TextAreaField('Review reason and consultation reference', validators=[DataRequired(), not_blank, Length(max=5000)])
    confirm = BooleanField('I am authorised to record this community consultation outcome.', validators=[DataRequired()])
    submit = SubmitField('Record item decision')

class RequestDecisionForm(FlaskForm):
    communityID = SelectField('Community', coerce=int, validators=[DataRequired()])
    outcome = SelectField('Request outcome', coerce=int, choices=[(2,'Approved'),(3,'Declined')])
    notes = TextAreaField('Reason (visible to the requester)', validators=[DataRequired(), not_blank, Length(max=255)])
    confirm = BooleanField('I confirm this also records the community Public or Restricted item access decision.', validators=[DataRequired()])
    submit = SubmitField('Record request and item access decisions')

class DeleteForm(FlaskForm):
    confirm = BooleanField('Delete this item, its requests, comments and decision history.', validators=[DataRequired()])
    submit = SubmitField('Delete item')

class RoleForm(FlaskForm):
    roleID = SelectField('System role', coerce=int, choices=[(1,'Admin'),(2,'Elder'),(3,'Library Staff'),(4,'Public User')])
    submit = SubmitField('Update role')

class LogoutForm(FlaskForm):
    submit = SubmitField('Log out')
