from tkinter import messagebox

import booking
import ui
from database import query

HISTORY = """SELECT b.booking_id AS ID, b.pickup_location AS Pickup,
b.destination AS Destination, b.fare AS Fare, b.status AS Status,
u.full_name AS Driver, v.registration_number AS Vehicle, b.created_at AS Booked
FROM bookings b LEFT JOIN users u ON u.user_id = b.driver_id
LEFT JOIN vehicles v ON v.vehicle_id = b.vehicle_id
WHERE b.customer_id = %s ORDER BY b.booking_id DESC"""


def book_page(frame, user, refresh):
    inputs = ui.form(frame, [("pickup", "Pickup location"), ("destination", "Destination"),
                             ("type", "Vehicle type", booking.vehicle_types()),
                             ("distance", "Distance (km)")])

    def estimate():
        data = ui.values(inputs)
        fare = booking.calculate_fare(data["type"], data["distance"])[1]
        messagebox.showinfo("Estimate", f"Estimated fare: Rs. {fare}")

    def submit():
        data = ui.values(inputs)
        fare = booking.create_booking(user["user_id"], data["pickup"], data["destination"],
                                      data["type"], data["distance"])
        messagebox.showinfo("Booked", f"Request sent. Fare: Rs. {fare}")
        refresh()

    ui.button(frame, "View fare", estimate)
    ui.button(frame, "Book taxi", submit)


def history_page(frame, user, refresh):
    selected = ui.table(frame, query(HISTORY, (user["user_id"],)))

    def cancel():
        booking_id = selected()["ID"]
        if messagebox.askyesno("Confirm", "Cancel this booking?"):
            booking.cancel(booking_id, user["user_id"])
            refresh()

    ui.button(frame, "Cancel booking", cancel)
    ui.button(frame, "Refresh", refresh)


def profile_page(frame, user, refresh):
    ui.table(frame, query("SELECT full_name AS Name, email AS Email, phone AS Phone, "
                          "created_at AS Joined FROM users WHERE user_id = %s",
                          (user["user_id"],)))


PAGES = {"Book a Taxi": book_page, "My Bookings": history_page, "Profile": profile_page}
