# VoltTrack

VoltTrack is a responsive EV fleet energy and charging analytics application for fleet operators. Track vehicles and charging sessions, understand energy and cost trends, and keep each operator's fleet data private.

## The problem

Fleet charging data is easy to scatter across receipts, spreadsheets, and vehicle apps. VoltTrack centralizes session-level records and turns them into fleet totals, vehicle comparisons, and monthly cost-per-kWh insights.

## Features

- Operator registration, login, logout, and protected pages with hashed passwords.
- Owner-scoped vehicle management and duplicate registration prevention.
- Charging session recording with server-side validation and overlap checks.
- Searchable-by-filter history with vehicle/date filters and pagination.
- Dashboard summary metrics and recent charging activity.
- Monthly fleet and vehicle reports with interactive Chart.js charts.
- Operator-configured electricity rate with an optional, editable charging-cost estimate.
- Responsive interface, clear form errors, flash notifications, and empty states.

## Technology

Python 3.10+, Flask, Flask-Login, Flask-SQLAlchemy, SQLite, Flask-WTF, WTForms, Chart.js, and Pytest.

## Architecture

The app factory in `app/__init__.py` initializes extensions, models, and route blueprints. `app/models.py` contains the data layer; `app/forms.py` defines input forms; `app/routes/` separates authentication, dashboard, vehicle, session, and reporting behavior. Jinja templates and static assets live under `app/templates/` and `app/static/`.

```text
Browser → Flask blueprints → SQLAlchemy → SQLite
                    ↘ Jinja templates + Chart.js
```

### Database schema

- **User**: operator name, unique email, password hash, created timestamp.
- **Vehicle**: owner, registration number, model, battery capacity; registration is unique per operator.
- **ChargingSession**: vehicle, start/end timestamps, before/after charge levels, energy, cost.
- **ElectricityTariff**: one operator-configured utility/location label and INR-per-kWh rate for estimates.

Relationships cascade session removal with its vehicle and vehicle removal with its owner. The application prevents deleting a vehicle with charging history through its UI.

## Setup

1. Install Python 3.10 or later.
2. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

3. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

4. Copy `.env.example` to `.env` and set `SECRET_KEY` to a long, random value. For example, generate one with `python -c "import secrets; print(secrets.token_hex(32))"`.
5. Start the server:

   ```powershell
   python run.py
   ```

   Open `http://127.0.0.1:5000`. SQLite tables are created automatically when the app starts. `DATABASE_URL` can be set to use a different SQLite file or supported SQLAlchemy database.

## Testing

```powershell
pytest
```

The test suite covers registration, login, route protection, vehicle uniqueness, charging validation and overlaps, operator-level isolation, and monthly report arithmetic.

## Validation and assumptions

- Emails are normalized to lowercase; passwords require at least eight characters.
- Vehicle registrations are trimmed, uppercased, and unique per operator.
- Battery percentages must be in the inclusive 0–100 range, and the ending percentage must be greater than the starting percentage.
- End time must be later than start time. A session overlaps when its time interval intersects an existing interval for the same vehicle; adjacent sessions are allowed.
- Energy must be positive; charging cost may be zero but not negative.
- The optional estimated session cost is energy (kWh) multiplied by the operator's configured rate (₹/kWh). The operator can edit the estimate.
- Indian domestic electricity rates vary by state, utility, and consumption slab. VoltTrack does not fetch live tariff data or assume a national rate; set the applicable rate from your bill. Fixed charges, taxes, and other bill adjustments are not included unless reflected in the rate you configure.
- Reports bucket sessions by their **start** date. Monetary amounts are entered and reported in Indian rupees (INR), with Indian digit grouping; amounts are not converted from another currency. Timezone handling is kept to local form timestamps for this starter application.
- A vehicle with charging history cannot be deleted from the application UI.

## Sample output

The dashboard presents fleet energy, vehicle count, session count, and total charging spend, followed by recent activity. Monthly reports show the month’s total energy, spend, weighted average cost per kWh, session count, per-vehicle breakdown, and energy/spend charts. Accounts begin empty; no demo records are inserted.

## Using the website

1. Open `http://127.0.0.1:5000`, choose **Get started**, and create an operator account. Your fleet workspace is private to your account.
2. Select **Vehicles → Add vehicle**. Enter a registration number, model, and battery capacity in kWh. Registration numbers are normalized to uppercase and must be unique within your fleet.
3. Open **Electricity rate** and enter the applicable INR/kWh rate from your bill and a utility/location label. Rates vary; VoltTrack does not use a guessed national rate or fetch live tariffs.
4. Select **Log a charge** (or **Charging history → Log a charge**). Choose a vehicle and enter the local start/end time, battery levels, and energy in kWh. With a saved rate, an optional estimate appears as energy × rate. Choose **Use estimated cost** to copy it into the editable total-cost field, or enter your actual cost in INR.
5. Visit **Overview** to see lifetime totals and recent charging activity. Use **Charging history** to filter by vehicle or dates and page through records.
6. Open **Reports**, select a month and year, and review fleet totals, vehicle comparison charts, and per-vehicle breakdown. Average cost per kWh is total monthly INR divided by total monthly kWh.
7. Use **Vehicles** to edit vehicle details. A vehicle with charging history cannot be deleted, preserving its records. Use the sign-out icon in the sidebar to log out.

## Future enhancements

- CSV exports and scheduled monthly reports.
- Live DISCOM tariff lookup with state, category, and slab-aware rates.
- Database migrations, role-based teams, and audit history.
- Time-zone-aware session entry and multi-currency support.

# volttrack-ev-fleet-management