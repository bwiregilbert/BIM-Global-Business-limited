import tkinter as tk
from tkinter import messagebox
from database_setup import get_connection
import datetime as dt
from  loan_receipt import  show_receipt_window

def get_borrowers():
    """Returns all borrowers registered"""
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute("SELECT id, full_name FROM borrowers")
        borrowers = cursor.fetchall()
        cursor.close()
        connection.close()
        return borrowers
    except Exception as e:
        messagebox.showerror("Error",f"{str(e)}")

def save_loan(borrower_id,borrower_name, amount, interest_rate, duration, window):
    if not borrower_id or not borrower_name  or not amount or not interest_rate or not duration:
        messagebox.showwarning("Warning", "Please fill in all fields!")
        return
    
    try:
        date_issued = dt.date.today().isoformat()
        due_date = (dt.date.today() + dt.timedelta(days=int(duration) * 30)).isoformat()

        connection = get_connection()
        cursor = connection.cursor()
        sql = "INSERT INTO loans (borrower_id, amount, interest_rate, duration_months, date_issued, due_date, status) VALUES (%s, %s, %s, %s, %s, %s, %s)"
        values = (borrower_id, amount, interest_rate, duration, date_issued, due_date, "Active")
        cursor.execute(sql, values)
        connection.commit()

        # Get the loan id just created
        loan_id = cursor.lastrowid
        cursor.close()
        connection.close()

        messagebox.showinfo("Success", "Loan applied successfully!")
        window.destroy()

        # Show receipt
        show_receipt_window(loan_id,borrower_name,amount,interest_rate,
            duration,
            date_issued,
            due_date
        )
        
    except Exception as e:
        messagebox.showerror("Error", f"Full error: {str(e)}")

def open_apply_loan_window(parent=None):
    """
    Open the Apply for Loan window.

    If parent is provided (called from Dashboard): creates a tk.Toplevel(parent)
    so the Dashboard remains the single tk.Tk root. The parent's mainloop drives
    this window — no mainloop() call is made here.

    If parent is None (standalone __main__ use): creates a temporary tk.Tk root,
    then opens the window as a Toplevel of that root and starts mainloop() on the
    temporary root.
    """
    if parent is None:
        # Standalone mode: create a temporary root to host the Toplevel
        root = tk.Tk()
        root.withdraw()  # hide the blank root window
        win = tk.Toplevel(root)
    else:
        root = None
        win = tk.Toplevel(parent)

    win.title("Apply for Loan")
    win.geometry("450x450")
    win.configure(bg="navy")

    tk.Label(
        win,
        text="Apply for Loan",
        font=("Arial", 25, "bold"),
        bg="navy",
        fg="white"
    ).pack(pady=15)

    # Borrower selection
    tk.Label(win, text="Select Borrower *", bg="navy", fg="white", font=("Arial", 10)).pack()

    borrowers = get_borrowers()
    borrower_names = [f"{b[0]} - {b[1]}" for b in borrowers]

    if not borrower_names:
        messagebox.showwarning("Warning", "No borrowers registered. Please register a borrower first.")
        win.destroy()
        if root is not None:
            root.destroy()
        return

    # StringVar must be created relative to the window so it persists correctly
    selected_borrower = tk.StringVar(win)
    selected_borrower.set(borrower_names[0])

    borrower_menu = tk.OptionMenu(win, selected_borrower, *borrower_names)
    borrower_menu.config(font=("Arial", 10), width=25)
    borrower_menu.pack(pady=5)

    # Loan Amount
    tk.Label(win, text="Loan Amount (UGX) *", bg="navy", fg="white", font=("Arial", 10)).pack()
    amount_entry = tk.Entry(win, font=("Arial", 11), width=30)
    amount_entry.pack(pady=5)

    # Interest Rate
    tk.Label(win, text="Interest Rate (%) *", bg="navy", fg="white", font=("Arial", 10)).pack()
    interest_entry = tk.Entry(win, font=("Arial", 11), width=30)
    interest_entry.pack(pady=5)

    # Duration
    tk.Label(win, text="Duration (Months) *", bg="navy", fg="white", font=("Arial", 10)).pack()
    duration_entry = tk.Entry(win, font=("Arial", 11), width=30)
    duration_entry.pack(pady=5)

    # Save Button
    tk.Button(
        win,
        text="SAVE LOAN",
        font=("Arial", 11, "bold"),
        bg="green",
        fg="white",
        width=20,
        height=2,
        command=lambda: save_loan(
            selected_borrower.get().split(" - ")[0],
            selected_borrower.get().split(" - ")[1],
            amount_entry.get().strip(),
            interest_entry.get().strip(),
            duration_entry.get().strip(),
            win
        )
    ).pack(pady=20)

    tk.Button(
        win,
        text="Cancel",
        font=("Arial", 10),
        bg="red",
        fg="white",
        width=10,
        command=win.destroy
    ).pack()

    if root is not None:
        # Standalone mode: start the event loop on the temporary root
        root.mainloop()


if __name__ == "__main__":
    open_apply_loan_window()