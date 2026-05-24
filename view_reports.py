import tkinter as tk
from tkinter import ttk
import mysql.connector
import datetime

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="bwire",
        database="bim_loan_system"
    )

def open_view_reports():
    win = tk.Tk()
    win.title("View Reports")
    win.geometry("800x500")
    win.configure(bg="navy")

    tk.Label(
        win,
        text="Loan Portfolio Report",
        font=("Arial", 14, "bold"),
        bg="navy",
        fg="white"
    ).pack(pady=10)

    # Create table frame
    frame = tk.Frame(win)
    frame.pack(fill="both", expand=True, padx=10, pady=10)

    # Create table with scrollbar
    scrollbar = tk.Scrollbar(frame)
    scrollbar.pack(side="right", fill="y")

    table = ttk.Treeview(
        frame,
        yscrollcommand=scrollbar.set,
        columns=("id", "borrower", "amount", "interest", "duration", "issued", "due", "status"),
        show="headings"
    )

    # Define column headings
    table.heading("id", text="Loan ID")
    table.heading("borrower", text="Borrower")
    table.heading("amount", text="Amount (UGX)")
    table.heading("interest", text="Interest %")
    table.heading("duration", text="Duration")
    table.heading("issued", text="Date Issued")
    table.heading("due", text="Due Date")
    table.heading("status", text="Status")

    # Set column widths
    table.column("id", width=60)
    table.column("borrower", width=120)
    table.column("amount", width=100)
    table.column("interest", width=80)
    table.column("duration", width=70)
    table.column("issued", width=90)
    table.column("due", width=90)
    table.column("status", width=80)

    table.pack(fill="both", expand=True)
    scrollbar.config(command=table.yview)

    # Load data from database
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute("""
            SELECT loans.id, borrowers.full_name, loans.amount,
            loans.interest_rate, loans.duration_months,
            loans.date_issued, loans.due_date, loans.status
            FROM loans
            JOIN borrowers ON loans.borrower_id = borrowers.id
            ORDER BY loans.id DESC
        """)
        rows = cursor.fetchall()
        cursor.close()
        connection.close()

        today = datetime.date.today().isoformat()

        for row in rows:
            loan_status = row[7]
            due_date = str(row[6])

            if loan_status == "Completed":
                table.insert("", "end", values=row, tags=("completed",))
            elif due_date < today and loan_status == "Active":
                # Overdue — past due date but not yet paid
                table.insert("", "end", values=row, tags=("overdue",))
            else:
                # Active and not yet due
                table.insert("", "end", values=row, tags=("active",))

        table.tag_configure("active", background="lightgreen")
        table.tag_configure("completed", background="lightgrey")
        table.tag_configure("overdue", background="red")

    except Exception as e:
        tk.Label(win, text=f"Error: {str(e)}", bg="navy", fg="red").pack()

    # Summary at bottom
    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("SELECT COUNT(*) FROM loans WHERE status='Active'")
        active_count = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM loans WHERE status='Completed'")
        completed_count = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM borrowers")
        borrower_count = cursor.fetchone()[0]

        today = datetime.date.today().isoformat()
        cursor.execute(
            "SELECT COUNT(*) FROM loans WHERE status='Active' AND due_date < %s",
            (today,)
        )
        overdue_count = cursor.fetchone()[0]

        cursor.close()
        connection.close()

        summary = f"Total Borrowers: {borrower_count}   |   Active: {active_count}   |   Overdue: {overdue_count}   |   Completed: {completed_count}"
        tk.Label(
            win,
            text=summary,
            font=("Arial", 10, "bold"),
            bg="navy",
            fg="white"
        ).pack(pady=10)

    except Exception as e:
        pass

    tk.Button(
        win,
        text="Close",
        font=("Arial", 10),
        bg="red",
        fg="white",
        width=10,
        command=win.destroy
    ).pack(pady=5)

    win.mainloop()