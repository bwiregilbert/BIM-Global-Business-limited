import tkinter as tk
from tkinter import messagebox
from database_setup import get_connection
import datetime as dt

def get_active_loans():
    '''Returns a list of tuples with active loans from two tables loans and borrowers'''
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("""
        SELECT loans.id, borrowers.full_name, loans.amount, loans.status
        FROM loans
        JOIN borrowers ON loans.borrower_id = borrowers.id
        WHERE loans.status = 'Active'
    """)
    loans = cursor.fetchall()
    cursor.close()
    connection.close()
    return loans

def save_repayment(loan_id, amount_paid, window):
    if not loan_id or not amount_paid:
        messagebox.showwarning("Warning", "Please fill in all fields!")
        return

    try:
        now = dt.datetime.now()
        date_paid = now.date().isoformat()
        time_paid = now.strftime("%H:%M:%S")
        connection = get_connection()
        cursor = connection.cursor()

        # Save repayment
        sql = "INSERT INTO repayments (loan_id, amount_paid, date_paid, time_paid) VALUES (%s, %s, %s, %s)"
        values = (loan_id, amount_paid, date_paid, time_paid)
        cursor.execute(sql, values)

        # Check total paid vs loan amount
        cursor.execute(
            "SELECT SUM(amount_paid) FROM repayments WHERE loan_id = %s",
            (loan_id,)
        )
        total_paid = cursor.fetchone()[0]

        cursor.execute(
            "SELECT amount FROM loans WHERE id = %s",
            (loan_id,)
        )
        loan_amount = cursor.fetchone()[0]

        # If fully paid update status to Completed
        if total_paid >= loan_amount:
            cursor.execute(
                "UPDATE loans SET status = 'Completed' WHERE id = %s",
                (loan_id,)
            )
            messagebox.showinfo("Success", "Repayment saved! Loan fully paid!")
        else:
            remaining = loan_amount - total_paid
            messagebox.showinfo("Success", f"Repayment saved!\nRemaining balance: UGX {remaining:,.0f}")

        connection.commit()
        cursor.close()
        connection.close()
        window.destroy()

    except Exception as e:
        messagebox.showerror("Error", f"Full error: {str(e)}")

def open_record_repayment_window():
    win = tk.Tk()
    win.title("Record Repayment")
    win.geometry("450x380")
    win.configure(bg="navy")

    tk.Label(
        win,
        text="Record Loan Repayment",
        font=("Arial", 25, "bold"),
        bg="navy",
        fg="white"
    ).pack(pady=15)

    # Loan selection
    tk.Label(win, text="Select Active Loan *", bg="navy", fg="white", font=("Arial", 10)).pack()

    loans = get_active_loans()
    loan_options = [f"{l[0]} - {l[1]} - UGX {l[2]:,.0f}" for l in loans]

    if not loan_options:
        messagebox.showwarning("No Loans", "No active loans found!")
        win.destroy()
        return

    selected_loan = tk.StringVar(win)
    selected_loan.set(loan_options[0])

    loan_menu = tk.OptionMenu(win, selected_loan, *loan_options)
    loan_menu.config(font=("Arial", 10), width=35, bg="white", fg="black")
    loan_menu["textvariable"] = selected_loan
    loan_menu.pack(pady=8)

    # Amount paid
    tk.Label(win, text="Amount Paid (UGX) *", bg="navy", fg="white", font=("Arial", 10)).pack()
    amount_entry = tk.Entry(win, font=("Arial", 11), width=30)
    amount_entry.pack(pady=8)

    # Save Button
    tk.Button(
        win,
        text="SAVE REPAYMENT",
        font=("Arial", 11, "bold"),
        bg="green",
        fg="white",
        width=20,
        height=2,
        command=lambda: save_repayment(
            selected_loan.get().split(" - ")[0],
            amount_entry.get().strip(),
            win
        )
    ).pack(pady=15)

    tk.Button(
        win,
        text="Cancel",
        font=("Arial", 10),
        bg="red",
        fg="white",
        width=10,
        command=win.destroy
    ).pack()

    win.mainloop()

if __name__ == "__main__":
    open_record_repayment_window()    