import frappe
from frappe.utils import getdate
from dal_hospitality.utils import money

WEEKDAY_FIELDS = {
    0: "monday_rate",
    1: "tuesday_rate",
    2: "wednesday_rate",
    3: "thursday_rate",
    4: "friday_rate",
    5: "saturday_rate",
    6: "sunday_rate",
}


def calculate_reservation_pricing(reservation_name):
    reservation = frappe.get_doc("Reservation", reservation_name)
    total = 0
    breakdown = []
    for row in reservation.room_details:
        row_total, nights = calculate_room_line_total(row, reservation.arrival_date, reservation.departure_date)
        row.total_amount = row_total if hasattr(row, 'total_amount') else row_total
        total += row_total
        breakdown.append({"room_type": row.room_type, "assigned_room": row.assigned_room, "amount": row_total, "nights": nights})
    reservation.total_estimated_amount = money(total)
    return {"total": money(total), "breakdown": breakdown}


def calculate_room_line_total(room_detail, arrival_date, departure_date):
    nights = max((getdate(departure_date) - getdate(arrival_date)).days, 1)
    base_rate = room_detail.base_rate or get_rate_from_plan(room_detail.rate_plan, arrival_date)
    total = money(base_rate) * nights
    total += money(room_detail.extra_bed_charge)
    return money(total), nights


def get_rate_from_plan(rate_plan_name, stay_date):
    if not rate_plan_name:
        return 0
    stay_date = getdate(stay_date)
    rows = frappe.get_all(
        "Seasonal Rate",
        filters={"rate_plan": rate_plan_name, "start_date": ["<=", stay_date], "end_date": [">=", stay_date]},
        fields=["name", "single_rate", "double_rate", "triple_rate"],
        order_by="start_date desc",
        limit=1,
    )
    if rows:
        return money(rows[0].single_rate)
    rate_plan = frappe.db.get_value("Rate Plan", rate_plan_name, ["default_rate", "name"], as_dict=True)
    return money(rate_plan.default_rate if rate_plan else 0)
