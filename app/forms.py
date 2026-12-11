import math

from flask_wtf import FlaskForm
from wtforms import (
    DateTimeLocalField,
    FloatField,
    IntegerField,
    PasswordField,
    SelectField,
    StringField,
    SubmitField,
)
from wtforms.validators import (
    DataRequired,
    Email,
    EqualTo,
    InputRequired,
    Length,
    NumberRange,
    Optional,
    ValidationError,
)


def finite_number(form, field):
    if field.data is not None and not math.isfinite(field.data):
        raise ValidationError("Enter a finite number.")


def strictly_positive(form, field):
    if field.data is not None and field.data <= 0:
        raise ValidationError("Enter a number greater than 0.")


class RegistrationForm(FlaskForm):
    name = StringField("Full name", validators=[DataRequired(), Length(max=100)])
    email = StringField("Email address", validators=[DataRequired(), Email(), Length(max=255)])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=8, max=128)])
    confirm_password = PasswordField(
        "Confirm password", validators=[DataRequired(), EqualTo("password")]
    )
    submit = SubmitField("Create account")


class LoginForm(FlaskForm):
    email = StringField("Email address", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Sign in")


class VehicleForm(FlaskForm):
    registration_number = StringField(
        "Registration number", validators=[DataRequired(), Length(max=30)]
    )
    model = StringField("Vehicle model", validators=[DataRequired(), Length(max=100)])
    battery_capacity = FloatField(
        "Battery capacity (kWh)",
        validators=[InputRequired(), finite_number, NumberRange(min=0.1)],
    )
    submit = SubmitField("Save vehicle")


class ChargingSessionForm(FlaskForm):
    vehicle_id = SelectField("Vehicle", coerce=int, validators=[DataRequired()])
    start_time = DateTimeLocalField(
        "Charging started", format="%Y-%m-%dT%H:%M", validators=[DataRequired()]
    )
    end_time = DateTimeLocalField(
        "Charging ended", format="%Y-%m-%dT%H:%M", validators=[DataRequired()]
    )
    battery_before = FloatField(
        "Battery before (%)",
        validators=[InputRequired(), finite_number, NumberRange(min=0, max=100)],
    )
    battery_after = FloatField(
        "Battery after (%)",
        validators=[InputRequired(), finite_number, NumberRange(min=0, max=100)],
    )
    energy_kwh = FloatField(
        "Energy (kWh)",
        validators=[InputRequired(), finite_number, strictly_positive],
    )
    total_cost = FloatField(
        "Total cost (₹)", validators=[InputRequired(), finite_number, NumberRange(min=0)]
    )
    submit = SubmitField("Save charging session")


class SessionFilterForm(FlaskForm):
    vehicle_id = SelectField("Vehicle", coerce=int, validators=[Optional()])
    start_date = StringField("From", validators=[Optional()])
    end_date = StringField("To", validators=[Optional()])
    submit = SubmitField("Filter")


class ReportFilterForm(FlaskForm):
    month = SelectField("Month", coerce=int, validators=[DataRequired()])
    year = IntegerField("Year", validators=[DataRequired(), NumberRange(min=2000, max=2100)])
    submit = SubmitField("View report")


class ElectricityTariffForm(FlaskForm):
    location_label = StringField(
        "Utility / tariff location",
        validators=[DataRequired(), Length(max=120)],
    )
    rate_per_kwh = FloatField(
        "Electricity rate (₹ per kWh)",
        validators=[
            InputRequired(),
            finite_number,
            strictly_positive,
            NumberRange(max=1000),
        ],
    )
    submit = SubmitField("Save electricity rate")
