from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField, IntegerField, SelectField, SelectMultipleField, TextAreaField, DateField
from wtforms.validators import DataRequired, Length, EqualTo, ValidationError, NumberRange, Optional
from datetime import date
from app.models import User


class LoginForm(FlaskForm):
    """Login form for user authentication"""
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=80)])
    password = PasswordField('Password', validators=[DataRequired()])
    remember_me = BooleanField('Remember Me')
    submit = SubmitField('Sign In')


class RegistrationForm(FlaskForm):
    """Registration form for creating new users"""
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=80)])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    password2 = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password', message='Passwords must match')])
    submit = SubmitField('Register')

    def validate_username(self, username):
        """Check if username already exists"""
        user = User.query.filter_by(username=username.data).first()
        if user is not None:
            raise ValidationError('Username already taken. Please choose a different username.')


class RouteForm(FlaskForm):
    """Form for creating and editing climbing routes"""

    # Route color choices from PRD
    ROUTE_COLOR_CHOICES = [
        ('Red', 'Red'),
        ('Green', 'Green'),
        ('Yellow', 'Yellow'),
        ('White', 'White'),
        ('Purple', 'Purple'),
        ('Blue', 'Blue'),
        ('Pink', 'Pink'),
        ('Black', 'Black'),
        ('Other', 'Other'),
    ]

    # Rating choices from PRD (5.5 to 5.13a)
    RATING_CHOICES = [
        ('Not Set Yet', 'Not Set Yet'),
        ('5.5', '5.5'),
        ('5.6', '5.6'),
        ('5.7', '5.7'),
        ('5.8', '5.8'),
        ('5.9', '5.9'),
        ('5.10a', '5.10a'),
        ('5.10b', '5.10b'),
        ('5.10c', '5.10c'),
        ('5.10d', '5.10d'),
        ('5.11a', '5.11a'),
        ('5.11b', '5.11b'),
        ('5.11c', '5.11c'),
        ('5.11d', '5.11d'),
        ('5.12a', '5.12a'),
        ('5.12b', '5.12b'),
        ('5.12c', '5.12c'),
        ('5.12d', '5.12d'),
        ('5.13a', '5.13a'),
        ('Other', 'Other'),
    ]

    # Style choices from PRD
    STYLE_CHOICES = [
        ('Overhang', 'Overhang'),
        ('Slab', 'Slab'),
        ('Vertical', 'Vertical'),
        ('Crimpy', 'Crimpy'),
        ('Juggy', 'Juggy'),
        ('Technical', 'Technical'),
        ('Powerful', 'Powerful'),
        ('Endurance', 'Endurance'),
        ('Mixed', 'Mixed'),
        ('Unknown', 'Unknown'),
    ]

    rope_number = IntegerField('Rope Number', validators=[DataRequired(), NumberRange(min=1, max=200)])
    route_color = SelectField('Route Color', choices=ROUTE_COLOR_CHOICES, validators=[DataRequired()])
    rating = SelectField('Rating', choices=RATING_CHOICES, default='Not Set Yet')
    set_date = DateField('Set Date', validators=[DataRequired()], default=date.today, format='%Y-%m-%d')
    style = SelectMultipleField('Style', choices=STYLE_CHOICES, validators=[Optional()])
    field_notes = TextAreaField('Field Notes', validators=[Optional()])
    is_wishlist = BooleanField('Add to Wishlist')
    is_project = BooleanField('Mark as Project')
    submit = SubmitField('Save Route')


class RouteEditForm(FlaskForm):
    """Form for editing existing routes"""

    # Route color choices from PRD
    ROUTE_COLOR_CHOICES = [
        ('Red', 'Red'),
        ('Green', 'Green'),
        ('Yellow', 'Yellow'),
        ('White', 'White'),
        ('Purple', 'Purple'),
        ('Blue', 'Blue'),
        ('Pink', 'Pink'),
        ('Black', 'Black'),
        ('Other', 'Other'),
    ]

    # Rating choices from PRD (5.5 to 5.13a)
    RATING_CHOICES = [
        ('Not Set Yet', 'Not Set Yet'),
        ('5.5', '5.5'),
        ('5.6', '5.6'),
        ('5.7', '5.7'),
        ('5.8', '5.8'),
        ('5.9', '5.9'),
        ('5.10a', '5.10a'),
        ('5.10b', '5.10b'),
        ('5.10c', '5.10c'),
        ('5.10d', '5.10d'),
        ('5.11a', '5.11a'),
        ('5.11b', '5.11b'),
        ('5.11c', '5.11c'),
        ('5.11d', '5.11d'),
        ('5.12a', '5.12a'),
        ('5.12b', '5.12b'),
        ('5.12c', '5.12c'),
        ('5.12d', '5.12d'),
        ('5.13a', '5.13a'),
        ('Other', 'Other'),
    ]

    # Style choices from PRD
    STYLE_CHOICES = [
        ('Overhang', 'Overhang'),
        ('Slab', 'Slab'),
        ('Vertical', 'Vertical'),
        ('Crimpy', 'Crimpy'),
        ('Juggy', 'Juggy'),
        ('Technical', 'Technical'),
        ('Powerful', 'Powerful'),
        ('Endurance', 'Endurance'),
        ('Mixed', 'Mixed'),
        ('Unknown', 'Unknown'),
    ]

    rope_number = IntegerField('Rope Number', validators=[DataRequired(), NumberRange(min=1, max=200)])
    route_color = SelectField('Route Color', choices=ROUTE_COLOR_CHOICES, validators=[DataRequired()])
    rating = SelectField('Rating', choices=RATING_CHOICES, default='Not Set Yet')
    set_date = DateField('Set Date', validators=[DataRequired()], default=date.today, format='%Y-%m-%d')
    style = SelectMultipleField('Style', choices=STYLE_CHOICES, validators=[Optional()])
    field_notes = TextAreaField('Field Notes', validators=[Optional()])
    is_project = BooleanField('Mark as Project')
    submit = SubmitField('Save Changes')


class AttemptForm(FlaskForm):
    """Form for logging climb attempts"""

    # Takes choices from PRD: 0-10+
    TAKES_CHOICES = [(str(i), str(i)) for i in range(11)] + [('10+', '10+')]

    sent = BooleanField('Sent')
    takes = SelectField('Takes', choices=TAKES_CHOICES, default='0', validators=[DataRequired()])
    attempt_date = DateField('Date', validators=[DataRequired()], default=date.today, format='%Y-%m-%d')
    attempt_notes = TextAreaField('Notes', validators=[Optional()])
    route_id = IntegerField('Route ID', validators=[DataRequired()])
    submit = SubmitField('Log Attempt')
