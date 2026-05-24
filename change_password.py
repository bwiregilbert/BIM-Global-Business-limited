import tkinter as tk
from tkinter import messagebox
import mysql.connector

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="bwire",
        database="bim_loan_system"
    )

def open_change_password(username):
    win = tk.Tk()
    win.title("Change Password")
    win.geometry("400x350")
    win.configure(bg="navy")

    tk.Label(
        win,
        text="Change Password",
        font=("Arial", 14, "bold"),
        bg="navy",
        fg="white"
    ).pack(pady=15)

    tk.Label(
        win,
        text=f"Logged in as: {username}",
        font=("Arial", 10),
        bg="navy",
        fg="lightgray"
    ).pack()

    # Current Password
    tk.Label(
        win,
        text="Current Password *",
        bg="navy",
        fg="white",
        font=("Arial", 10)
    ).pack(pady=(15, 3))
    current_entry = tk.Entry(win, font=("Arial", 11), width=30, show="*")
    current_entry.pack()

    # New Password
    tk.Label(
        win,
        text="New Password *",
        bg="navy",
        fg="white",
        font=("Arial", 10)
    ).pack(pady=(10, 3))
    new_entry = tk.Entry(win, font=("Arial", 11), width=30, show="*")
    new_entry.pack()

    # Confirm New Password
    tk.Label(
        win,
        text="Confirm New Password *",
        bg="navy",
        fg="white",
        font=("Arial", 10)
    ).pack(pady=(10, 3))
    confirm_entry = tk.Entry(win, font=("Arial", 11), width=30, show="*")
    confirm_entry.pack()

    def update_password():
        current = current_entry.get()
        new = new_entry.get()
        confirm = confirm_entry.get()

        # Validate fields
        if current == "" or new == "" or confirm == "":
            messagebox.showwarning("Warning", "Please fill in all fields!")
            return

        # Check new passwords match
        if new != confirm:
            messagebox.showerror("Error", "New passwords do not match!")
            return

        # Check minimum length
        if len(new) < 6:
            messagebox.showerror("Error", "New password must be at least 6 characters!")
            return

        try:
            connection = get_connection()
            cursor = connection.cursor()

            # Verify current password
            # Verify current password
            cursor.execute(
                "SELECT * FROM users WHERE username=%s AND password=%s",
                (username, current)
            )
            user = cursor.fetchone()

            if not user:
                messagebox.showerror("Error", "Current password is incorrect!")

            # Update password
            cursor.execute(
                "UPDATE users SET password=%s WHERE username=%s",
                (new, username)
            )
            connection.commit()
            cursor.close()
            connection.close()
            messagebox.showinfo("Success", "Password changed successfully!")
            win.destroy()

        except Exception as e:
            messagebox.showerror("Error", f"Full error: {str(e)}")

    # Update Button
    tk.Button(
        win,
        text="UPDATE PASSWORD",
        font=("Arial", 11, "bold"),
        bg="orange",
        fg="white",
        width=20,
        height=2,
        command=update_password
    ).pack(pady=20)

#cancel button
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