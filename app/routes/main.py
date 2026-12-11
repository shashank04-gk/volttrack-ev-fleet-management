from datetime import datetime

from flask import Blueprint, redirect, render_template, url_for
from flask_login import current_user, login_required
from sqlalchemy import func

from app import db
from app.models import ChargingSession, Vehicle

bp = Blueprint("main", __name__)


@bp.route("/")
def home():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    return render_template("landing.html")


@bp.get("/dashboard")
@login_required
def dashboard():
    vehicle_count = db.session.scalar(
        db.select(func.count(Vehicle.id)).where(Vehicle.owner_id == current_user.id)
    ) or 0
    aggregate = db.session.execute(
        db.select(
            func.count(ChargingSession.id),
            func.coalesce(func.sum(ChargingSession.energy_kwh), 0),
            func.coalesce(func.sum(ChargingSession.total_cost), 0),
        ).join(Vehicle).where(Vehicle.owner_id == current_user.id)
    ).one()
    session_count, energy_total, cost_total = aggregate
    recent_sessions = db.session.scalars(
        db.select(ChargingSession)
        .join(Vehicle)
        .where(Vehicle.owner_id == current_user.id)
        .order_by(ChargingSession.start_time.desc())
        .limit(6)
    ).all()
    average_cost = cost_total / energy_total if energy_total else 0
    return render_template(
        "dashboard.html",
        vehicle_count=vehicle_count,
        session_count=session_count,
        energy_total=energy_total,
        cost_total=cost_total,
        average_cost=average_cost,
        recent_sessions=recent_sessions,
        today=datetime.now(),
    )
