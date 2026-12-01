"""Cost/revenue accounting and herd performance metrics used by the reports module."""
from datetime import date, timedelta

from app.models import (
    Animal, animal_sort_key, AnimalType, AnimalTypeCostRate, BreedingGroup, CALF_QUALITY_SCALE,
    CalfRecord, ExposureRecord, FeedoutRecord, GRADE_SCALE, Sale, SaleCategory,
)


DAM_COST_DAYS_AT_WEANING = 365  # ~12 months of the dam's daily rate, transferred to the calf at weaning
CULL_BULL_SALE_CATEGORY_NAME = "cull bull sale"

# Animals that were already on the farm when this app went live never got a
# real weaning date recorded, so cost_for_animal's "no cost until weaned"
# rule would otherwise leave them at $0 forever. For that one-time initial
# herd load only (born before this date, still missing a weaned_date), cost
# accrues starting on this date instead. Any calf born on/after this date
# still follows the normal rule - no cost until an actual weaning date is
# recorded on its calf record.
INITIAL_LOAD_COST_CUTOVER = date(2026, 4, 1)


def _dam_weaning_transfer_amount(dam):
    """The one-time lump (12 months of her current type's daily rate) that
    moves from a dam's own cost to a calf's cost once that calf is weaned."""
    if not dam:
        return 0.0
    latest_rate = AnimalTypeCostRate.query.filter_by(
        animal_type_id=dam.animal_type_id
    ).order_by(AnimalTypeCostRate.effective_date.desc()).first()
    if not latest_rate:
        return 0.0
    return float(latest_rate.rate_per_day) * DAM_COST_DAYS_AT_WEANING


def cost_for_animal(animal, start=None, end=None):
    """Sums rate_per_day * days on farm using the AnimalTypeCostRate history in
    effect on each day of the range (rate can change over time).

    A recorded calf (has a CalfRecord) doesn't accrue its own upkeep cost
    until it's weaned - before that, its upkeep is assumed to be covered by
    its dam. At the moment of weaning, 12 months of the dam's daily rate
    transfers from her cost to the calf's as a one-time lump sum, and the
    calf's own cost starts accruing from the weaned date forward. This is a
    real (zero-sum) transfer: the same amount is subtracted from the dam for
    every calf of hers that's been weaned, so the combined dam+calf total is
    unchanged - it only shifts which animal the cost is attributed to.

    Animals from the initial herd load typically have no birth date and no
    calf record on file, so falling back to created_at (when the row was
    entered into the app) would badly undercount their real time on the
    farm. For anything entered before INITIAL_LOAD_COST_CUTOVER with no
    birth date - with or without a calf record - cost accrues starting on
    the cutover date instead."""
    calf_record = animal.calf_record
    dam_credit = 0.0
    if calf_record:
        if calf_record.weaned_date:
            start = start or calf_record.weaned_date
            dam_credit = _dam_weaning_transfer_amount(calf_record.dam)
        elif animal.birth_date and animal.birth_date >= INITIAL_LOAD_COST_CUTOVER:
            return 0.0  # a real, currently-nursing calf - dam covers cost until she's actually weaned
        else:
            # A calf record with no weaned_date and no birth date on/after the
            # cutover is from the initial herd load, not an actual current
            # nursing calf - accrue from the cutover instead of staying at $0.
            start = start or INITIAL_LOAD_COST_CUTOVER

    if start is None and not animal.birth_date:
        # No calf record and no recorded birth date - most of the initial
        # herd load. created_at only reflects when the record was entered
        # into the app, not how long the animal's actually been on the farm,
        # so for anything entered before the cutover, accrue from the
        # cutover instead. Anything entered after the cutover is a normal
        # new addition, so created_at (today, in practice) stays the fallback.
        created_date = animal.created_at.date() if animal.created_at else None
        if created_date and created_date < INITIAL_LOAD_COST_CUTOVER:
            start = INITIAL_LOAD_COST_CUTOVER

    own_start = start or animal.birth_date or (animal.created_at.date() if animal.created_at else None)
    own_end = end or animal.departure_date or date.today()

    own_cost = 0.0
    if own_start and own_start <= own_end:
        rates = AnimalTypeCostRate.query.filter_by(
            animal_type_id=animal.animal_type_id
        ).order_by(AnimalTypeCostRate.effective_date).all()
        for i, r in enumerate(rates):
            seg_start = max(own_start, r.effective_date)
            seg_end = rates[i + 1].effective_date - timedelta(days=1) if i + 1 < len(rates) else own_end
            seg_end = min(seg_end, own_end)
            if seg_start <= seg_end:
                days = (seg_end - seg_start).days + 1
                own_cost += days * float(r.rate_per_day)

    if animal.purchase_price:
        own_cost += float(animal.purchase_price)

    weaned_calf_count = sum(1 for c in animal.calf_records_as_dam if c.weaned_date)
    dam_debit = weaned_calf_count * _dam_weaning_transfer_amount(animal) if weaned_calf_count else 0.0

    return own_cost + dam_credit - dam_debit


def animal_sale_revenue(animal):
    return sum(float(line.price) for line in animal.sale_lines)


def animal_rental_revenue(animal):
    if not animal.is_bull:
        return 0.0
    # Rental.revenue is the TOTAL for the whole rental (rate x number of
    # bulls on it) - credit each bull only its share, not the full total,
    # or a multi-bull rental's revenue gets counted once per bull on it.
    total = 0.0
    for r in animal.rentals:
        n = len(r.bulls) or 1
        total += float(r.revenue) / n
    return total


def animal_revenue(animal):
    return animal_sale_revenue(animal) + animal_rental_revenue(animal)


def bull_lifetime_revenue(bull):
    return animal_revenue(bull)


def net_margin_by_type():
    results = {}
    for t in AnimalType.query.order_by(AnimalType.name).all():
        animals = Animal.query.filter_by(animal_type_id=t.id).all()
        cost = sum(cost_for_animal(a) for a in animals)
        rental_revenue = sum(animal_rental_revenue(a) for a in animals)
        revenue = sum(animal_sale_revenue(a) for a in animals) + rental_revenue
        results[t.name] = {
            "type_id": t.id,
            "count": len(animals),
            "cost": round(cost, 2),
            "revenue": round(revenue, 2),
            "rental_revenue": round(rental_revenue, 2),
            "net": round(revenue - cost, 2),
        }
    return results


def net_margin_by_animal(type_id, year=None):
    """Per-animal cost/revenue/net for one animal type, restricted to
    animals currently on the farm or that departed during the given
    calendar year (defaults to the current year)."""
    year = year or date.today().year
    animals = sorted(Animal.query.filter_by(animal_type_id=type_id).all(), key=animal_sort_key)
    rows = []
    for a in animals:
        if not (a.is_active or (a.departure_date and a.departure_date.year == year)):
            continue
        cost = round(cost_for_animal(a), 2)
        revenue = round(animal_revenue(a), 2)
        rows.append({"animal": a, "cost": cost, "revenue": revenue, "net": round(revenue - cost, 2)})
    rows.sort(key=lambda r: -r["net"])
    return rows


def _year_bounds(year):
    return date(year, 1, 1), date(year, 12, 31)


def weaning_rate(year):
    start, end = _year_bounds(year)
    exposed_ids = {
        e.animal_id for e in ExposureRecord.query.join(BreedingGroup)
        .filter(BreedingGroup.start_date >= start, BreedingGroup.start_date <= end).all()
    }
    calves = CalfRecord.query.filter(CalfRecord.calving_date >= start, CalfRecord.calving_date <= end).all()
    weaned = [c for c in calves if c.weaned_date]
    weights = [float(c.weaning_weight) for c in weaned if c.weaning_weight]
    exposed = len(exposed_ids)
    rate = (len(weaned) / exposed * 100) if exposed else None
    return {
        "year": year,
        "exposed": exposed,
        "weaned": len(weaned),
        "rate_pct": round(rate, 1) if rate is not None else None,
        "avg_weaning_weight": round(sum(weights) / len(weights), 1) if weights else None,
    }


def pregnancy_rate(year):
    start, end = _year_bounds(year)
    exposures = ExposureRecord.query.join(BreedingGroup).filter(
        BreedingGroup.start_date >= start, BreedingGroup.start_date <= end
    ).all()
    tested = [e for e in exposures if e.confirmed_bred is not None]
    confirmed = [e for e in tested if e.confirmed_bred]
    rate = (len(confirmed) / len(tested) * 100) if tested else None
    return {
        "year": year,
        "exposed": len(exposures),
        "tested": len(tested),
        "confirmed": len(confirmed),
        "rate_pct": round(rate, 1) if rate is not None else None,
    }


def death_loss_rate(year):
    start, end = _year_bounds(year)
    deaths = Animal.query.filter(
        Animal.departure_reason == "deceased",
        Animal.departure_date >= start, Animal.departure_date <= end,
    ).count()
    herd_present = Animal.query.filter(
        Animal.created_at <= end,
        (Animal.departure_date.is_(None)) | (Animal.departure_date >= start),
    ).count()
    rate = (deaths / herd_present * 100) if herd_present else None
    return {"year": year, "deaths": deaths, "herd_present": herd_present, "rate_pct": round(rate, 1) if rate is not None else None}


def feedout_rollup_by_parent(relation="sire"):
    records = FeedoutRecord.query.all()
    buckets = {}
    for r in records:
        animal = r.animal
        if not animal:
            continue
        parent = animal.sire if relation == "sire" else animal.dam
        if not parent:
            continue
        b = buckets.setdefault(parent, {"grades": [], "adgs": [], "count": 0})
        b["count"] += 1
        if r.steak_grade in GRADE_SCALE:
            b["grades"].append(GRADE_SCALE[r.steak_grade])
        adg = r.average_daily_gain
        if adg:
            b["adgs"].append(float(adg))
    result = []
    for parent, b in buckets.items():
        result.append({
            "parent": parent,
            "count": b["count"],
            "avg_grade_score": round(sum(b["grades"]) / len(b["grades"]), 2) if b["grades"] else None,
            "avg_adg": round(sum(b["adgs"]) / len(b["adgs"]), 2) if b["adgs"] else None,
        })
    result.sort(key=lambda x: (x["avg_grade_score"] is None, -(x["avg_grade_score"] or 0)))
    return result


def feedout_rollup_by_type():
    """Same grade/ADG rollup as feedout_rollup_by_parent, but grouped by the
    fed animal's own type (e.g. Steer, Commercial Bull Calf) instead of by
    sire/dam."""
    records = FeedoutRecord.query.all()
    buckets = {}
    for r in records:
        animal = r.animal
        if not animal or not animal.animal_type:
            continue
        atype = animal.animal_type
        b = buckets.setdefault(atype, {"grades": [], "adgs": [], "count": 0})
        b["count"] += 1
        if r.steak_grade in GRADE_SCALE:
            b["grades"].append(GRADE_SCALE[r.steak_grade])
        adg = r.average_daily_gain
        if adg:
            b["adgs"].append(float(adg))
    result = []
    for atype, b in buckets.items():
        result.append({
            "animal_type": atype,
            "count": b["count"],
            "avg_grade_score": round(sum(b["grades"]) / len(b["grades"]), 2) if b["grades"] else None,
            "avg_adg": round(sum(b["adgs"]) / len(b["adgs"]), 2) if b["adgs"] else None,
        })
    result.sort(key=lambda x: (x["avg_grade_score"] is None, -(x["avg_grade_score"] or 0)))
    return result


def bulls_culled(year):
    """Bulls sold under the "Cull Bull Sale" category during the year -
    that sale category is the source of truth for culled bulls, not a
    manual departure marking."""
    start, end = _year_bounds(year)
    category = next(
        (c for c in SaleCategory.query.all() if c.name.strip().lower() == CULL_BULL_SALE_CATEGORY_NAME), None
    )
    if not category:
        return {"year": year, "count": 0}
    sales = Sale.query.filter(
        Sale.sale_category_id == category.id, Sale.sale_date >= start, Sale.sale_date <= end,
    ).all()
    culled_bull_ids = {
        line.animal_id for s in sales for line in s.lines if line.animal and line.animal.is_bull
    }
    return {"year": year, "count": len(culled_bull_ids)}


FLAGGED_HEALTH_STATUSES = ("Sick", "Injured", "Other")


def animals_needing_attention():
    """Active animals whose most recent last-seen check flagged them Sick,
    Injured, or Other, grouped by location. An animal with no checks at all,
    or whose latest check was Healthy, is left off the list."""
    animals = sorted(Animal.query.filter_by(is_active=True).all(), key=animal_sort_key)
    groups = {}
    for a in animals:
        latest_check = a.last_seen_checks[0] if a.last_seen_checks else None
        if not latest_check or latest_check.health_status not in FLAGGED_HEALTH_STATUSES:
            continue
        location_name = a.location.display_name if a.location else "No Location"
        groups.setdefault(location_name, []).append({
            "animal": a,
            "status": latest_check.health_status,
            "notes": latest_check.notes,
            "date": latest_check.date_recorded,
        })
    return [(name, groups[name]) for name in sorted(groups.keys())]


def calf_performance_by_parent(relation="sire"):
    """Rolls up CalfRecords by sire or dam: count, average weaning weight,
    average age at weaning (days), and average calf quality score."""
    records = CalfRecord.query.all()
    buckets = {}
    for r in records:
        parent = r.sire if relation == "sire" else r.dam
        if not parent:
            continue
        b = buckets.setdefault(parent, {"count": 0, "weights": [], "ages": [], "quality_scores": []})
        b["count"] += 1
        if r.weaning_weight:
            b["weights"].append(float(r.weaning_weight))
        age = r.weaning_age_days
        if age is not None:
            b["ages"].append(age)
        if r.quality in CALF_QUALITY_SCALE:
            b["quality_scores"].append(CALF_QUALITY_SCALE[r.quality])

    result = []
    for parent, b in buckets.items():
        result.append({
            "parent": parent,
            "count": b["count"],
            "avg_weaning_weight": round(sum(b["weights"]) / len(b["weights"]), 1) if b["weights"] else None,
            "avg_weaning_age_days": round(sum(b["ages"]) / len(b["ages"]), 1) if b["ages"] else None,
            "avg_quality_score": round(sum(b["quality_scores"]) / len(b["quality_scores"]), 2) if b["quality_scores"] else None,
        })
    result.sort(key=lambda x: (x["avg_quality_score"] is None, -(x["avg_quality_score"] or 0)))
    return result
