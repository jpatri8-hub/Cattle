from datetime import date, timedelta

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app import db
from app.forms import RentalCheckForm, RentalForm, ReturnOneBullForm
from app.lifecycle import get_rental_out_location, log_location_change_seen_check
from app.models import (
    Animal, animal_sort_key, Buyer, Location, RENTAL_ACTIVE, RENTAL_BOOKED, RENTAL_CANCELLED,
    RENTAL_RETURNED, Rental, RentalCheck,
)

rentals_bp = Blueprint("rentals", __name__, url_prefix="/rentals")


def _resolve_end_date(form):
    """End date can be entered directly, or derived from a duration in days
    (duration=1 means a single-day rental: end_date == start_date, matching
    how Rental.revenue counts days). Returns (end_date, error_message)."""
    if form.end_date.data:
        return form.end_date.data, None
    if form.duration_days.data:
        if form.duration_days.data < 1:
            return None, "Duration must be at least 1 day."
        return form.start_date.data + timedelta(days=form.duration_days.data - 1), None
    return None, "Enter an end date, or a duration in days."


def _has_conflict(bull_ids, start_date, end_date, exclude_rental_id=None):
    if not bull_ids:
        return None
    query = Rental.query.filter(
        Rental.bulls.any(Animal.id.in_(bull_ids)),
        Rental.status.in_([RENTAL_BOOKED, RENTAL_ACTIVE]),
        Rental.start_date <= end_date,
        Rental.end_date >= start_date,
    )
    if exclude_rental_id:
        query = query.filter(Rental.id != exclude_rental_id)
    return query.first()


@rentals_bp.route("/")
@login_required
def list_rentals():
    status_filter = request.args.get("status", "")
    query = Rental.query
    if status_filter:
        query = query.filter_by(status=status_filter)
    else:
        query = query.filter(Rental.status != RENTAL_CANCELLED)
    rentals = query.order_by(Rental.start_date.asc()).all()
    return render_template("rentals/list.html", rentals=rentals, status_filter=status_filter)


@rentals_bp.route("/new", methods=["GET", "POST"])
@login_required
def new_rental():
    form = RentalForm()
    bulls = [a for a in sorted(Animal.query.filter_by(is_active=True).all(), key=animal_sort_key) if a.is_bull]
    form.bull_ids.choices = [
        (a.id, f"{a.display_id}{'' if a.is_rentable_available else ' (unavailable)'}") for a in bulls
    ]
    form.customer_id.choices = [(c.id, c.name) for c in Buyer.query.order_by(Buyer.name).all()]

    if not form.customer_id.choices:
        flash("Add a buyer/customer before booking a rental.", "warning")

    if request.method == "GET":
        preselect = request.args.get("bull_id", type=int)
        form.bull_ids.data = [preselect] if preselect else []
        preselect_buyer = request.args.get("buyer_id", type=int)
        if preselect_buyer:
            form.customer_id.data = preselect_buyer

    if form.validate_on_submit():
        bull_ids = form.bull_ids.data or []
        bull_count = form.bull_count.data
        end_date, end_date_error = _resolve_end_date(form)
        if end_date_error:
            flash(end_date_error, "danger")
        elif end_date < form.start_date.data:
            flash("End date must be on or after the start date.", "danger")
        elif not bull_ids and not bull_count:
            flash("Pick one or more bulls, or enter a number of bulls if it's too early to decide which one(s).", "danger")
        elif bull_ids and _has_conflict(bull_ids, form.start_date.data, end_date):
            flash("One or more selected bulls are already booked during part of this date range.", "danger")
        else:
            rental = Rental(
                bull_count=None if bull_ids else bull_count,
                customer_id=form.customer_id.data,
                start_date=form.start_date.data,
                end_date=end_date,
                rate=form.rate.data,
                rate_type=form.rate_type.data,
                deposit_amount=form.deposit_amount.data,
                is_yearling=form.is_yearling.data,
                contract_notes=form.contract_notes.data,
                created_by_id=current_user.id,
            )
            if bull_ids:
                rental.bulls = Animal.query.filter(Animal.id.in_(bull_ids)).all()
            db.session.add(rental)
            db.session.commit()
            flash("Rental booked.", "success")
            return redirect(url_for("rentals.view_rental", rental_id=rental.id))

    return render_template("rentals/form.html", form=form, title="Book a Rental")


@rentals_bp.route("/<int:rental_id>/edit", methods=["GET", "POST"])
@login_required
def edit_rental(rental_id):
    rental = Rental.query.get_or_404(rental_id)
    form = RentalForm(obj=rental)
    bulls = [a for a in sorted(Animal.query.filter_by(is_active=True).all(), key=animal_sort_key) if a.is_bull]
    form.bull_ids.choices = [
        (a.id, f"{a.display_id}{'' if a.is_rentable_available else ' (unavailable)'}") for a in bulls
    ]
    form.customer_id.choices = [(c.id, c.name) for c in Buyer.query.order_by(Buyer.name).all()]

    if request.method == "GET":
        form.bull_ids.data = [b.id for b in rental.bulls]
        form.customer_id.data = rental.customer_id

    if form.validate_on_submit():
        bull_ids = form.bull_ids.data or []
        bull_count = form.bull_count.data
        end_date, end_date_error = _resolve_end_date(form)
        if end_date_error:
            flash(end_date_error, "danger")
        elif end_date < form.start_date.data:
            flash("End date must be on or after the start date.", "danger")
        elif not bull_ids and not bull_count:
            flash("Pick one or more bulls, or enter a number of bulls if it's too early to decide which one(s).", "danger")
        elif bull_ids and _has_conflict(bull_ids, form.start_date.data, end_date, exclude_rental_id=rental.id):
            flash("One or more selected bulls are already booked during part of this date range.", "danger")
        else:
            rental.bulls = Animal.query.filter(Animal.id.in_(bull_ids)).all() if bull_ids else []
            rental.bull_count = None if bull_ids else bull_count
            rental.customer_id = form.customer_id.data
            rental.start_date = form.start_date.data
            rental.end_date = end_date
            rental.rate = form.rate.data
            rental.rate_type = form.rate_type.data
            rental.deposit_amount = form.deposit_amount.data
            rental.is_yearling = form.is_yearling.data
            rental.contract_notes = form.contract_notes.data
            db.session.commit()
            flash("Rental updated.", "success")
            return redirect(url_for("rentals.view_rental", rental_id=rental.id))

    return render_template("rentals/form.html", form=form, title=f"Edit Rental #{rental.id}", rental=rental)


@rentals_bp.route("/<int:rental_id>")
@login_required
def view_rental(rental_id):
    rental = Rental.query.get_or_404(rental_id)
    check_form = RentalCheckForm(date_recorded=date.today())
    check_form.location_id.choices = [(0, "-- N/A for Pickup; required for Return --")] + [
        (l.id, l.display_name) for l in Location.query.filter_by(is_active=True).order_by(Location.name).all()
    ]
    return_one_form = None
    if rental.status == RENTAL_ACTIVE and len(rental.bulls) > 1:
        return_one_form = ReturnOneBullForm(date_recorded=date.today())
        return_one_form.bull_id.choices = [(b.id, b.display_id) for b in rental.bulls]
        return_one_form.location_id.choices = [(0, "-- Pick a location --")] + [
            (l.id, l.display_name) for l in Location.query.filter_by(is_active=True).order_by(Location.name).all()
        ]
    return render_template(
        "rentals/detail.html", rental=rental, check_form=check_form, return_one_form=return_one_form,
    )


@rentals_bp.route("/<int:rental_id>/cancel", methods=["POST"])
@login_required
def cancel_rental(rental_id):
    rental = Rental.query.get_or_404(rental_id)
    if rental.status != RENTAL_BOOKED:
        flash(
            "Only a rental that's still Booked (not yet picked up) can be cancelled - "
            "log a return instead if the bull is already out.",
            "warning",
        )
    else:
        rental.status = RENTAL_CANCELLED
        db.session.commit()
        flash("Rental cancelled.", "success")
    return redirect(url_for("rentals.view_rental", rental_id=rental.id))


@rentals_bp.route("/<int:rental_id>/check", methods=["POST"])
@login_required
def add_check(rental_id):
    rental = Rental.query.get_or_404(rental_id)
    if not rental.bulls:
        flash("Assign at least one specific bull to this rental before logging a pickup/return check.", "warning")
        return redirect(url_for("rentals.view_rental", rental_id=rental.id))
    form = RentalCheckForm()
    form.location_id.choices = [(0, "-- N/A for Pickup; required for Return --")] + [
        (l.id, l.display_name) for l in Location.query.filter_by(is_active=True).order_by(Location.name).all()
    ]
    if form.validate_on_submit():
        if form.check_type.data == "return" and rental.status == RENTAL_ACTIVE and not form.location_id.data:
            flash(
                "Pick where the bull(s) are going back to - they were moved to "
                f'"{get_rental_out_location().name}" at pickup, so there\'s no real "current location" to keep.',
                "danger",
            )
            return redirect(url_for("rentals.view_rental", rental_id=rental.id))

        check = RentalCheck(
            rental_id=rental.id,
            check_type=form.check_type.data,
            condition_score=form.condition_score.data or None,
            condition_notes=form.condition_notes.data,
            date_recorded=form.date_recorded.data,
            recorded_by_id=current_user.id,
        )
        db.session.add(check)
        for bull in rental.bulls:
            bull.needs_check = False

        if form.check_type.data == "pickup" and rental.status == RENTAL_BOOKED:
            rental.status = RENTAL_ACTIVE
            out_location = get_rental_out_location()
            for bull in rental.bulls:
                log_location_change_seen_check(
                    bull, out_location.id, current_user.id,
                    date_recorded=form.date_recorded.data, notes="Picked up for rental - out on rent.",
                )
                bull.location_id = out_location.id
        elif form.check_type.data == "return" and rental.status == RENTAL_ACTIVE:
            rental.status = RENTAL_RETURNED
            rental.actual_return_date = form.date_recorded.data
            if form.condition_score.data:
                rental.return_condition_score = form.condition_score.data
            for bull in rental.bulls:
                log_location_change_seen_check(
                    bull, form.location_id.data, current_user.id,
                    date_recorded=form.date_recorded.data, notes="Seen - location updated on rental return.",
                )
                bull.location_id = form.location_id.data

        db.session.commit()
        flash("Check logged.", "success")
    else:
        flash("Could not log check - review the form.", "danger")
    return redirect(url_for("rentals.view_rental", rental_id=rental.id))


@rentals_bp.route("/<int:rental_id>/return-one", methods=["POST"])
@login_required
def return_one_bull(rental_id):
    """Return just one bull off an active multi-bull rental (e.g. it got hurt
    and came back early) without closing out the rental for the others."""
    rental = Rental.query.get_or_404(rental_id)
    if rental.status != RENTAL_ACTIVE or len(rental.bulls) < 2:
        flash("This only applies to an Active rental with more than one bull still out.", "warning")
        return redirect(url_for("rentals.view_rental", rental_id=rental.id))

    form = ReturnOneBullForm()
    form.bull_id.choices = [(b.id, b.display_id) for b in rental.bulls]
    form.location_id.choices = [(0, "-- Pick a location --")] + [
        (l.id, l.display_name) for l in Location.query.filter_by(is_active=True).order_by(Location.name).all()
    ]
    if form.validate_on_submit():
        if not form.location_id.data:
            flash(
                "Pick where this bull is going back to - it was moved to "
                f'"{get_rental_out_location().name}" at pickup, so there\'s no real "current location" to keep.',
                "danger",
            )
            return redirect(url_for("rentals.view_rental", rental_id=rental.id))

        bull = next((b for b in rental.bulls if b.id == form.bull_id.data), None)
        if not bull:
            flash("That bull isn't on this rental.", "danger")
            return redirect(url_for("rentals.view_rental", rental_id=rental.id))

        db.session.add(RentalCheck(
            rental_id=rental.id,
            bull_id=bull.id,
            check_type="return",
            condition_score=form.condition_score.data or None,
            condition_notes=form.condition_notes.data,
            date_recorded=form.date_recorded.data,
            recorded_by_id=current_user.id,
        ))
        bull.needs_check = False
        rental.bulls = [b for b in rental.bulls if b.id != bull.id]

        log_location_change_seen_check(
            bull, form.location_id.data, current_user.id,
            date_recorded=form.date_recorded.data, notes="Seen - location updated on partial rental return.",
        )
        bull.location_id = form.location_id.data

        if not rental.bulls:
            # that was the last bull still out - close out the rental same as a full return
            rental.status = RENTAL_RETURNED
            rental.actual_return_date = form.date_recorded.data
            if form.condition_score.data:
                rental.return_condition_score = form.condition_score.data

        db.session.commit()
        flash(f"{bull.display_id} returned and taken off this rental.", "success")
    else:
        flash("Could not log the return - review the form.", "danger")
    return redirect(url_for("rentals.view_rental", rental_id=rental.id))
