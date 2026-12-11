from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy.exc import IntegrityError

from app import db
from app.forms import VehicleForm
from app.models import Vehicle

bp = Blueprint("vehicles", __name__, url_prefix="/vehicles")


def _owned_vehicle(vehicle_id):
    return db.session.scalar(
        db.select(Vehicle).where(
            Vehicle.id == vehicle_id, Vehicle.owner_id == current_user.id
        )
    )


@bp.get("/")
@login_required
def index():
    vehicles = db.session.scalars(
        db.select(Vehicle)
        .where(Vehicle.owner_id == current_user.id)
        .order_by(Vehicle.registration_number)
    ).all()
    return render_template("vehicles/index.html", vehicles=vehicles)


@bp.route("/new", methods=["GET", "POST"])
@login_required
def create():
    form = VehicleForm()
    if form.validate_on_submit():
        vehicle = Vehicle(
            owner_id=current_user.id,
            registration_number=form.registration_number.data.strip().upper(),
            model=form.model.data.strip(),
            battery_capacity=form.battery_capacity.data,
        )
        db.session.add(vehicle)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            form.registration_number.errors.append("You already registered this plate number.")
        else:
            flash("Vehicle added to your fleet.", "success")
            return redirect(url_for("vehicles.index"))
    return render_template("vehicles/form.html", form=form, title="Add a vehicle")


@bp.route("/<int:vehicle_id>/edit", methods=["GET", "POST"])
@login_required
def edit(vehicle_id):
    vehicle = _owned_vehicle(vehicle_id)
    if vehicle is None:
        flash("Vehicle not found.", "error")
        return redirect(url_for("vehicles.index"))
    form = VehicleForm(obj=vehicle)
    if request.method == "GET":
        form.registration_number.data = vehicle.registration_number
    if form.validate_on_submit():
        vehicle.registration_number = form.registration_number.data.strip().upper()
        vehicle.model = form.model.data.strip()
        vehicle.battery_capacity = form.battery_capacity.data
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            form.registration_number.errors.append("You already registered this plate number.")
        else:
            flash("Vehicle details updated.", "success")
            return redirect(url_for("vehicles.index"))
    return render_template("vehicles/form.html", form=form, title="Edit vehicle")


@bp.post("/<int:vehicle_id>/delete")
@login_required
def delete(vehicle_id):
    vehicle = _owned_vehicle(vehicle_id)
    if vehicle is None:
        flash("Vehicle not found.", "error")
    elif vehicle.charging_sessions:
        flash("This vehicle has charging history and cannot be deleted.", "error")
    else:
        db.session.delete(vehicle)
        db.session.commit()
        flash("Vehicle removed from your fleet.", "success")
    return redirect(url_for("vehicles.index"))
