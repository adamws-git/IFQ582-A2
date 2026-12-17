from flask_wtf import FlaskForm
from wtforms import ( 
    StringField, PasswordField, SubmitField, 
    TextAreaField, SelectField, SelectMultipleField,
    RadioField, DateField
)
from wtforms.validators import (
    DataRequired, Email, Length, EqualTo, ValidationError, Optional, 
    InputRequired
)
from wtforms.widgets import ListWidget, CheckboxInput

from .models import get_user_by_email

class RegisterForm(FlaskForm):
    firstName = StringField(
        "First Name", validators=[DataRequired(), Length(max=120)]
    )
    lastName = StringField(
    "Last Name", validators=[DataRequired(), Length(max=120)]
    )
    traditionalName = StringField(
        "Traditional", validators=[Optional(), Length(max=120)]
    )
    email = StringField(
    "Email", validators=[DataRequired(), Email(), Length(max=100)]
    )
    password = PasswordField(
    "Password", validators=[DataRequired(), Length(min=8)]
    )
    confirm = PasswordField(
    "Confirm password",
    validators=[DataRequired(), EqualTo("password", message="Passwords must match.")],
    )
    submit = SubmitField("Register")

    def validate_email(self, field):
        if get_user_by_email(field.data):
            raise ValidationError("That email is already registered.")

class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired()])
    password = PasswordField("Password", validators=[DataRequired()])
    Submit = SubmitField("Log In")

class AccessRequest(FlaskForm):
    statement = TextAreaField("Reason(s)", validators=[DataRequired(), Length(max=255)])
    submit = SubmitField("Request Access")

class CommentForm(FlaskForm):
    communityID = SelectField("Speaking for", coerce=int)
    body = TextAreaField("Add a discussion entry", validators=[DataRequired()])
    submit = SubmitField("Post entry")

class CulturalMetadataForm(FlaskForm):
    traditionalName = StringField("Traditional name", validators=[Optional(), Length(max=100)])
    communityDescription = TextAreaField("Community description", validators=[Optional()])
    submit = SubmitField("Save cultural metadata")

class ProtocolForm(FlaskForm):
    protocols = SelectMultipleField(
        "Cultural protocols", coerce=int,
        widget=ListWidget(prefix_label=False), option_widget=CheckboxInput(),
    )
    submit = SubmitField("Save protocols")

class ReleaseDecisionForm(FlaskForm):
    communityID = SelectField("Deciding for", coerce=int)
    outcome = RadioField(
        "Outcome", coerce=int, validators=[InputRequired()],
        choices=[
            (2, "Approve: make the item public"),
            (3, "Reject: keep the item restricted"),
            (1, "Needs more time: hold the item for review"),
        ],
    )
    notes = TextAreaField("Notes", validators=[Optional()])
    submit = SubmitField("Record decision")

class RequestDecisionForm(FlaskForm):
    communityID = SelectField("Deciding for", coerce=int)
    outcome = RadioField(
        "Outcome", coerce=int, validators=[InputRequired()],
        choices=[
            (2, "Approved: grant access"),
            (3, "Declined: deny access"),
            (1, "Pending: hold the request for review"),
        ],
    )
    notes = TextAreaField("Notes", validators=[Optional(), Length(max=255)])
    expiresAt = DateField("Expires at (YYYY-MM-DD)", validators=[Optional()])
    submit = SubmitField("Record decision")