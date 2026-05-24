import tkinter as tk
from tkinter import messagebox
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
import datetime
import os

def generate_receipt(loan_id, borrower_name, amount, interest_rate, duration, date_issued, due_date):
    
    # Create filename
    filename = f"Loan_Receipt_{loan_id}_{borrower_name.replace(' ', '_')}.pdf"
    
    # Create PDF
    doc = SimpleDocTemplate(filename, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []

    # Title style
    title_style = ParagraphStyle(
        "title",
        parent=styles["Heading1"],
        fontSize=18,
        textColor=colors.darkblue,
        spaceAfter=5,
        alignment=1
    )

    # Subtitle style
    subtitle_style = ParagraphStyle(
        "subtitle",
        parent=styles["Normal"],
        fontSize=11,
        textColor=colors.grey,
        spaceAfter=3,
        alignment=1
    )

    # Normal style
    normal_style = ParagraphStyle(
        "normal",
        parent=styles["Normal"],
        fontSize=11,
        spaceAfter=5
    )

    # Header
    story.append(Paragraph("BIM GLOBAL BUSINESS LTD", title_style))
    story.append(Paragraph("Lugazi, Buikwe District, Uganda", subtitle_style))
    story.append(Paragraph("Loan Management System", subtitle_style))
    story.append(Spacer(1, 0.2 * inch))

    # Receipt title
    story.append(Paragraph("LOAN DISBURSEMENT RECEIPT", ParagraphStyle(
        "receipt_title",
        parent=styles["Heading2"],
        fontSize=14,
        textColor=colors.white,
        backColor=colors.darkblue,
        alignment=1,
        spaceAfter=10,
        spaceBefore=5,
        leftIndent=-20,
        rightIndent=-20,
        borderPad=8
    )))

    story.append(Spacer(1, 0.2 * inch))

    # Receipt details table
    interest_amount = float(amount) * float(interest_rate) / 100
    total_payable = float(amount) + interest_amount

    data = [
        ["Receipt No:", f"REC-{loan_id:04d}"],
        ["Date Issued:", str(date_issued)],
        ["", ""],
        ["BORROWER DETAILS", ""],
        ["Borrower Name:", borrower_name],
        ["", ""],
        ["LOAN DETAILS", ""],
        ["Loan Amount:", f"UGX {float(amount):,.0f}"],
        ["Interest Rate:", f"{interest_rate}%"],
        ["Interest Amount:", f"UGX {interest_amount:,.0f}"],
        ["Total Payable:", f"UGX {total_payable:,.0f}"],
        ["Duration:", f"{duration} Months"],
        ["Date Issued:", str(date_issued)],
        ["Due Date:", str(due_date)],
        ["Status:", "ACTIVE"],
    ]

    table = Table(data, colWidths=[2.5 * inch, 3.5 * inch])
    table.setStyle(TableStyle([
        # Header rows styling
        ("BACKGROUND", (0, 3), (1, 3), colors.darkblue),
        ("TEXTCOLOR", (0, 3), (1, 3), colors.white),
        ("BACKGROUND", (0, 6), (1, 6), colors.darkblue),
        ("TEXTCOLOR", (0, 6), (1, 6), colors.white),
        ("FONTNAME", (0, 3), (1, 3), "Helvetica-Bold"),
        ("FONTNAME", (0, 6), (1, 6), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 11),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [colors.white, colors.lightblue]),
        ("ALIGN", (1, 0), (1, -1), "LEFT"),
        ("PADDING", (0, 0), (-1, -1), 8),
        # Total payable highlight
        ("BACKGROUND", (0, 10), (1, 10), colors.orange),
        ("TEXTCOLOR", (0, 10), (1, 10), colors.white),
        ("FONTNAME", (0, 10), (1, 10), "Helvetica-Bold"),
    ]))

    story.append(table)
    story.append(Spacer(1, 0.3 * inch))

    # Footer
    story.append(Paragraph(
        "This receipt is computer generated and is valid without a signature.",
        ParagraphStyle("footer", parent=styles["Normal"], fontSize=9, textColor=colors.grey, alignment=1)
    ))
    story.append(Paragraph(
        f"Generated on: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        ParagraphStyle("footer2", parent=styles["Normal"], fontSize=9, textColor=colors.grey, alignment=1)
    ))

    # Build PDF
    doc.build(story)
    return filename

def show_receipt_window(loan_id, borrower_name, amount, interest_rate, duration, date_issued, due_date):
    win = tk.Tk()
    win.title("Loan Receipt")
    win.geometry("400x450")
    win.configure(bg="navy")

    tk.Label(
        win,
        text="BIM GLOBAL BUSINESS LTD",
        font=("Arial", 14, "bold"),
        bg="navy",
        fg="white"
    ).pack(pady=10)

    tk.Label(
        win,
        text="LOAN DISBURSEMENT RECEIPT",
        font=("Arial", 11, "bold"),
        bg="orange",
        fg="white"
    ).pack(fill="x", pady=5)

    # Receipt details
    details_frame = tk.Frame(win, bg="white")
    details_frame.pack(fill="x", padx=20, pady=10)

    interest_amount = float(amount) * float(interest_rate) / 100
    total_payable = float(amount) + interest_amount

    details = [
        ("Receipt No:", f"REC-{loan_id:04d}"),
        ("Borrower:", borrower_name),
        ("Loan Amount:", f"UGX {float(amount):,.0f}"),
        ("Interest ({interest_rate}%):", f"UGX {interest_amount:,.0f}"),
        ("Total Payable:", f"UGX {total_payable:,.0f}"),
        ("Duration:", f"{duration} Months"),
        ("Date Issued:", str(date_issued)),
        ("Due Date:", str(due_date)),
        ("Status:", "ACTIVE"),
    ]

    for label, value in details:
        row = tk.Frame(details_frame, bg="white")
        row.pack(fill="x", padx=10, pady=3)
        tk.Label(row, text=label, font=("Arial", 10, "bold"), bg="white", width=15, anchor="w").pack(side="left")
        tk.Label(row, text=value, font=("Arial", 10), bg="white", anchor="w").pack(side="left")

    # Buttons
    btn_frame = tk.Frame(win, bg="navy")
    btn_frame.pack(pady=15)

    tk.Button(
        btn_frame,
        text="📄 Save as PDF",
        font=("Arial", 11, "bold"),
        bg="orange",
        fg="white",
        width=15,
        command=lambda: save_pdf(loan_id, borrower_name, amount, interest_rate, duration, date_issued, due_date)
    ).pack(side="left", padx=10)

    tk.Button(
        btn_frame,
        text="Close",
        font=("Arial", 10),
        bg="red",
        fg="white",
        width=10,
        command=win.destroy
    ).pack(side="left", padx=10)

    win.mainloop()

def save_pdf(loan_id, borrower_name, amount, interest_rate, duration, date_issued, due_date):
    try:
        filename = generate_receipt(loan_id, borrower_name, amount, interest_rate, duration, date_issued, due_date)
        messagebox.showinfo("Success", f"Receipt saved as:\n{filename}")
        os.startfile(filename)
    except Exception as e:
        messagebox.showerror("Error", f"Could not save receipt: {str(e)}")