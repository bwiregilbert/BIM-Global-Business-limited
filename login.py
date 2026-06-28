import tkinter as tk
from tkinter import messagebox
from database_setup import get_connection
from dashboard import open_dashboard

# ----Login function----
def login(username,password,window):
    
    #check for empty field
    if not username or not password:
        messagebox.showwarning("Warning", "Please enter username and password.")
        return
    
    if len(password) < 8:
        messagebox.showwarning("Warning", "Password must at least must be 8 characters long.")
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
            open_dashboard(user[1])
        else:
            messagebox.showerror("Error", "Wrong username or password.")
                
    except Exception as e:
        messagebox.showerror("Error", str(e))
        
def open_login_window():    
    #----Build the window----
    window = tk.Tk()
    window.title("BIM Global Loan Management System")
    window.geometry("400x300")
    window.configure(bg="#1a3c5e")   

    # Title
    tk.Label(window, text="BIM Global Business Ltd",
    font=("Arial",25, "bold"), bg="#1a3c5e", fg="white").pack(pady=20)

    # subtitle
    tk.Label(window,text="Loan Management System", font=("Arial", 16), bg="#1a3c5e", fg="white").pack(pady=40)
    
    #create frame for username, password label and entry
    main_frame = tk.Frame(window,relief='raised',bg="#1a3c5e")
    main_frame.pack() 
    
    # username
    tk.Label(main_frame, text="Username:", bg="#1a3c5e", fg="white", font=("Arial", 14)).grid(row=0,column=0,pady=10,padx=10)

    username_entry = tk.Entry(main_frame, font=('Arial',11), width=25)
    username_entry.grid(row=0,column=1,pady=(10,5),padx=10)

    #password
    tk.Label(main_frame, text="Password:", bg="#1a3c5e", fg="white", font=('Arial', 14)).grid(row=1,column=0,pady=10,padx=10)

    password_entry = tk.Entry(main_frame, font=('Arial',11), show="*", width=25)
    password_entry.grid(row=1,column=1,pady=(10,5),padx=10)

    # Login button
    tk.Button(main_frame, text="LOGIN", font=("Arial", 11, "bold"), bg="orange",fg="white", width=15, command=lambda:login(username_entry.get().strip(),password_entry.get().strip(),window)).grid(row=2,column=1,columnspan=2,pady=(10,0))

    # Start the window 
    window.mainloop()

if __name__ == "__main__":
    open_login_window()    
     
        