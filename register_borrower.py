import tkinter as tk
from tkinter import messagebox
from database_setup import get_connection
from datetime import date

def save_brrower(full_name, phone, address, id_number, job,
                 collateral_type, collateral_description, collateral_size, collateral_location,
                 guarantor, guarantorphone, window):

    # Check for empty required fields
    if not full_name or not phone or not id_number or not address or not job or not guarantor or not guarantorphone:
        messagebox.showwarning("Warning", "Please fill in all the required fields.")
        return

    # Collateral type and description are required
    if not collateral_type or not collateral_description:
        messagebox.showwarning("Warning", "Collateral Type and Item Description are required.")
        return

    # Location required for Car or Land
    if collateral_type in ("Car", "Land") and not collateral_location.strip():
        messagebox.showwarning("Warning", "Location is required for Car or Land collateral.")
        return

    # Validate NIN length
    if len(id_number) != 14:
        messagebox.showwarning("Warning", "Fill in the required number of characters")
        return

    # Validate phone length
    if len(phone) != 10:
        messagebox.showwarning("Warning", "Number should not be less than 10 or more character.")
        return

    # Validate guarantor phone length
    if len(guarantorphone) != 10:
        messagebox.showwarning("Warning", "Number should not be less than 10 or more character.")
        return

    try:
        connection = get_connection()
        cursor = connection.cursor()

        today = date.today()
        today_str = today.strftime("%Y-%m-%d")

        query = (
            "INSERT INTO borrowers "
            "(full_name, phone, address, occupation, "
            "collateral_type, collateral_description, collateral_size, collateral_location, "
            "id_number, guarantor_name, guarantor_phone, date_registered) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"
        )
        values = (
            full_name.title(),
            phone,
            address.title(),
            job.title(),
            collateral_type,
            collateral_description.title(),
            collateral_size.title() if collateral_size else "",
            collateral_location.title() if collateral_location else "",
            id_number,
            guarantor.title(),
            guarantorphone,
            today_str,
        )
        cursor.execute(query, values)

        connection.commit()
        cursor.close()
        connection.close()
        messagebox.showinfo("Success", f"{full_name} registered successfully.")
        window.destroy()

    except Exception as e:
        messagebox.showerror("Error", f"Full error: {str(e)}")
        print("ERROR:", e)


def open_register_borrower_window():
    win = tk.Tk()
    win.title("Register Borrower")
    win.geometry("500x620")
    win.configure(bg="navy")

    tk.Label(
        win,
        text="Register New Borrower",
        font=("Arial", 25, "bold"),
        bg="navy",
        fg="white",
    ).pack(pady=(10, 20))

    # Frame for all form fields
    frame1 = tk.Frame(win, relief="raised", bg="navy")
    frame1.pack(pady=10)

    # ── Full Name ──────────────────────────────────────────────────
    tk.Label(frame1, text="Full Name *", bg="navy", fg="white",
             font=("Arial", 10)).grid(row=0, column=0, sticky="w")
    name_entry = tk.Entry(frame1, font=("Arial", 13), width=28)
    name_entry.grid(row=1, column=0, padx=10, pady=6)

    # ── Address ────────────────────────────────────────────────────
    tk.Label(frame1, text="Address *", bg="navy", fg="white",
             font=("Arial", 10)).grid(row=0, column=1, sticky="w")
    address_entry = tk.Entry(frame1, font=("Arial", 13), width=28)
    address_entry.grid(row=1, column=1, padx=10, pady=6)

    # ── Phone ──────────────────────────────────────────────────────
    tk.Label(frame1, text="Phone Number *", bg="navy", fg="white",
             font=("Arial", 10)).grid(row=2, column=0, sticky="w")
    phone_entry = tk.Entry(frame1, font=("Arial", 13), width=28)
    phone_entry.grid(row=3, column=0, padx=10, pady=6)

    # ── Occupation ─────────────────────────────────────────────────
    tk.Label(frame1, text="Occupation *", bg="navy", fg="white",
             font=("Arial", 10)).grid(row=2, column=1, sticky="w")
    occupation_entry = tk.Entry(frame1, font=("Arial", 13), width=28)
    occupation_entry.grid(row=3, column=1, padx=10, pady=6)

    # ── National ID ────────────────────────────────────────────────
    tk.Label(frame1, text="National ID Number *", bg="navy", fg="white",
             font=("Arial", 10)).grid(row=4, column=0, sticky="w")
    id_entry = tk.Entry(frame1, font=("Arial", 13), width=28)
    id_entry.grid(row=5, column=0, padx=10, pady=6)

    # ── Collateral Type ────────────────────────────────────────────
    tk.Label(frame1, text="Collateral Type *", bg="navy", fg="white",
             font=("Arial", 10)).grid(row=4, column=1, sticky="w")
    collateral_type_var = tk.StringVar(value="Car")
    collateral_type_menu = tk.OptionMenu(
        frame1,
        collateral_type_var,
        "Car", "Land", "TV", "Motorcycle", "Electronics", "Other",
    )
    collateral_type_menu.config(font=("Arial", 12), width=24, bg="white")
    collateral_type_menu.grid(row=5, column=1, padx=10, pady=6)

    # ── Item Description / Model ───────────────────────────────────
    tk.Label(frame1, text="Item Description / Model *", bg="navy", fg="white",
             font=("Arial", 10)).grid(row=6, column=0, sticky="w")
    collateral_desc_entry = tk.Entry(frame1, font=("Arial", 13), width=28)
    collateral_desc_entry.grid(row=7, column=0, padx=10, pady=6)

    # ── Size / Dimensions ──────────────────────────────────────────
    tk.Label(frame1, text="Size / Dimensions", bg="navy", fg="white",
             font=("Arial", 10)).grid(row=6, column=1, sticky="w")
    collateral_size_entry = tk.Entry(frame1, font=("Arial", 13), width=28)
    collateral_size_entry.grid(row=7, column=1, padx=10, pady=6)

    # ── Location ───────────────────────────────────────────────────
    tk.Label(frame1, text="Location", bg="navy", fg="white",
             font=("Arial", 10)).grid(row=8, column=0, sticky="w")
    collateral_loc_entry = tk.Entry(frame1, font=("Arial", 13), width=28)
    collateral_loc_entry.grid(row=9, column=0, padx=10, pady=6)

    # ── Guarantor Name ─────────────────────────────────────────────
    tk.Label(frame1, text="Guarantor Name *", bg="navy", fg="white",
             font=("Arial", 10)).grid(row=10, column=0, sticky="w")
    guarantor_entry = tk.Entry(frame1, font=("Arial", 13), width=28)
    guarantor_entry.grid(row=11, column=0, padx=10, pady=6)

    # ── Guarantor Phone ────────────────────────────────────────────
    tk.Label(frame1, text="Guarantor Phone *", bg="navy", fg="white",
             font=("Arial", 10)).grid(row=10, column=1, sticky="w")
    GPhone_entry = tk.Entry(frame1, font=("Arial", 13), width=28)
    GPhone_entry.grid(row=11, column=1, padx=10, pady=6)

    # ── Buttons ────────────────────────────────────────────────────
    frame2 = tk.Frame(win, bg="navy", relief="raised")
    frame2.pack(pady=10)

    tk.Button(
        frame2,
        text="SAVE BORROWER",
        font=("Arial", 11, "bold"),
        bg="orange",
        fg="white",
        width=20,
        height=2,
        command=lambda: save_brrower(
            name_entry.get().strip(),
            phone_entry.get().strip(),
            address_entry.get().strip(),
            id_entry.get().strip(),
            occupation_entry.get().strip(),
            collateral_type_var.get(),
            collateral_desc_entry.get().strip(),
            collateral_size_entry.get().strip(),
            collateral_loc_entry.get().strip(),
            guarantor_entry.get().strip(),
            GPhone_entry.get().strip(),
            win,
        ),
    ).grid(row=0, column=0, padx=5, pady=10)

    tk.Button(
        frame2,
        text="Cancel",
        font=("Arial", 11),
        bg="red",
        fg="white",
        width=20,
        height=2,
        relief="raised",
        command=win.destroy,
    ).grid(row=0, column=1, padx=5, pady=10)

    win.mainloop()


if __name__ == "__main__":
    open_register_borrower_window()
