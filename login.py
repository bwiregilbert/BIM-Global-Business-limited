import tkinter as tk
from tkinter import messagebox
import mysql.connector

# ----Connect to database----
def get_connection():
    return mysql.connector.connect(host="localhost",user="root",password="bwire",database="bim_loan_system")

# ----Login function----
def login():
    username = username_entry.get()
    password = password_entry.get()
    
    if username == "" or password == "":
        messagebox.showwarning("Warning", "Please enter username and password.")
        return
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s", (username, password))
        
        user = cursor.fetchone()
        cursor.fetchall()
        cursor.close()
        connection.close()
        
        if user:
            window.destroy()
            import dashboard
            dashboard.open_dashboard(user[1])
        else:
            messagebox.showerror("Error", "Wrong username or password.")
                
    except Exception as e:
        messagebox.showerror("Error", str(e))
    
#----Build the window----
window = tk.Tk()
window.title("BIM Global Loan Management System")
window.geometry("400x300")
window.configure(bg="#1a3c5e")   

# Title
tk.Label(window, text="BIM Global Business Ltd",
font=("Arial",16, "bold"), bg="navy", fg="white").pack(pady=20)

# subtitle
tk.Label(window,text="Loan Management System", font=("Arial", 11), bg="navy", fg="white").pack()

# username
tk.Label(window, text="Username", bg="navy", fg="white", font=("Arial", 10)).pack(pady=(20,5))

username_entry = tk.Entry(window, font=('Arial',11), width=25)
username_entry.pack()

#password
tk.Label(window, text="Password", bg="navy", fg="white", font=('Arial', 11)).pack(pady=(10, 5))

password_entry = tk.Entry(window, font=('Arial',11), width=25)
password_entry.pack()

# Login button
tk.Button(window, text="LOGIN", font=("Arial", 11, "bold"), bg="orange",fg="white", width=15, command=login).pack(pady=20)

# Start the window 
window.mainloop()
     
        