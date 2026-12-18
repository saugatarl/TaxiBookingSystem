import booking
import ui
from database import query

RIDES = """SELECT b.booking_id AS ID, u.full_name AS Customer, u.phone AS Phone,
b.pickup_location AS Pickup, b.destination AS Destination, b.fare AS Fare,
b.status AS Status, p.status AS Payment
FROM bookings b JOIN users u ON u.user_id = b.customer_id
LEFT JOIN payments p ON p.booking_id = b.booking_id """


def action(frame, text, selected, function, user, refresh):
    def run():
        function(selected()["ID"], user["user_id"])
        refresh()

    ui.button(frame, text, run)


def requests_page(frame, user, refresh):
    me = user["user_id"]
    rows = query(RIDES + """JOIN vehicles v ON v.vehicle_type = b.vehicle_type
        AND v.driver_id = %s WHERE b.status = 'Pending'
        AND b.booking_id NOT IN
            (SELECT booking_id FROM ride_rejections WHERE driver_id = %s)
        AND NOT EXISTS (SELECT 1 FROM bookings a
            WHERE a.driver_id = %s AND a.status IN ('Accepted', 'Started'))""",
                 (me, me, me))
    selected = ui.table(frame, rows)
    action(frame, "Accept", selected, booking.accept, user, refresh)
    action(frame, "Reject", selected, booking.reject, user, refresh)
    ui.button(frame, "Refresh", refresh)


def active_page(frame, user, refresh):
    rows = query(RIDES + "WHERE b.driver_id = %s AND b.status IN ('Accepted', 'Started')",
                 (user["user_id"],))
    selected = ui.table(frame, rows)
    action(frame, "Start ride", selected, booking.start, user, refresh)
    payment = ui.form(frame, [("method", "Payment method", ["Cash", "Online"]),
                              ("status", "Payment status", ["Paid", "Pending"])])

    def finish(booking_id, driver_id):
        data = ui.values(payment)
        booking.complete(booking_id, driver_id, data["method"], data["status"])

    action(frame, "Complete ride", selected, finish, user, refresh)


def history_page(frame, user, refresh):
    me = (user["user_id"],)
    ui.table(frame, query(
        "SELECT COUNT(*) AS 'Completed rides', "
        "COALESCE(SUM(IF(p.status = 'Paid', p.amount, 0)), 0) AS 'Earned (Rs.)', "
        "COALESCE(SUM(IF(p.status = 'Pending', p.amount, 0)), 0) AS 'Unpaid (Rs.)' "
        "FROM bookings b JOIN payments p ON p.booking_id = b.booking_id "
        "WHERE b.driver_id = %s", me))
    selected = ui.table(frame, query(
        RIDES + "WHERE b.driver_id = %s AND b.status = 'Completed'", me))
    action(frame, "Mark as paid", selected, booking.mark_paid, user, refresh)


def profile_page(frame, user, refresh):
    ui.table(frame, query(
        "SELECT u.full_name AS Name, u.email AS Email, u.phone AS Phone, "
        "d.license_number AS License, v.registration_number AS Vehicle, "
        "v.model AS Model, v.vehicle_type AS Type FROM users u "
        "JOIN drivers d ON d.user_id = u.user_id "
        "LEFT JOIN vehicles v ON v.driver_id = d.user_id WHERE u.user_id = %s",
        (user["user_id"],)))


PAGES = {"Ride Requests": requests_page, "Active Ride": active_page,
         "History & Earnings": history_page, "Profile": profile_page}
