from tkinter import messagebox

import booking
import ui
from authentication import validate_person
from database import query


def fill_on_select(selected, inputs, columns):
    def fill(event):
        row = selected()
        for key, column in columns.items():
            inputs[key].delete(0, "end")
            inputs[key].insert(0, row[column] or "")

    selected.tree.bind("<<TreeviewSelect>>", fill)


def users_page(role):
    def page(frame, user, refresh):
        selected = ui.table(frame, query(
            "SELECT user_id AS ID, full_name AS Name, email AS Email, phone AS Phone, "
            "IF(is_active, 'Yes', 'No') AS Active FROM users WHERE role = %s", (role,)))
        inputs = ui.form(frame, [("name", "Name"), ("phone", "Phone")])
        fill_on_select(selected, inputs, {"name": "Name", "phone": "Phone"})

        def save():
            data = ui.values(inputs)
            validate_person(data["name"], data["phone"])
            query("UPDATE users SET full_name = %s, phone = %s WHERE user_id = %s",
                  (data["name"], data["phone"], selected()["ID"]))
            refresh()

        def toggle():
            row = selected()
            if query("SELECT 1 FROM bookings WHERE (customer_id = %s OR driver_id = %s) "
                     "AND status IN ('Pending', 'Accepted', 'Started')",
                     (row["ID"], row["ID"])):
                raise ValueError("This user has an open booking.")
            query("UPDATE users SET is_active = NOT is_active WHERE user_id = %s",
                  (row["ID"],))
            refresh()

        ui.button(frame, "Save changes", save)
        ui.button(frame, "Activate / Deactivate", toggle)

    return page


def vehicles_page(frame, user, refresh):
    selected = ui.table(frame, query(
        "SELECT d.user_id AS 'Driver ID', u.full_name AS Driver, "
        "v.registration_number AS Registration, v.model AS Model, v.vehicle_type AS Type "
        "FROM drivers d JOIN users u ON u.user_id = d.user_id "
        "LEFT JOIN vehicles v ON v.driver_id = d.user_id"))
    inputs = ui.form(frame, [("registration", "Registration"), ("model", "Model"),
                             ("type", "Type", booking.vehicle_types())])

    def fill(event):
        row = selected()
        for key, column in (("registration", "Registration"), ("model", "Model")):
            inputs[key].delete(0, "end")
            inputs[key].insert(0, row[column] or "")
        inputs["type"].set(row["Type"] or "")

    selected.tree.bind("<<TreeviewSelect>>", fill)

    def save():
        data = ui.values(inputs)
        if not all(data.values()):
            raise ValueError("Fill in all vehicle details.")
        row = selected()
        details = (data["registration"].upper(), data["model"], data["type"], row["Driver ID"])
        if row["Registration"]:
            query("UPDATE vehicles SET registration_number = %s, model = %s, "
                  "vehicle_type = %s WHERE driver_id = %s", details)
        else:
            query("INSERT INTO vehicles (registration_number, model, vehicle_type, "
                  "driver_id) VALUES (%s, %s, %s, %s)", details)
        refresh()

    def delete():
        driver_id = selected()["Driver ID"]
        if messagebox.askyesno("Confirm", "Delete this vehicle?"):
            query("DELETE FROM vehicles WHERE driver_id = %s", (driver_id,))
            refresh()

    ui.button(frame, "Add / Update", save)
    ui.button(frame, "Delete", delete)


def bookings_page(frame, user, refresh):
    ui.table(frame, query(
        "SELECT b.booking_id AS ID, c.full_name AS Customer, d.full_name AS Driver, "
        "b.pickup_location AS Pickup, b.destination AS Destination, "
        "b.distance_km AS Km, b.fare AS Fare, b.status AS Status, "
        "b.created_at AS Booked, b.accepted_at AS Accepted, b.started_at AS Started, "
        "b.completed_at AS Completed, b.cancelled_at AS Cancelled "
        "FROM bookings b JOIN users c ON c.user_id = b.customer_id "
        "LEFT JOIN users d ON d.user_id = b.driver_id ORDER BY b.booking_id DESC"))


def payments_page(frame, user, refresh):
    ui.table(frame, query(
        "SELECT payment_id AS ID, booking_id AS Booking, amount AS Amount, "
        "method AS Method, status AS Status, paid_at AS 'Paid on' FROM payments"))


def fares_page(frame, user, refresh):
    selected = ui.table(frame, query(
        "SELECT vehicle_type AS Type, base_fare AS Base, rate_per_km AS 'Per km' "
        "FROM fare_rates"))
    inputs = ui.form(frame, [("base", "Base fare"), ("rate", "Rate per km")])
    fill_on_select(selected, inputs, {"base": "Base", "rate": "Per km"})

    def save():
        try:
            base, rate = float(inputs["base"].get()), float(inputs["rate"].get())
        except ValueError:
            raise ValueError("Fares must be numbers.")
        if not (0 <= base <= 10000 and 0 < rate <= 1000):
            raise ValueError("Enter base 0-10000 and rate above 0, up to 1000.")
        query("UPDATE fare_rates SET base_fare = %s, rate_per_km = %s "
              "WHERE vehicle_type = %s", (base, rate, selected()["Type"]))
        refresh()

    ui.button(frame, "Update fare", save)


def stats_page(frame, user, refresh):
    ui.table(frame, query("SELECT status AS Status, COUNT(*) AS Bookings "
                          "FROM bookings GROUP BY status"))
    ui.table(frame, query("SELECT COALESCE(SUM(amount), 0) AS 'Revenue received (Rs.)' "
                          "FROM payments WHERE status = 'Paid'"))


PAGES = {"Statistics": stats_page, "Customers": users_page("customer"),
         "Drivers": users_page("driver"), "Vehicles": vehicles_page,
         "Bookings": bookings_page, "Payments": payments_page, "Fare Rates": fares_page}
