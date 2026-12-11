from flask import Blueprint, flash, redirect, render_template, url_for
from flask_login import current_user, login_required

from app import db
from app.forms import ElectricityTariffForm
from app.models import ElectricityTariff

bp = Blueprint("settings", __name__, url_prefix="/settings")


@bp.route("/electricity", methods=["GET", "POST"])
@login_required
def electricity():
    tariff = db.session.scalar(
        db.select(ElectricityTariff).where(ElectricityTariff.owner_id == current_user.id)
    )
    form = ElectricityTariffForm(obj=tariff)
    if form.validate_on_submit():
        if tariff is None:
            tariff = ElectricityTariff(owner_id=current_user.id)
            db.session.add(tariff)
        tariff.location_label = form.location_label.data.strip()
        tariff.rate_per_kwh = form.rate_per_kwh.data
        db.session.commit()
        flash("Your electricity rate has been saved.", "success")
        return redirect(url_for("settings.electricity"))
    return render_template("settings/electricity.html", form=form, tariff=tariff)
