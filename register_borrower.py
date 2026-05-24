import tkinter as tk
from tkinter import messagebox
import mysql.connector
from datetime import date

def get_connection():
    return mysql.connector.connect(host="localhost", user="root",password="bwire",database="bim_loan_system")


def save_brrower(full_name,phone,address,id_number,window):
    if full_name == "" or phone == "" or id_number == "" or address == "":
        messagebox.showwarning("Warning", "Please fill in all the required fields.")
        return
    try:
        connection = get_connection()
        cursor = connection.cursor()
        
        today = date.today()
        today_str = today.strftime("%Y-%m-%d")
        cursor.execute("INSERT INTO borrowers (full_name, phone, address, id_number, date_registered) VALUES(%s,%s,%s,%s,%s)", (full_name,phone,address,id_number, today_str))
        
        connection.commit()
        cursor.close()
        connection.close()
        messagebox.showinfo("Success", f"{full_name} registered successfully.")
        window.destroy()
        
    except Exception as e:
        messagebox.showerror("Error", f"Full error:{str(e)}")
        print("ERROR:", e)
            
        
def open_register_borrower():
    win = tk.Tk()
    win.title("Register Borrower")
    win.geometry("450x400")
    win.configure(bg="navy")
    
    tk.Label(win, text="Register New Borrower", font=("Arial", 14,"bold"),bg="navy",fg="white").pack(pady=15)
    
    # full name
    tk.Label(win, text="Full Name *", bg="navy", fg="white", font=("Arial",10,)).pack()
    name_entry = tk.Entry(win,font=("Arail", 11), width=30)
    name_entry.pack(pady=5)
    
    # phone
    tk.Label(win,text="Phone Number *",bg="navy",fg="white",font=("Arial", 10)).pack()
    phone_entry = tk.Entry(win,font=("Arial", 11),width=30)
    phone_entry.pack(pady=5)
    
    # address
    tk.Label(win, text="Address",bg="navy", fg="white",font=("Arial",10)).pack()
    address_entry = tk.Entry(win, font=("Arial",11), width=30)
    address_entry.pack(pady=5)
    
    # id number
    tk.Label(win,text="Nation ID Number *", bg="navy", fg='White', font=("Arial", 10)).pack()
    id_entry = tk.Entry(win,font=("Arial",11), width=30)
    id_entry.pack(pady=5)
    
    # save button
    tk.Button(win,text="SAVE BORROWER", font=("Arial",11,"bold"), bg="orange",fg="white",width=20,height=2,command=lambda:save_brrower(name_entry.get(),phone_entry.get(),address_entry.get(),id_entry.get(),win)).pack(pady=20)
    
    # cancel button
    tk.Button(win,text="Cancel",font=("Arial", 10),bg="red",fg="white",width=10,command=win.destroy).pack()
    
    win.mainloop()   
    
