import os
import tkinter as tk
from tkinter import messagebox

import mysql.connector

import admin
import authentication
import booking
import customer
import driverCopy-Item config.py config.example.py
import ui

IMAGE = os.path.join(os.path.dirname(__file__), "images", "taxi.jpg")
PAGES = {"customer": customer.PAGES, "driver": driver.PAGES, "admin": admin.PAGES}


def split_screen():
    ui.clear(root)
    left = tk.Frame(root, bg=ui.DARK, width=500)
    left.pack(side="left", fill="y")
    left.pack_propagate(False)
    tk.Label(left, text="CityRide Taxi", font=("Segoe UI", 24, "bold"),
             bg=ui.DARK, fg=ui.YELLOW).pack(pady=(60, 4))
    tk.Label(left, text="Your ride, a click away", font=ui.FONT,
             bg=ui.DARK, fg="white").pack(pady=(0, 30))
    try:
        from PIL import Image, ImageTk
        photo = ImageTk.PhotoImage(Image.open(IMAGE).resize((500, 375)))
        label = tk.Label(left, image=photo, bd=0)
        label.image = photo
        label.pack()
    except (ImportError, OSError):
        tk.Label(left, text="TAXI", font=("Segoe UI", 60), bg=ui.DARK, fg="white").pack()
    right = tk.Frame(root, bg="white")
    right.pack(side="right", fill="both", expand=True)
    return right


def show_login(is_admin=False):
    right = split_screen()
    title = "Admin Login" if is_admin else "Login"
    tk.Label(right, text=title, font=ui.HEADING, bg="white").pack(pady=(90, 20))
    inputs = ui.form(right, [("email", "Email"), ("password", "Password")])

    def login():
        user = authentication.login(inputs["email"].get(), inputs["password"].get(), is_admin)
        ui.dashboard(root, user, PAGES[user["role"]], show_login)

    ui.button(right, "Login", login)
    if is_admin:
        ui.button(right, "Back", show_login)
    else:
        ui.button(right, "Register as customer", lambda: show_register("customer"))
        ui.button(right, "Register as driver", lambda: show_register("driver"))
        ui.button(right, "Admin login", lambda: show_login(True))


def show_register(role):
    fields = [("name", "Full name"), ("email", "Email"), ("phone", "Phone"),
              ("password", "Password"), ("confirm", "Confirm password")]
    if role == "driver":
        fields += [("license", "License number"), ("registration", "Vehicle reg. number"),
                   ("model", "Vehicle model"),
                   ("type", "Vehicle type", booking.vehicle_types())]
    right = split_screen()
    tk.Label(right, text=f"{role.title()} Registration", font=ui.HEADING,
             bg="white").pack(pady=(40, 10))
    inputs = ui.form(right, fields)

    def save():
        authentication.register(ui.values(inputs), role)
        messagebox.showinfo("Success", "Account created. You can now log in.")
        show_login()

    ui.button(right, "Register", save)
    ui.button(right, "Back", show_login)


def show_error(error_type, error, trace):
    if isinstance(error, ValueError):
        message = str(error)
    elif isinstance(error, mysql.connector.Error) and error.errno == 1062:
        if "active_customer" in error.msg:
            message = "You already have an open booking."
        elif "active_driver" in error.msg:
            message = "You already have an active ride."
        else:
            message = "Duplicate value: " + error.msg
    elif isinstance(error, mysql.connector.Error):
        message = f"Database error: {error.msg}"
    else:
        message = f"Unexpected error: {error}"
    messagebox.showerror("Error", message)


root = tk.Tk()
root.title("Taxi Booking Management System")
root.geometry("1050x700")
root.report_callback_exception = show_error

try:
    authentication.create_admin()
    show_login()
    root.mainloop()
except mysql.connector.Error as error:
    messagebox.showerror("Cannot connect",
                         f"Check MySQL, config.py and the SQL script.\n\n{error}")
    root.destroy()
