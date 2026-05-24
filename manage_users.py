import tkinter as tk
from tkinter import messagebox, ttk
import mysql.connector

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="bwire",
        database="bim_loan_system"
    )

def save_user(full_name, username, password, role, window):
    if full_name == "" or username == "" or password == "" or role == "":
        messagebox.showwarning("Warning", "Please fill in all fields!")
        return

    try:
        connection = get_connection()
        cursor = connection.cursor()
        sql = "INSERT INTO users (full_name, username, password, role) VALUES (%s, %s, %s, %s)"
        values = (full_name, username, password, role)
        cursor.execute(sql, values)
        connection.commit()
        cursor.close()
        connection.close()
        messagebox.showinfo("Success", f"User {full_name} added successfully!")
        window.destroy()

    except Exception as e:
        if "Duplicate entry" in str(e):
            messagebox.showerror("Error", "Username already exists! Choose a different one.")
        else:
            messagebox.showerror("Error", f"Full error: {str(e)}")

def delete_user(table, window):
    selected = table.selection()
    if not selected:
        messagebox.showwarning("Warning", "Please select a user to delete!")
        return

    user_id = table.item(selected[0])["values"][0]
    username = table.item(selected[0])["values"][2]

    if username == "admin":
        messagebox.showerror("Error", "Cannot delete the admin account!")
        return

    confirm = messagebox.askyesno("Confirm", f"Are you sure you want to delete this user?")
    if confirm:
        try:
            connection = get_connection()
            cursor = connection.cursor()
            cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
            connection.commit()
            cursor.close()
            connection.close()
            messagebox.showinfo("Success", "User deleted successfully!")
            # Refresh the table
            window.destroy()
            open_manage_users()

        except Exception as e:
            messagebox.showerror("Error", f"Full error: {str(e)}")

def open_add_user():
    win = tk.Tk()
    win.title("Add New User")
    win.geometry("400x380")
    win.configure(bg="navy")

    tk.Label(
        win,
        text="Add New Staff Account",
        font=("Arial", 14, "bold"),
        bg="navy",
        fg="white"
    ).pack(pady=15)

    # Full Name
    tk.Label(win, text="Full Name *", bg="navy", fg="white", font=("Arial", 10)).pack()
    name_entry = tk.Entry(win, font=("Arial", 11), width=30)
    name_entry.pack(pady=5)

    # Username
    tk.Label(win, text="Username *", bg="navy", fg="white", font=("Arial", 10)).pack()
    username_entry = tk.Entry(win, font=("Arial", 11), width=30)
    username_entry.pack(pady=5)

    # Password
    tk.Label(win, text="Password *", bg="navy", fg="white", font=("Arial", 10)).pack()
    password_entry = tk.Entry(win, font=("Arial", 11), width=30, show="*")
    password_entry.pack(pady=5)

    # Role
    tk.Label(win, text="Role *", bg="navy", fg="white", font=("Arial", 10)).pack()
    role_var = tk.StringVar()
    role_var.set("loan_officer")
    role_menu = tk.OptionMenu(win, role_var, "admin", "loan_officer", "cashier", "manager")
    role_menu.config(font=("Arial", 10), width=20)
    role_menu.pack(pady=5)

    # Save Button
    tk.Button(
        win,
        text="SAVE USER",
        font=("Arial", 11, "bold"),
        bg="orange",
        fg="white",
        width=20,
        height=2,
        command=lambda: save_user(
            name_entry.get(),
            username_entry.get(),
            password_entry.get(),
            role_var.get(),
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

def open_manage_users():
    win = tk.Tk()
    win.title("Manage Users")
    win.geometry("700x450")
    win.configure(bg="navy")

    tk.Label(
        win,
        text="Staff Accounts",
        font=("Arial", 14, "bold"),
        bg="navy",
        fg="white"
    ).pack(pady=10)

    # Table frame
    frame = tk.Frame(win)
    frame.pack(fill="both", expand=True, padx=10, pady=5)

    scrollbar = tk.Scrollbar(frame)
    scrollbar.pack(side="right", fill="y")

    table = ttk.Treeview(
        frame,
        yscrollcommand=scrollbar.set,
        columns=("id", "full_name", "username", "role"),
        show="headings"
    )

    table.heading("id", text="ID")
    table.heading("full_name", text="Full Name")
    table.heading("username", text="Username")
    table.heading("role", text="Role")

    table.column("id", width=50)
    table.column("full_name", width=200)
    table.column("username", width=150)
    table.column("role", width=120)

    table.pack(fill="both", expand=True)
    scrollbar.config(command=table.yview)

    # Load users
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute("SELECT id, full_name, username, role FROM users")
        rows = cursor.fetchall()
        cursor.close()
        connection.close()

        for row in rows:
            table.insert("", "end", values=row)

    except Exception as e:
        messagebox.showerror("Error", str(e))

    # Buttons
    btn_frame = tk.Frame(win, bg="navy")
    btn_frame.pack(pady=10)

    tk.Button(
        btn_frame,
        text="Add New User",
        font=("Arial", 10, "bold"),
        bg="orange",
        fg="white",
        width=15,
        command=open_add_user
    ).pack(side="left", padx=10)

    tk.Button(
        btn_frame,
        text="Delete User",
        font=("Arial", 10, "bold"),
        bg="red",
        fg="white",
        width=15,
        command=lambda: delete_user(table, win)
    ).pack(side="left", padx=10)

    tk.Button(
        btn_frame,
        text="Close",
        font=("Arial", 10),
        bg="gray",
        fg="white",
        width=10,
        command=win.destroy
    ).pack(side="left", padx=10)

    win.mainloop()