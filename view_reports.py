import tkinter as tk
from tkinter import ttk, messagebox
from database_setup import get_connection
import datetime
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

# Module-level storage so the PDF button's command can access current results
_current_rows = []
_current_filters = {}


def validate_date(date_str: str) -> bool:
    """Return True if date_str is a valid YYYY-MM-DD calendar date, False otherwise."""
    if not date_str:
        return False
    try:
        datetime.datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def run_filter(filters: dict, table: ttk.Treeview, summary_label: tk.Label, pdf_btn: tk.Button) -> list:
    """
    Build and execute filtered query. Populate table and summary.
    Returns list of rows for PDF export.

    filters keys:
        borrower_name (str)
        date_from     (str, YYYY-MM-DD or empty)
        date_to       (str, YYYY-MM-DD or empty)
        status        (str — "All", "Active", "Completed", "Overdue")
    """
    global _current_rows, _current_filters

    date_from = filters.get("date_from", "").strip()
    date_to = filters.get("date_to", "").strip()
    borrower_name = filters.get("borrower_name", "").strip()
    status = filters.get("status", "All")

    # Validate date fields
    if date_from and not validate_date(date_from):
        messagebox.showwarning("Invalid Date", "Date From must be in YYYY-MM-DD format.")
        return []
    if date_to and not validate_date(date_to):
        messagebox.showwarning("Invalid Date", "Date To must be in YYYY-MM-DD format.")
        return []

    # Check date range order
    if date_from and date_to and date_from > date_to:
        messagebox.showwarning("Invalid Date Range", "Date From cannot be later than Date To.")
        return []

    # Build parameterised WHERE clauses
    conditions = []
    params = []

    if borrower_name:
        conditions.append("borrowers.full_name LIKE %s")
        params.append(f"%{borrower_name}%")

    if date_from:
        conditions.append("loans.date_issued >= %s")
        params.append(date_from)

    if date_to:
        conditions.append("loans.date_issued <= %s")
        params.append(date_to)

    if status and status != "All":
        if status == "Overdue":
            conditions.append("loans.status = 'Active' AND loans.due_date < CURDATE()")
        else:
            conditions.append("loans.status = %s")
            params.append(status)

    where_clause = ""
    if conditions:
        where_clause = "WHERE " + " AND ".join(conditions)

    sql = f"""
        SELECT loans.id, borrowers.full_name, loans.amount,
               loans.interest_rate, loans.duration_months,
               loans.date_issued, loans.due_date, loans.status
        FROM loans
        JOIN borrowers ON loans.borrower_id = borrowers.id
        {where_clause}
        ORDER BY loans.id DESC
    """

    # Execute query
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute(sql, params)
        rows = cursor.fetchall()
        cursor.close()
        connection.close()
    except Exception as e:
        messagebox.showerror("Database Error", f"Database error: {str(e)}")
        print("ERROR:", e)
        return []

    # Clear existing table contents
    for item in table.get_children():
        table.delete(item)

    if not rows:
        messagebox.showinfo("No Results", "No records match the selected filters.")
        summary_label.config(text="")
        pdf_btn.pack_forget()
        _current_rows = []
        _current_filters = filters
        return []

    # Populate table with colour tags
    today = datetime.date.today().isoformat()
    active_count = 0
    completed_count = 0
    overdue_count = 0

    for row in rows:
        loan_status = row[7]
        due_date = str(row[6])

        if loan_status == "Completed":
            table.insert("", "end", values=row, tags=("completed",))
            completed_count += 1
        elif loan_status == "Active" and due_date < today:
            table.insert("", "end", values=row, tags=("overdue",))
            overdue_count += 1
        else:
            table.insert("", "end", values=row, tags=("active",))
            if loan_status == "Active":
                active_count += 1

    # Update summary label
    summary_label.config(
        text=f"Active: {active_count}   |   Overdue: {overdue_count}   |   Completed: {completed_count}"
    )

    # Show Print PDF button now that results are available
    pdf_btn.pack(pady=5)

    # Store for PDF export
    _current_rows = list(rows)
    _current_filters = dict(filters)

    return rows


def generate_report_pdf(rows: list, filters: dict) -> str:
    """
    Generate a PDF report for the given loan rows and filter criteria.
    Returns the filename of the saved PDF.
    """
    filename = f"LoanReport_{datetime.datetime.now().strftime('%Y-%m-%d_%H%M%S')}.pdf"
    doc = SimpleDocTemplate(filename, pagesize=A4, topMargin=0.5 * inch, bottomMargin=0.5 * inch)
    styles = getSampleStyleSheet()
    story = []

    # ── Styles ────────────────────────────────────────────────────────────────
    title_style = ParagraphStyle(
        "report_title",
        parent=styles["Heading1"],
        fontSize=20,
        textColor=colors.darkblue,
        spaceAfter=4,
        alignment=1,  # centred
        fontName="Helvetica-Bold",
    )
    subtitle_style = ParagraphStyle(
        "report_subtitle",
        parent=styles["Normal"],
        fontSize=13,
        textColor=colors.darkblue,
        spaceAfter=6,
        alignment=1,
    )
    meta_style = ParagraphStyle(
        "report_meta",
        parent=styles["Normal"],
        fontSize=9,
        textColor=colors.grey,
        spaceAfter=2,
        alignment=1,
    )
    footer_style = ParagraphStyle(
        "report_footer",
        parent=styles["Normal"],
        fontSize=9,
        textColor=colors.grey,
        spaceBefore=8,
        alignment=1,
    )

    # ── Header ────────────────────────────────────────────────────────────────
    story.append(Paragraph("BIM GLOBAL BUSINESS LTD", title_style))
    story.append(Paragraph("Loan Portfolio Report", subtitle_style))

    # ── Filter criteria ───────────────────────────────────────────────────────
    criteria_parts = []
    if filters.get("borrower_name", "").strip():
        criteria_parts.append(f"Borrower: {filters['borrower_name'].strip()}")
    if filters.get("date_from", "").strip():
        criteria_parts.append(f"Date From: {filters['date_from'].strip()}")
    if filters.get("date_to", "").strip():
        criteria_parts.append(f"Date To: {filters['date_to'].strip()}")
    if filters.get("status", "All") not in ("All", ""):
        criteria_parts.append(f"Status: {filters['status']}")
    if criteria_parts:
        story.append(Paragraph(" | ".join(criteria_parts), meta_style))

    # ── Generation date ───────────────────────────────────────────────────────
    story.append(Paragraph(
        f"Generated on: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        meta_style
    ))
    story.append(Spacer(1, 0.25 * inch))

    # ── Data table ────────────────────────────────────────────────────────────
    col_headers = ["Loan ID", "Borrower", "Amount (UGX)", "Interest %", "Duration", "Date Issued", "Due Date", "Status"]
    table_data = [col_headers]

    today = datetime.date.today().isoformat()
    active_count = 0
    completed_count = 0
    overdue_count = 0

    # Track which rows are overdue so we can colour the Status cell
    row_status_tags = []  # "active" | "overdue" | "completed"

    for row in rows:
        loan_id, borrower, amount, interest, duration, date_issued, due_date, status = row
        formatted_amount = f"{float(amount):,.0f}"
        table_data.append([
            str(loan_id),
            str(borrower),
            formatted_amount,
            f"{interest}%",
            f"{duration} mo",
            str(date_issued),
            str(due_date),
            str(status),
        ])
        if status == "Completed":
            row_status_tags.append("completed")
            completed_count += 1
        elif status == "Active" and str(due_date) < today:
            row_status_tags.append("overdue")
            overdue_count += 1
        else:
            row_status_tags.append("active")
            if status == "Active":
                active_count += 1

    # Column widths (total ≈ page width minus margins)
    col_widths = [0.6 * inch, 1.4 * inch, 1.1 * inch, 0.7 * inch, 0.65 * inch, 0.9 * inch, 0.9 * inch, 0.75 * inch]

    data_table = Table(table_data, colWidths=col_widths, repeatRows=1)

    # Base style
    base_style = [
        # Header row
        ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 9),
        ("ALIGN", (0, 0), (-1, 0), "CENTER"),
        # Data rows
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 1), (-1, -1), 8),
        ("ALIGN", (2, 1), (2, -1), "RIGHT"),   # Amount right-aligned
        ("ALIGN", (3, 1), (3, -1), "CENTER"),  # Interest centred
        ("ALIGN", (4, 1), (4, -1), "CENTER"),  # Duration centred
        ("ALIGN", (7, 1), (7, -1), "CENTER"),  # Status centred
        ("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.lightblue]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]

    # Colour-code Status cells per row
    for i, tag in enumerate(row_status_tags):
        row_idx = i + 1  # offset for header row
        status_col = 7
        if tag == "active":
            base_style.append(("BACKGROUND", (status_col, row_idx), (status_col, row_idx), colors.green))
            base_style.append(("TEXTCOLOR", (status_col, row_idx), (status_col, row_idx), colors.white))
        elif tag == "completed":
            base_style.append(("BACKGROUND", (status_col, row_idx), (status_col, row_idx), colors.grey))
            base_style.append(("TEXTCOLOR", (status_col, row_idx), (status_col, row_idx), colors.white))
        elif tag == "overdue":
            base_style.append(("BACKGROUND", (status_col, row_idx), (status_col, row_idx), colors.red))
            base_style.append(("TEXTCOLOR", (status_col, row_idx), (status_col, row_idx), colors.white))

    data_table.setStyle(TableStyle(base_style))
    story.append(data_table)

    # ── Summary line ──────────────────────────────────────────────────────────
    summary_style = ParagraphStyle(
        "report_summary",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.darkblue,
        spaceBefore=10,
        spaceAfter=4,
        fontName="Helvetica-Bold",
        alignment=1,
    )
    story.append(Paragraph(
        f"Active: {active_count}  |  Overdue: {overdue_count}  |  Completed: {completed_count}",
        summary_style
    ))

    # ── Footer ────────────────────────────────────────────────────────────────
    story.append(Paragraph("This report is computer generated.", footer_style))

    doc.build(story)
    return filename


def open_view_reports_window():
    win = tk.Tk()
    win.title("View Reports")
    win.geometry("900x620")
    win.configure(bg="navy")

    tk.Label(
        win,
        text="Loan Portfolio Report",
        font=("Arial", 14, "bold"),
        bg="navy",
        fg="white"
    ).pack(pady=10)

    # ── Filter Panel ──────────────────────────────────────────────────────────
    filter_frame = tk.Frame(win, bg="navy", pady=5)
    filter_frame.pack(fill="x", padx=10)

    # Borrower Name
    tk.Label(filter_frame, text="Borrower Name:", bg="navy", fg="white",
             font=("Arial", 10)).grid(row=0, column=0, padx=5, pady=4, sticky="e")
    borrower_name_entry = tk.Entry(filter_frame, width=20, font=("Arial", 10))
    borrower_name_entry.grid(row=0, column=1, padx=5, pady=4, sticky="w")

    # Date From
    tk.Label(filter_frame, text="Date From (YYYY-MM-DD):", bg="navy", fg="white",
             font=("Arial", 10)).grid(row=0, column=2, padx=5, pady=4, sticky="e")
    date_from_entry = tk.Entry(filter_frame, width=14, font=("Arial", 10))
    date_from_entry.grid(row=0, column=3, padx=5, pady=4, sticky="w")

    # Date To
    tk.Label(filter_frame, text="Date To (YYYY-MM-DD):", bg="navy", fg="white",
             font=("Arial", 10)).grid(row=0, column=4, padx=5, pady=4, sticky="e")
    date_to_entry = tk.Entry(filter_frame, width=14, font=("Arial", 10))
    date_to_entry.grid(row=0, column=5, padx=5, pady=4, sticky="w")

    # Status dropdown
    tk.Label(filter_frame, text="Status:", bg="navy", fg="white",
             font=("Arial", 10)).grid(row=0, column=6, padx=5, pady=4, sticky="e")
    status_var = tk.StringVar(win, value="All")
    status_menu = tk.OptionMenu(filter_frame, status_var, "All", "Active", "Completed", "Overdue")
    status_menu.config(font=("Arial", 10), width=10, textvariable=status_var)
    status_menu["textvariable"] = status_var
    status_menu.grid(row=0, column=7, padx=5, pady=4, sticky="w")

    # ── Table Frame ───────────────────────────────────────────────────────────
    frame = tk.Frame(win)
    frame.pack(fill="both", expand=True, padx=10, pady=5)

    scrollbar = tk.Scrollbar(frame)
    scrollbar.pack(side="right", fill="y")

    table = ttk.Treeview(
        frame,
        yscrollcommand=scrollbar.set,
        columns=("id", "borrower", "amount", "interest", "duration", "issued", "due", "status"),
        show="headings"
    )

    table.heading("id", text="Loan ID")
    table.heading("borrower", text="Borrower")
    table.heading("amount", text="Amount (UGX)")
    table.heading("interest", text="Interest %")
    table.heading("duration", text="Duration")
    table.heading("issued", text="Date Issued")
    table.heading("due", text="Due Date")
    table.heading("status", text="Status")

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

    # Colour tags
    table.tag_configure("active", background="lightgreen")
    table.tag_configure("completed", background="lightgrey")
    table.tag_configure("overdue", background="red")

    # ── Summary Label ─────────────────────────────────────────────────────────
    summary_label = tk.Label(
        win,
        text="",
        font=("Arial", 10, "bold"),
        bg="navy",
        fg="white"
    )
    summary_label.pack(pady=4)

    # ── Print PDF button (hidden until first successful search) ───────────────
    pdf_btn = tk.Button(
        win,
        text="Print PDF",
        font=("Arial", 10),
        bg="darkgreen",
        fg="white",
        width=14,
        command=lambda: None  # replaced below after on_print_pdf is defined
    )
    # Do NOT pack pdf_btn yet — run_filter() will show it after results are found

    def on_print_pdf():
        if not _current_rows:
            messagebox.showwarning("Warning", "No records to export. Please run a search first.")
            return
        try:
            filename = generate_report_pdf(_current_rows, _current_filters)
            messagebox.showinfo("Success", f"Report saved as:\n{filename}")
            os.startfile(filename)
        except Exception as e:
            messagebox.showerror("Error", f"Could not generate PDF: {str(e)}")

    pdf_btn.config(command=on_print_pdf)

    # ── Search / Filter Button ────────────────────────────────────────────────
    def on_search():
        filters = {
            "borrower_name": borrower_name_entry.get(),
            "date_from": date_from_entry.get(),
            "date_to": date_to_entry.get(),
            "status": status_var.get(),
        }
        run_filter(filters, table, summary_label, pdf_btn)

    search_btn = tk.Button(
        filter_frame,
        text="Search / Filter",
        font=("Arial", 10, "bold"),
        bg="orange",
        fg="black",
        command=on_search
    )
    search_btn.grid(row=0, column=8, padx=10, pady=4)

    # ── Close Button ──────────────────────────────────────────────────────────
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
