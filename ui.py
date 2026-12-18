import tkinter as tk
from tkinter import ttk

DARK, YELLOW, LIGHT = "#1f2937", "#fbbf24", "#f3f4f6"
FONT = ("Segoe UI", 10)
HEADING = ("Segoe UI", 18, "bold")


def clear(frame):
    for widget in frame.winfo_children():
        widget.destroy()


def button(parent, text, command, side=None):
    widget = tk.Button(parent, text=text, command=command, bg=YELLOW, fg=DARK,
                       font=("Segoe UI", 10, "bold"), relief="flat", padx=14, pady=4)
    widget.pack(side=side, padx=4, pady=6)
    return widget


def form(parent, fields):
    """fields: (key, label) or (key, label, list of choices)"""
    box = tk.Frame(parent, bg=parent["bg"])
    box.pack(pady=6)
    inputs = {}
    for row, field in enumerate(fields):
        key, label = field[0], field[1]
        tk.Label(box, text=label, font=FONT, bg=box["bg"]).grid(
            row=row, column=0, sticky="w", padx=8, pady=4)
        if len(field) == 3:
            widget = ttk.Combobox(box, values=field[2], state="readonly", width=28)
        else:
            secret = "*" if key in ("password", "confirm") else ""
            widget = ttk.Entry(box, width=31, show=secret)
        widget.grid(row=row, column=1, pady=4)
        inputs[key] = widget
    return inputs


def values(inputs):
    return {key: w.get() if key in ("password", "confirm") else w.get().strip()
            for key, w in inputs.items()}


def table(parent, rows):
    """Shows query results and returns a function that gives the selected row."""
    box = tk.Frame(parent)
    box.pack(fill="both", expand=True, padx=10, pady=6)
    columns = list(rows[0]) if rows else ["No records found"]
    tree = ttk.Treeview(box, columns=columns, show="headings", height=8)
    bar = ttk.Scrollbar(box, orient="horizontal", command=tree.xview)
    tree.configure(xscrollcommand=bar.set)
    for column in columns:
        tree.heading(column, text=column)
        tree.column(column, width=115, stretch=True)
    for index, row in enumerate(rows):
        shown = ["-" if v is None else v for v in row.values()]
        tree.insert("", "end", iid=str(index), values=shown)
    bar.pack(side="bottom", fill="x")
    tree.pack(fill="both", expand=True)

    def selected():
        if not tree.selection():
            raise ValueError("Select a row first.")
        return rows[int(tree.selection()[0])]

    selected.tree = tree
    return selected


def dashboard(root, user, pages, logout):
    clear(root)
    side = tk.Frame(root, bg=DARK, width=190)
    side.pack(side="left", fill="y")
    side.pack_propagate(False)
    content = tk.Frame(root, bg=LIGHT)
    content.pack(side="right", fill="both", expand=True)

    def show(name):
        clear(content)
        tk.Label(content, text=name, font=HEADING, bg=LIGHT).pack(pady=12)
        pages[name](content, user, lambda: show(name))

    tk.Label(side, text=user["full_name"], bg=DARK, fg=YELLOW,
             font=("Segoe UI", 12, "bold"), wraplength=170).pack(pady=20)
    for name in pages:
        tk.Button(side, text=name, command=lambda n=name: show(n), bg=DARK, fg="white",
                  relief="flat", font=FONT).pack(fill="x", pady=2)
    button(side, "Logout", logout, side="bottom")
    show(next(iter(pages)))
