"""
borrower_statement.py — Borrower Repayment Statement PDF Generator

Generates a bank-style repayment statement PDF for a selected borrower,
accessible from the Dashboard.

Implements:
  - query_borrower_data(borrower_id)   : DB query, returns nested dict
  - compute_running_balances(...)       : pure Decimal arithmetic
  - generate_statement_pdf(...)         : ReportLab PDF production  (task 3.4)
  - open_borrower_statement_window(...) : Tkinter dialog             (task 3.4)
"""

import tkinter as tk
from tkinter import messagebox
import os
import datetime
from decimal import Decimal

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

from database_setup import get_connection


# ---------------------------------------------------------------------------
# Data access
# ---------------------------------------------------------------------------

def query_borrower_data(borrower_id: int) -> dict:
    """
    Query all loans and repayments for the given borrower.

    Returns a nested dict:
    {
        "borrower": {"id": int, "full_name": str, "phone": str},
        "loans": [
            {
                "loan_id": int,
                "amount": Decimal,
                "interest_rate": Decimal,
                "duration_months": int,
                "date_issued": date,
                "due_date": date,
                "status": str,
                "repayments": [
                    {"id": int, "amount_paid": Decimal, "date_paid": date},
                    ...
                ]
            },
            ...
        ]
    }

    Returns an empty loans list when the borrower has no loans.
    Raises an exception if the borrower is not found or the DB query fails.
    """
    connection = get_connection()
    cursor = connection.cursor()
    try:
        # -- borrower row --
        cursor.execute(
            "SELECT id, full_name, phone FROM borrowers WHERE id = %s",
            (borrower_id,)
        )
        row = cursor.fetchone()
        if row is None:
            raise ValueError(f"Borrower with id {borrower_id} not found.")

        borrower = {
            "id": row[0],
            "full_name": row[1],
            "phone": row[2],
        }

        # -- loans for this borrower --
        cursor.execute(
            """
            SELECT id, amount, interest_rate, duration_months,
                   date_issued, due_date, status
            FROM loans
            WHERE borrower_id = %s
            ORDER BY date_issued ASC
            """,
            (borrower_id,)
        )
        loan_rows = cursor.fetchall()

        loans = []
        for loan_row in loan_rows:
            loan_id = loan_row[0]

            # -- repayments for this loan, ordered by date_paid ASC --
            cursor.execute(
                """
                SELECT id, amount_paid, date_paid, time_paid
                FROM repayments
                WHERE loan_id = %s
                ORDER BY date_paid ASC, time_paid ASC
                """,
                (loan_id,)
            )
            repayment_rows = cursor.fetchall()

            repayments = [
                {
                    "id": r[0],
                    "amount_paid": Decimal(str(r[1])),
                    "date_paid": r[2],
                    "time_paid": r[3],  # may be None for old records
                }
                for r in repayment_rows
            ]

            loans.append({
                "loan_id": loan_id,
                "amount": Decimal(str(loan_row[1])),
                "interest_rate": Decimal(str(loan_row[2])),
                "duration_months": loan_row[3],
                "date_issued": loan_row[4],
                "due_date": loan_row[5],
                "status": loan_row[6],
                "repayments": repayments,
            })

        return {"borrower": borrower, "loans": loans}

    finally:
        cursor.close()
        connection.close()


# ---------------------------------------------------------------------------
# Pure computation
# ---------------------------------------------------------------------------

def compute_running_balances(loan_amount, repayments: list) -> list:
    """
    Given a loan amount and a list of repayments (each a dict with
    at least 'amount_paid'), return a new list where each item is the
    original repayment dict augmented with:

      - running_total    : Decimal — cumulative amount paid up to and
                           including this row
      - remaining_balance: Decimal — loan_amount minus running_total

    Repayments must already be ordered by date_paid ascending.
    Returns an empty list when repayments is empty.
    """
    if not repayments:
        return []

    loan_amount = Decimal(str(loan_amount))
    running_total = Decimal("0")
    result = []

    for repayment in repayments:
        running_total += Decimal(str(repayment["amount_paid"]))
        augmented = dict(repayment)           # shallow copy — don't mutate input
        augmented["running_total"] = running_total
        augmented["remaining_balance"] = loan_amount - running_total
        result.append(augmented)

    return result


# ---------------------------------------------------------------------------
# PDF generation
# ---------------------------------------------------------------------------

def generate_statement_pdf(borrower_data: dict) -> str:
    """
    Build a bank-style repayment statement PDF using ReportLab and save it
    to the working directory.

    Returns the filename: Statement_{BorrowerName}_{YYYY-MM-DD}.pdf
    """
    borrower = borrower_data["borrower"]
    loans = borrower_data["loans"]

    today_str = datetime.date.today().strftime("%Y-%m-%d")
    safe_name = borrower["full_name"].replace(" ", "_")
    filename = f"Statement_{safe_name}_{today_str}.pdf"

    doc = SimpleDocTemplate(filename, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []

    # ---- Style definitions ----
    title_style = ParagraphStyle(
        "title",
        parent=styles["Heading1"],
        fontSize=18,
        textColor=colors.darkblue,
        spaceAfter=5,
        alignment=1,
    )
    subtitle_style = ParagraphStyle(
        "subtitle",
        parent=styles["Normal"],
        fontSize=11,
        textColor=colors.grey,
        spaceAfter=3,
        alignment=1,
    )
    section_title_style = ParagraphStyle(
        "section_title",
        parent=styles["Heading2"],
        fontSize=14,
        textColor=colors.white,
        backColor=colors.darkblue,
        alignment=1,
        spaceAfter=10,
        spaceBefore=5,
        leftIndent=-20,
        rightIndent=-20,
        borderPad=8,
    )
    normal_style = ParagraphStyle(
        "normal",
        parent=styles["Normal"],
        fontSize=11,
        spaceAfter=5,
    )
    footer_style = ParagraphStyle(
        "footer",
        parent=styles["Normal"],
        fontSize=9,
        textColor=colors.grey,
        alignment=1,
    )

    # ---- Header (same as loan_receipt.py) ----
    story.append(Paragraph("BIM GLOBAL BUSINESS LTD", title_style))
    story.append(Paragraph("Lugazi, Buikwe District, Uganda", subtitle_style))
    story.append(Paragraph("Loan Management System", subtitle_style))
    story.append(Spacer(1, 0.2 * inch))

    # ---- Statement title ----
    story.append(Paragraph("BORROWER REPAYMENT STATEMENT", section_title_style))
    story.append(Spacer(1, 0.2 * inch))

    # ---- Borrower info ----
    borrower_info = [
        ["Borrower Name:", borrower["full_name"]],
        ["Phone:", borrower["phone"]],
        ["Statement Date:", today_str],
    ]
    info_table = Table(borrower_info, colWidths=[2.0 * inch, 4.0 * inch])
    info_table.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 11),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
        ("PADDING", (0, 0), (-1, -1), 6),
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [colors.white, colors.lightblue]),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 0.3 * inch))

    # ---- Loans ----
    for loan in loans:
        loan_id = loan["loan_id"]
        amount = loan["amount"]
        date_issued = str(loan["date_issued"])
        due_date = str(loan["due_date"])
        status = loan["status"]

        # Loan header row
        loan_header_text = (
            f"Loan #{loan_id} | Amount: UGX {float(amount):,.0f} | "
            f"Issued: {date_issued} | Due: {due_date} | Status: {status}"
        )
        loan_header_style = ParagraphStyle(
            f"loan_header_{loan_id}",
            parent=styles["Normal"],
            fontSize=11,
            textColor=colors.white,
            backColor=colors.darkblue,
            spaceAfter=6,
            spaceBefore=10,
            borderPad=6,
        )
        story.append(Paragraph(loan_header_text, loan_header_style))

        repayments = loan["repayments"]

        if not repayments:
            story.append(Paragraph("No repayments recorded for this loan.", normal_style))
        else:
            rows_with_balance = compute_running_balances(amount, repayments)

            # Table header
            table_data = [
                ["No.", "Date Paid", "Time Paid", "Amount Paid (UGX)", "Running Total (UGX)", "Remaining Balance (UGX)"]
            ]

            for idx, row in enumerate(rows_with_balance, start=1):
                time_str = str(row["time_paid"]) if row.get("time_paid") else "—"
                table_data.append([
                    str(idx),
                    str(row["date_paid"]),
                    time_str,
                    f"{float(row['amount_paid']):,.0f}",
                    f"{float(row['running_total']):,.0f}",
                    f"{float(row['remaining_balance']):,.0f}",
                ])

            col_widths = [0.4*inch, 1.1*inch, 0.9*inch, 1.4*inch, 1.4*inch, 1.5*inch]
            repayment_table = Table(table_data, colWidths=col_widths)
            repayment_table.setStyle(TableStyle([
                # Header row
                ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.lightblue]),
                ("PADDING", (0, 0), (-1, -1), 5),
            ]))
            story.append(repayment_table)

        story.append(Spacer(1, 0.2 * inch))

    # ---- Footer ----
    story.append(Spacer(1, 0.3 * inch))
    story.append(Paragraph("This statement is computer generated.", footer_style))
    story.append(Paragraph(
        f"Generated on: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        footer_style,
    ))

    doc.build(story)
    return filename


# ---------------------------------------------------------------------------
# Tkinter dialog
# ---------------------------------------------------------------------------

def open_borrower_statement_window(parent):
    """
    Open the borrower repayment statement dialog as a Toplevel child of parent.
    Allows staff to select a borrower and generate their statement PDF.
    """
    win = tk.Toplevel(parent)
    win.title("Borrower Repayment Statement")
    win.geometry("400x300")
    win.configure(bg="white")
    win.resizable(False, False)

    # ---- Header label ----
    tk.Label(
        win,
        text="Generate Repayment Statement",
        font=("Arial", 13, "bold"),
        bg="navy",
        fg="white",
    ).pack(fill="x", ipady=8)

    # ---- Load borrowers from DB ----
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute("SELECT id, full_name FROM borrowers ORDER BY full_name ASC")
        borrower_rows = cursor.fetchall()
        cursor.close()
        connection.close()
    except Exception as e:
        messagebox.showerror("Error", f"Failed to load borrowers:\n{str(e)}")
        win.destroy()
        return

    if not borrower_rows:
        messagebox.showwarning(
            "No Borrowers",
            "No borrowers registered. Please register a borrower first."
        )
        win.destroy()
        return

    # Format options as "ID - Full Name"
    borrower_options = [f"{row[0]} - {row[1]}" for row in borrower_rows]

    # ---- Selection area ----
    select_frame = tk.Frame(win, bg="white")
    select_frame.pack(pady=30, padx=20, fill="x")

    tk.Label(
        select_frame,
        text="Select Borrower:",
        font=("Arial", 11),
        bg="white",
    ).pack(anchor="w", pady=(0, 5))

    selected_var = tk.StringVar(win, value=borrower_options[0])
    selected_var.set(borrower_options[0])
    option_menu = tk.OptionMenu(select_frame, selected_var, *borrower_options)
    option_menu.config(font=("Arial", 10), width=30, bg="white")
    option_menu["textvariable"] = selected_var
    option_menu.pack(anchor="w")

    # ---- Generate button action ----
    def generate_pdf():
        selected = selected_var.get()
        try:
            borrower_id = int(selected.split(" - ")[0])
        except (ValueError, IndexError):
            messagebox.showerror("Error", "Invalid borrower selection.")
            return

        try:
            data = query_borrower_data(borrower_id)
        except Exception as e:
            messagebox.showerror("Error", f"Database error:\n{str(e)}")
            return

        if not data["loans"]:
            messagebox.showinfo("No Records", "No loan records found for this borrower.")
            return

        try:
            filename = generate_statement_pdf(data)
        except Exception as e:
            messagebox.showerror("Error", f"Could not generate PDF:\n{str(e)}")
            return

        messagebox.showinfo("Success", f"Statement saved as:\n{filename}")
        try:
            os.startfile(filename)
        except Exception as e:
            messagebox.showerror("Error", f"Could not open PDF:\n{str(e)}")

    # ---- Buttons ----
    btn_frame = tk.Frame(win, bg="white")
    btn_frame.pack(pady=20)

    tk.Button(
        btn_frame,
        text="Generate PDF",
        font=("Arial", 11, "bold"),
        bg="green",
        fg="white",
        width=15,
        command=generate_pdf,
    ).pack(side="left", padx=10)

    tk.Button(
        btn_frame,
        text="Close",
        font=("Arial", 11, "bold"),
        bg="red",
        fg="white",
        width=10,
        command=win.destroy,
    ).pack(side="left", padx=10)
