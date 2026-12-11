import calendar
from datetime import date

from flask import Blueprint, render_template, request
from flask_login import current_user, login_required
from sqlalchemy import func

from app import db
from app.forms import ReportFilterForm
from app.models import ChargingSession, Vehicle

bp = Blueprint("reports", __name__, url_prefix="/reports")


@bp.get("/")
@login_required
def monthly():
    today = date.today()
    form = ReportFilterForm(request.args)
    form.month.choices = [(month, calendar.month_name[month]) for month in range(1, 13)]
    if request.args:
        form.month.data = request.args.get("month", type=int)
        form.year.data = request.args.get("year", type=int)
    else:
        form.month.data = today.month
        form.year.data = today.year
    month = form.month.data or today.month
    year = form.year.data or today.year
    if month < 1 or month > 12 or year < 2000 or year > 2100:
        month, year = today.month, today.year
        form.month.data, form.year.data = month, year
    start = date(year, month, 1)
    end = date(year + (month == 12), 1 if month == 12 else month + 1, 1)
    rows = db.session.execute(
        db.select(
            Vehicle.id,
            Vehicle.registration_number,
            Vehicle.model,
            func.count(ChargingSession.id),
            func.coalesce(func.sum(ChargingSession.energy_kwh), 0),
            func.coalesce(func.sum(ChargingSession.total_cost), 0),
        )
        .outerjoin(
            ChargingSession,
            (ChargingSession.vehicle_id == Vehicle.id)
            & (ChargingSession.start_time >= start)
            & (ChargingSession.start_time < end),
        )
        .where(Vehicle.owner_id == current_user.id)
        .group_by(Vehicle.id)
        .order_by(Vehicle.registration_number)
    ).all()
    vehicles = [
        {
            "id": row[0],
            "registration_number": row[1],
            "model": row[2],
            "sessions": row[3],
            "energy": float(row[4]),
            "cost": float(row[5]),
        }
        for row in rows
    ]
    energy_total = sum(vehicle["energy"] for vehicle in vehicles)
    cost_total = sum(vehicle["cost"] for vehicle in vehicles)
    return render_template(
        "reports/monthly.html",
        form=form,
        vehicles=vehicles,
        month_label=f"{calendar.month_name[month]} {year}",
        energy_total=energy_total,
        cost_total=cost_total,
        average_cost=cost_total / energy_total if energy_total else 0,
        session_count=sum(vehicle["sessions"] for vehicle in vehicles),
    )
