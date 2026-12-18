# CityRide: Taxi Booking Management System

## Setup
1. Install Python 3 and MySQL Server 8.0.16 or newer.
2. Run `database/taxi_booking.sql` in MySQL Workbench.
3. Put your MySQL password in `config.py`.
4. In this folder: `pip install -r requirements.txt`
5. Run: `python main.py`

Admin: admin@taxi.com / admin12345 (created on first run)

## Files
- main.py: window, login, registration, error messages
- ui.py: reusable forms, tables, sidebar
- authentication.py: validation and password hashing
- booking.py: fare, booking status and payment logic
- customer.py, driver.py, admin.py: dashboards
- database.py, config.py: MySQL connection

## Test checklist (tick after trying)
- [ ] Register a customer and a Sedan driver
- [ ] Duplicate email/phone and invalid input are refused
- [ ] Wrong password is refused; admin can log in
- [ ] Book 10 km Sedan: fare is Rs. 350
- [ ] A second open booking is refused
- [ ] Cancel a booking
- [ ] Driver rejects one ride, accepts another, starts and completes it
- [ ] With two app windows, two drivers cannot accept the same ride
- [ ] Payment, history, earnings and statistics are correct
- [ ] With MySQL stopped, a clear error appears

## Viva questions
**Why hash passwords?** The real password is never stored. PBKDF2 with a random salt makes guessing slow.

**What prevents SQL injection?** Values are passed separately using %s.

**Why use a transaction?** Related changes all succeed or all roll back, e.g. completing a ride and recording payment.

**How can two drivers not take one ride?** The update requires status = 'Pending', so only the first changes the row.

**How is one active ride per driver enforced?** A unique generated column, active_driver_id.

**Why store the fare in bookings?** Later rate changes must not alter old bills.

**Limitations?** Manual distance, no GPS or payment gateway, manual refresh, one vehicle per driver.
