from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, TextAreaField
from wtforms.validators import (
DataRequired, Email, Length, EqualTo, ValidationError, Optional
)

from .models import get_user_by_email, submit_access_request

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
    email = StringField("Email", validators=[DataRequired()])
    statement = TextAreaField("Reason(s)", validators=[DataRequired()])
    submit = SubmitField("Request Access")