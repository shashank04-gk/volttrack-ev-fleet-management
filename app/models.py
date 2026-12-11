from datetime import datetime, timezone

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from app import db


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    vehicles = db.relationship("Vehicle", back_populates="owner", cascade="all, delete-orphan")
    electricity_tariff = db.relationship(
        "ElectricityTariff",
        back_populates="owner",
        cascade="all, delete-orphan",
        uselist=False,
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class ElectricityTariff(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(
        db.Integer, db.ForeignKey("user.id"), nullable=False, unique=True, index=True
    )
    location_label = db.Column(db.String(120), nullable=False)
    rate_per_kwh = db.Column(db.Float, nullable=False)
    updated_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    owner = db.relationship("User", back_populates="electricity_tariff")


class Vehicle(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False, index=True)
    registration_number = db.Column(db.String(30), nullable=False)
    model = db.Column(db.String(100), nullable=False)
    battery_capacity = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    owner = db.relationship("User", back_populates="vehicles")
    charging_sessions = db.relationship(
        "ChargingSession", back_populates="vehicle", cascade="all, delete-orphan"
    )
    __table_args__ = (
        db.UniqueConstraint("owner_id", "registration_number", name="uq_owner_registration"),
    )


class ChargingSession(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    vehicle_id = db.Column(db.Integer, db.ForeignKey("vehicle.id"), nullable=False, index=True)
    start_time = db.Column(db.DateTime, nullable=False, index=True)
    end_time = db.Column(db.DateTime, nullable=False)
    battery_before = db.Column(db.Float, nullable=False)
    battery_after = db.Column(db.Float, nullable=False)
    energy_kwh = db.Column(db.Float, nullable=False)
    total_cost = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    vehicle = db.relationship("Vehicle", back_populates="charging_sessions")

    @property
    def cost_per_kwh(self):
        return self.total_cost / self.energy_kwh
