import tkinter as tk
from tkinter import messagebox, ttk
from database_setup import get_connection

def open_edit_borrower(borrower_id, full_name, phone, address,occupation,collateral, id_number,guarantor_name,guarantor_phone, table_window):
    win = tk.Tk()
    win.title("Edit Borrower")
    win.geometry("450x400")
    win.configure(bg="navy")

    tk.Label(
        win,
        text="Edit Borrower Details",
        font=("Arial", 14, "bold"),
        bg="navy",
        fg="white"
    ).pack(pady=15)

    # Full Name
    tk.Label(win, text="Full Name *", bg="navy", fg="white", font=("Arial", 10)).pack()
    name_entry = tk.Entry(win, font=("Arial"), width=30)
    name_entry.insert(0, full_name)
    name_entry.pack(pady=5)

    # Phone
    tk.Label(win, text="Phone Number *", bg="navy", fg="white", font=("Arial", 10)).pack()
    phone_entry = tk.Entry(win, font=("Arial"), width=30)
    phone_entry.insert(0, phone)
    phone_entry.pack(pady=5)

    # Address
    tk.Label(win, text="Address", bg="navy", fg="white", font=("Arial", 10)).pack()
    address_entry = tk.Entry(win, font=("Arial"), width=30)
    address_entry.insert(0, address if address else "")
    address_entry.pack(pady=5)

    # ID Number
    tk.Label(win, text="National ID Number *", bg="navy", fg="white", font=("Arial", 10)).pack()
    id_entry = tk.Entry(win, font=("Arial"), width=30)
    id_entry.insert(0, id_number)
    id_entry.pack(pady=5)
    
    # occupation
    tk.Label(win,text="Occupation",bg="navy",fg="white",font=("Arial",10)).pack()
    occupation_entry = tk.Entry(win,font=("Arial"),width=30)
    occupation_entry.insert(0,occupation)
    occupation_entry.pack(pady=5)

    # collateral
    tk.Label(win,text="Collateral",bg="navy",fg="white",font=("Arial",10)).pack()
    collateral_entry = tk.Entry(win,font=("Arial"),width=30)
    collateral_entry.insert(0,collateral)
    collateral_entry.pack(pady=5)

    # guarantor name
    tk.Label(win,text="Guarantor name",bg="navy",fg="white",font=("Arial",10)).pack()
    guarantorname_entry = tk.Entry(win,font=("Arial"),width=30)
    guarantorname_entry.insert(0,guarantor_name)
    guarantorname_entry.pack(pady=5)

    #guarantor phone
    tk.Label(win,text="Guarantor phone",bg="navy",fg="white",font=("Arial",10)).pack()
    guarantorphone_entry = tk.Entry(win,font=("Arial"),width=30)
    guarantorphone_entry.insert(0,guarantor_phone)
    guarantorphone_entry.pack(pady=5)

    def update_borrower():
        new_name = name_entry.get().strip()
        new_phone = phone_entry.get().strip()
        new_address = address_entry.get().strip()
        new_id = id_entry.get().strip()
        new_occupation = occupation_entry.get().strip()
        new_guarantorphone = guarantorphone_entry.get().strip()
        new_guarantorname = guarantorname_entry.get().strip()
        new_collateral = collateral_entry.get().strip()

        if not new_name or not new_phone or not new_address or not new_id or not new_guarantorname or not new_guarantorphone or not new_occupation or not new_collateral:
            messagebox.showwarning("Warning", "Please fill in all required fields!")
            return

        try:
            connection = get_connection()
            cursor = connection.cursor()
            query = "UPDATE borrowers SET full_name=%s, phone=%s, address=%s,occupation=%s, collateral=%s, id_number=%s,guarantor_name=%s, guarantor_phone=%s  WHERE id=%s"
            values = (new_name, new_phone, new_address,new_occupation,new_collateral, new_id,new_guarantorname,new_guarantorphone, borrower_id)

            cursor.execute(query,values)

            connection.commit()
            cursor.close()
            connection.close()
            messagebox.showinfo("Success", f"{new_name} updated successfully!")
            win.destroy()
            # Refresh the search window
            table_window.destroy()
            open_search_borrower_window()

        except Exception as e:
            messagebox.showerror("Error", f"Full error: {str(e)}")

    # Update Button
    tk.Button(
        win,
        text="UPDATE BORROWER",
        font=("Arial", 11, "bold"),
        bg="orange",
        fg="white",
        width=20,
        height=2,
        command=update_borrower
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

def search(search_entry, table):
    keyword = search_entry.get()

    # Clear existing table rows
    for row in table.get_children():
        table.delete(row)

    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute("""
            SELECT borrowers.id, borrowers.full_name, borrowers.phone,
            borrowers.address,borrowers.occupation,borrowers.collateral,
            borrowers.id_number,
            borrowers.guarantor_name,
            borrowers.guarantor_phone, borrowers.date_registered,
            COUNT(loans.id) as total_loans
            FROM borrowers
            LEFT JOIN loans ON borrowers.id = loans.borrower_id
            WHERE borrowers.full_name LIKE %s
            OR borrowers.phone LIKE %s
            OR borrowers.id_number LIKE %s
            GROUP BY borrowers.id
        """, (f"%{keyword}%", f"%{keyword}%", f"%{keyword}%"))

        rows = cursor.fetchall()
        cursor.close()
        connection.close()

        if not rows:
            messagebox.showinfo("No Results", "No borrowers found!")
            return

        for row in rows:
            table.insert("", "end", values=row)

    except Exception as e:
        messagebox.showerror("Error", f"Full error: {str(e)}")

def load_all_borrowers(table):
    # Clear existing rows
    for row in table.get_children():
        table.delete(row)

    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute("""
            SELECT borrowers.id, borrowers.full_name, borrowers.phone,
            borrowers.address,borrowers.occupation,
            borrowers.collateral,borrowers.id_number,
            borrowers.guarantor_name,borrowers.guarantor_phone,borrowers.date_registered,
            COUNT(loans.id) as total_loans
            FROM borrowers
            LEFT JOIN loans ON borrowers.id = loans.borrower_id
            GROUP BY borrowers.id
            ORDER BY borrowers.full_name
        """)
        rows = cursor.fetchall()
        cursor.close()
        connection.close()

        for row in rows:
            table.insert("", "end", values=row)

    except Exception as e:
        messagebox.showerror("Error", f"Full error: {str(e)}")

def delete_selected(table, win):
    selected = table.selection()
    if not selected:
        messagebox.showwarning("Warning", "Please select a borrower to delete!")
        return

    values = table.item(selected[0])["values"]
    borrower_id = values[0]
    full_name = values[1]
    total_loans = values[10]

    # Check if borrower has loans
    if int(total_loans) > 0:
        messagebox.showerror(
            "Cannot Delete",
            f"{full_name} has {total_loans} loan(s) in the system!\nYou cannot delete a borrower with existing loans."
        )
        return

    # Confirm deletion
    confirm = messagebox.askyesno(
        "Confirm Delete",
        f"Are you sure you want to delete {full_name}?\nThis action cannot be undone!"
    )

    if confirm:
        try:
            connection = get_connection()
            cursor = connection.cursor()
            cursor.execute("DELETE FROM borrowers WHERE id = %s", (borrower_id,))
            connection.commit()
            cursor.close()
            connection.close()
            messagebox.showinfo("Success", f"{full_name} deleted successfully!")
            win.destroy()
            open_search_borrower_window()

        except Exception as e:
            messagebox.showerror("Error", f"Full error: {str(e)}")        

def edit_selected(table, win):
    selected = table.selection()
    if not selected:
        messagebox.showwarning("Warning", "Please select a borrower to edit!")
        return

    values = table.item(selected[0])["values"]
    borrower_id = values[0]
    full_name = values[1]
    phone = values[2]
    address = values[3]
    id_number = values[4]
    occupation = values[5]
    collateral = values[6]
    guarantor_name = values[7]
    guarantor_phone = values[8]


    open_edit_borrower(
        borrower_id,
        full_name,
        phone,
        address,
        id_number,
        occupation,
        collateral,
        guarantor_name,
        guarantor_phone,
        win
        )

def open_search_borrower_window():
    win = tk.Tk()
    win.title("Search Borrowers")
    win.geometry("800x500")
    win.configure(bg="navy")

    tk.Label(
        win,
        text="Search Borrowers",
        font=("Arial", 14, "bold"),
        bg="navy",
        fg="white"
    ).pack(pady=10)

    # Search bar frame
    search_frame = tk.Frame(win, bg="navy")
    search_frame.pack(pady=5)

    tk.Label(
        search_frame,
        text="Search by Name, Phone or ID:",
        bg="navy",
        fg="white",
        font=("Arial", 10)
    ).pack(side="left", padx=5)

    search_entry = tk.Entry(search_frame, font=("Arial", 11), width=25)
    search_entry.pack(side="left", padx=5)

    # Table frame
    frame = tk.Frame(win)
    frame.pack(fill="both", expand=True, padx=10, pady=5)

    scrollbar = tk.Scrollbar(frame)
    scrollbar.pack(side="right", fill="y")

    table = ttk.Treeview(
        frame,
        yscrollcommand=scrollbar.set,
        columns=(
            "id",
            "full_name",
            "phone",
            "address",
            "occupation",
            "collateral",
            "id_number",
            "guarantor_name",
            "guarantor_phone",
            "date_registered",
            "total_loans"
            ),
        show="headings"
    )

    table.heading("id", text="ID")
    table.heading("full_name", text="Full Name")
    table.heading("phone", text="Phone")
    table.heading("address", text="Address")
    table.heading("occupation", text="Occupation")
    table.heading("collateral", text="Collateral")
    table.heading("id_number", text="ID Number")
    table.heading("guarantor_name", text="Guarantor name")
    table.heading("guarantor_phone", text="Guarantor phone")
    table.heading("date_registered", text="Date Registered")
    table.heading("total_loans", text="Total Loans")

    table.column("id", width=40)
    table.column("full_name", width=150)
    table.column("phone", width=100)
    table.column("address", width=100)
    table.column("occupation",width=100)
    table.column("collateral",width=100)
    table.column("id_number", width=100)
    table.column("guarantor_name",width=150)
    table.column("guarantor_phone",width=100)
    table.column("date_registered", width=100)
    table.column("total_loans", width=80)

    table.pack(fill="both", expand=True)
    scrollbar.config(command=table.yview)

    # Search and Reset buttons
    btn_frame = tk.Frame(win, bg="navy")
    btn_frame.pack(pady=5)

    tk.Button(
        search_frame,
        text="SEARCH",
        font=("Arial", 10, "bold"),
        bg="orange",
        fg="white",
        width=10,
        command=lambda: search(search_entry, table)
    ).pack(side="left", padx=5)

    tk.Button(
        btn_frame,
        text="Show All Borrowers",
        font=("Arial", 10),
        bg="green",
        fg="white",
        width=18,
        command=lambda: load_all_borrowers(table)
    ).pack(side="left", padx=10)

    tk.Button(
        btn_frame,
        text="Edit Borrower",
        font=("Arial", 10, "bold"),
        bg="orange",
        fg="white",
        width=15,
        command=lambda: edit_selected(table, win)
    ).pack(side="left", padx=10)
    
    tk.Button(
        btn_frame,
        text="Delete Borrower",
        font=("Arial", 10, "bold"),
        bg="red",
        fg="white",
        width=15,
        command=lambda: delete_selected(table,win)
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

    # Load all borrowers when screen opens
    load_all_borrowers(table)

    win.mainloop()
if __name__ =="__main__":
    open_search_borrower_window()    