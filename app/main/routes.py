from datetime import date, timedelta

from flask import Blueprint, render_template
from flask_login import current_user, login_required

from sqlalchemy.orm import joinedload, selectinload

from app.lifecycle import apply_age_transfers, auto_sync_breeding_exposure
from app.models import Animal, HealthRecord, Rental, Sale, RENTAL_ACTIVE, RENTAL_BOOKED

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
@login_required
def dashboard():
    # Run any pending age/breeding-exposure mutations first, before the
    # eager-loaded fetch below - each commits, which expires every loaded
    # attribute on every object in the session, so running them after the
    # fetch would silently force each eager-loaded relationship back to
    # being re-fetched one animal at a time.
    if current_user.is_owner:
        apply_age_transfers()
        auto_sync_breeding_exposure()

    active_animals = Animal.query.filter_by(is_active=True).options(
        joinedload(Animal.animal_type),
        joinedload(Animal.location),
        joinedload(Animal.calf_record),
        selectinload(Animal.rentals),
        selectinload(Animal.semen_tests),
    ).all()
    rentable_bulls = [a for a in active_animals if a.is_rentable_available]
    yearlings_available = len([a for a in rentable_bulls if a.is_yearling])
    bulls_available = len(rentable_bulls) - yearlings_available

    # A calf isn't counted on the farm-wide tallies until she's weaned - a
    # saved calf quality rating is the signal used for that, since it's set
    # at weaning. Animals with no calf_record (purchased, not a recorded
    # calf) are unaffected.
    countable_animals = [a for a in active_animals if not a.calf_record or a.calf_record.quality]

    counts_by_type = {}
    counts_by_location = {}
    for a in countable_animals:
        type_name = a.animal_type.name if a.animal_type else "Unknown Type"
        counts_by_type[type_name] = counts_by_type.get(type_name, 0) + 1
        loc_name = a.location.display_name if a.location else "No Location"
        counts_by_location[loc_name] = counts_by_location.get(loc_name, 0) + 1
    counts_by_type = dict(sorted(counts_by_type.items()))
    counts_by_location = dict(sorted(counts_by_location.items()))

    today = date.today()
    soon = today + timedelta(days=14)

    unassigned_rentals = Rental.query.filter(
        ~Rental.bulls.any(), Rental.status.in_([RENTAL_BOOKED, RENTAL_ACTIVE])
    ).all()
    yearlings_committed_unassigned = sum(
        (r.bull_count or 1) for r in unassigned_rentals if r.is_yearling
    )
    bulls_committed_unassigned = sum(
        (r.bull_count or 1) for r in unassigned_rentals if not r.is_yearling
    )

    upcoming_returns = (
        Rental.query.filter(Rental.status == RENTAL_ACTIVE, Rental.end_date <= soon)
        .order_by(Rental.end_date)
        .all()
    )
    upcoming_bookings = (
        Rental.query.filter(Rental.status == RENTAL_BOOKED, Rental.start_date <= soon)
        .order_by(Rental.start_date)
        .all()
    )
    overdue_vaccines = (
        HealthRecord.query.filter(
            HealthRecord.next_due_date.isnot(None), HealthRecord.next_due_date <= soon
        )
        .order_by(HealthRecord.next_due_date)
        .all()
    )

    recent_sales = []
    sales_this_year_total = None
    if current_user.is_owner:
        recent_sales = Sale.query.order_by(Sale.sale_date.desc()).limit(5).all()
        sales_this_year_total = sum(
            (s.total_price for s in Sale.query.filter(Sale.sale_date >= date(today.year, 1, 1)).all()),
            0,
        )

    return render_template(
        "main/dashboard.html",
        counts_by_type=counts_by_type,
        counts_by_location=counts_by_location,
        bulls_available=bulls_available,
        yearlings_available=yearlings_available,
        bulls_committed_unassigned=bulls_committed_unassigned,
        yearlings_committed_unassigned=yearlings_committed_unassigned,
        upcoming_returns=upcoming_returns,
        upcoming_bookings=upcoming_bookings,
        overdue_vaccines=overdue_vaccines,
        recent_sales=recent_sales,
        sales_this_year_total=sales_this_year_total,
    )
