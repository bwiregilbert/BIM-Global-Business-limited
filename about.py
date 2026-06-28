import tkinter as tk

def open_about_window():
    win = tk.Tk()
    win.title("About")
    win.geometry("500x550")
    win.configure(bg="navy")

    # Title
    tk.Label(
        win,
        text="BIM GLOBAL BUSINESS LTD",
        font=("Arial", 16, "bold"),
        bg="navy",
        fg="white"
    ).pack(pady=15)

    tk.Label(
        win,
        text="Digital Loan Management System",
        font=("Arial", 12),
        bg="navy",
        fg="orange"
    ).pack()

    tk.Label(
        win,
        text="Version 1.0",
        font=("Arial", 10),
        bg="navy",
        fg="lightgray"
    ).pack(pady=5)

    # Divider
    tk.Frame(win, bg="orange", height=2).pack(fill="x", padx=20, pady=10)

    # About text frame
    about_frame = tk.Frame(win, bg="white")
    about_frame.pack(fill="x", padx=20, pady=5)

    about_text = [
        ("System:", "Digital Loan Management System"),
        ("Organisation:", "BIM Global Business Ltd"),
        ("Location:", "Lugazi, Buikwe District, Uganda"),
        ("Purpose:", "To digitize loan management operations"),
        ("", ""),
        ("Developed by:", "Victoria University Students"),
        ("Course:", "Diploma in Information Technology"),
        ("Institution:", "Victoria University, Kampala"),
        ("Year:", "2026"),
    ]

    for label, value in about_text:
        if label == "" and value == "":
            tk.Frame(about_frame, bg="lightgray", height=1).pack(fill="x", padx=10, pady=5)
            continue
        row = tk.Frame(about_frame, bg="white")
        row.pack(fill="x", padx=10, pady=4)
        tk.Label(
            row,
            text=label,
            font=("Arial", 10, "bold"),
            bg="white",
            width=15,
            anchor="w"
        ).pack(side="left")
        tk.Label(
            row,
            text=value,
            font=("Arial", 10),
            bg="white",
            anchor="w"
        ).pack(side="left")

    # Divider
    tk.Frame(win, bg="orange", height=2).pack(fill="x", padx=20, pady=10)

    # Developers section
    tk.Label(
        win,
        text="Development Team",
        font=("Arial", 11, "bold"),
        bg="navy",
        fg="white"
    ).pack()

    developers = [
        "Patricia Namwirya",
        "Gilbert Bwire",
        "Davis Mutie Musyoka",
        "Natasha Mwesigwa",
        "Gloria Kyakimwa Mathe",
        "Isaac Lubwama",
    ]

    dev_frame = tk.Frame(win, bg="navy")
    dev_frame.pack(pady=5)

    for dev in developers:
        tk.Label(
            dev_frame,
            text=f"• {dev}",
            font=("Arial", 10),
            bg="navy",
            fg="lightgray"
        ).pack(anchor="w", padx=20)

    # Divider
    tk.Frame(win, bg="orange", height=2).pack(fill="x", padx=20, pady=10)

    # Supervisor
    tk.Label(
        win,
        text="Supervised by: Faculty of Science and Technology",
        font=("Arial", 10),
        bg="navy",
        fg="lightgray"
    ).pack()

    tk.Label(
        win,
        text="Victoria University, Kampala Uganda",
        font=("Arial", 10),
        bg="navy",
        fg="lightgray"
    ).pack()

    # Close button
    tk.Button(
        win,
        text="Close",
        font=("Arial", 10),
        bg="red",
        fg="white",
        width=10,
        command=win.destroy
    ).pack(pady=15)

    win.mainloop()

if __name__ == "__main__":
    open_about_window()    