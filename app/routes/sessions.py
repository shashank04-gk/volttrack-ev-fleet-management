from datetime import date, datetime, time, timedelta

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from app import db
from app.forms import ChargingSessionForm, SessionFilterForm
from app.models import ChargingSession, ElectricityTariff, Vehicle

bp = Blueprint("sessions", __name__, url_prefix="/sessions")


def _vehicle_options():
    return db.session.scalars(
        db.select(Vehicle)
        .where(Vehicle.owner_id == current_user.id)
        .order_by(Vehicle.registration_number)
    ).all()


@bp.route("/new", methods=["GET", "POST"])
@login_required
def create():
    vehicles = _vehicle_options()
    tariff = db.session.scalar(
        db.select(ElectricityTariff).where(ElectricityTariff.owner_id == current_user.id)
    )
    form = ChargingSessionForm()
    form.vehicle_id.choices = [(vehicle.id, f"{vehicle.registration_number} · {vehicle.model}") for vehicle in vehicles]
    if not vehicles:
        flash("Add a vehicle before recording a charging session.", "info")
        return redirect(url_for("vehicles.create"))

    if form.validate_on_submit():
        vehicle = db.session.scalar(
            db.select(Vehicle).where(
                Vehicle.id == form.vehicle_id.data, Vehicle.owner_id == current_user.id
            )
        )
        if vehicle is None:
            form.vehicle_id.errors.append("Choose a vehicle from your fleet.")
        elif form.end_time.data <= form.start_time.data:
            form.end_time.errors.append("End time must be later than start time.")
        elif form.battery_after.data <= form.battery_before.data:
            form.battery_after.errors.append("Battery after charging must exceed the starting level.")
        else:
            overlap = db.session.scalar(
                db.select(ChargingSession.id)
                .where(
                    ChargingSession.vehicle_id == vehicle.id,
                    ChargingSession.start_time < form.end_time.data,
                    ChargingSession.end_time > form.start_time.data,
                )
                .limit(1)
            )
            if overlap:
                form.start_time.errors.append("This vehicle already has a session during that time.")
            else:
                session = ChargingSession(
                    vehicle_id=vehicle.id,
                    start_time=form.start_time.data,
                    end_time=form.end_time.data,
                    battery_before=form.battery_before.data,
                    battery_after=form.battery_after.data,
                    energy_kwh=form.energy_kwh.data,
                    total_cost=form.total_cost.data,
                )
                db.session.add(session)
                db.session.commit()
                flash("Charging session recorded.", "success")
                return redirect(url_for("sessions.index"))
    return render_template(
        "sessions/form.html",
        form=form,
        tariff=tariff,
    )


@bp.get("/")
@login_required
def index():
    form = SessionFilterForm(request.args)
    vehicles = _vehicle_options()
    form.vehicle_id.choices = [(0, "All vehicles")] + [
        (vehicle.id, f"{vehicle.registration_number} · {vehicle.model}") for vehicle in vehicles
    ]
    query = db.select(ChargingSession).join(Vehicle).where(Vehicle.owner_id == current_user.id)
    selected_vehicle = request.args.get("vehicle_id", type=int)
    if selected_vehicle:
        query = query.where(Vehicle.id == selected_vehicle)
    start_value = request.args.get("start_date", "")
    end_value = request.args.get("end_date", "")
    try:
        if start_value:
            query = query.where(ChargingSession.start_time >= datetime.combine(date.fromisoformat(start_value), time.min))
        if end_value:
            query = query.where(
                ChargingSession.start_time
                < datetime.combine(date.fromisoformat(end_value) + timedelta(days=1), time.min)
            )
    except ValueError:
        flash("Enter valid dates to filter charging history.", "error")
    pagination = db.paginate(
        query.order_by(ChargingSession.start_time.desc()),
        page=request.args.get("page", 1, type=int),
        per_page=10,
        error_out=False,
    )
    return render_template("sessions/index.html", form=form, pagination=pagination)
