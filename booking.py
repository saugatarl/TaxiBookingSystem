from decimal import Decimal

from database import query, transaction


def vehicle_types():
    return [row["vehicle_type"] for row in query("SELECT vehicle_type FROM fare_rates")]


def calculate_fare(vehicle_type, distance_text):
    try:
        distance = round(float(distance_text), 2)
    except ValueError:
        raise ValueError("Distance must be a number.")
    if not 0 < distance <= 500:
        raise ValueError("Distance must be between 0 and 500 km.")
    rows = query("SELECT * FROM fare_rates WHERE vehicle_type = %s", (vehicle_type,))
    if not rows:
        raise ValueError("Select a vehicle type.")
    distance = Decimal(str(distance))
    fare = rows[0]["base_fare"] + distance * rows[0]["rate_per_km"]
    return distance, round(fare, 2)


def create_booking(customer_id, pickup, destination, vehicle_type, distance_text):
    if not pickup or not destination:
        raise ValueError("Enter both pickup and destination.")
    if pickup.lower() == destination.lower():
        raise ValueError("Pickup and destination cannot be the same.")
    distance, fare = calculate_fare(vehicle_type, distance_text)
    query("INSERT INTO bookings (customer_id, pickup_location, destination, "
          "vehicle_type, distance_km, fare) VALUES (%s, %s, %s, %s, %s, %s)",
          (customer_id, pickup, destination, vehicle_type, distance, fare))
    return fare


def require_change(count):
    if count == 0:
        raise ValueError("This action is not allowed for the ride's current status.")


def cancel(booking_id, customer_id):
    require_change(query(
        "UPDATE bookings SET status = 'Cancelled', cancelled_at = NOW() "
        "WHERE booking_id = %s AND customer_id = %s AND status IN ('Pending', 'Accepted')",
        (booking_id, customer_id)))


def accept(booking_id, driver_id):
    # "status = 'Pending'" ensures only the first driver can take the ride
    require_change(query(
        "UPDATE bookings b JOIN vehicles v "
        "ON v.vehicle_type = b.vehicle_type AND v.driver_id = %s "
        "SET b.driver_id = v.driver_id, b.vehicle_id = v.vehicle_id, "
        "b.status = 'Accepted', b.accepted_at = NOW() "
        "WHERE b.booking_id = %s AND b.status = 'Pending'",
        (driver_id, booking_id)))


def reject(booking_id, driver_id):
    query("INSERT IGNORE INTO ride_rejections (booking_id, driver_id) VALUES (%s, %s)",
          (booking_id, driver_id))


def start(booking_id, driver_id):
    require_change(query(
        "UPDATE bookings SET status = 'Started', started_at = NOW() "
        "WHERE booking_id = %s AND driver_id = %s AND status = 'Accepted'",
        (booking_id, driver_id)))


def complete(booking_id, driver_id, method, status):
    if method not in ("Cash", "Online") or status not in ("Paid", "Pending"):
        raise ValueError("Select the payment method and status.")

    def save(cursor):
        cursor.execute(
            "UPDATE bookings SET status = 'Completed', completed_at = NOW() "
            "WHERE booking_id = %s AND driver_id = %s AND status = 'Started'",
            (booking_id, driver_id))
        require_change(cursor.rowcount)
        cursor.execute(
            "INSERT INTO payments (booking_id, amount, method, status, paid_at) "
            "SELECT booking_id, fare, %s, %s, IF(%s = 'Paid', NOW(), NULL) "
            "FROM bookings WHERE booking_id = %s",
            (method, status, status, booking_id))

    transaction(save)


def mark_paid(booking_id, driver_id):
    require_change(query(
        "UPDATE payments p JOIN bookings b ON b.booking_id = p.booking_id "
        "SET p.status = 'Paid', p.paid_at = NOW() "
        "WHERE p.booking_id = %s AND b.driver_id = %s AND p.status = 'Pending'",
        (booking_id, driver_id)))
