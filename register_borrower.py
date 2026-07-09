import tkinter as tk
from tkinter import messagebox
from database_setup import get_connection
from datetime import date

def save_brrower(full_name,phone,address,id_number,job,collateral,guarantor,guarantorphone,window):
    
    #check for empty fields
    if not full_name or not phone or not id_number or not address or not job or not collateral or not guarantor or not guarantorphone:
        messagebox.showwarning("Warning", "Please fill in all the required fields.")
        return
    
    #check for NIN has few characters than required
    if len(id_number) < 14 or len(id_number) > 14:
        messagebox.showwarning("Warning", "Fill in the required number of characters")
        return
    #check for correct length of phone
    if len(phone) < 10 or len(phone) > 10:
        messagebox.showwarning("Warning", "Number should not be less than 10 or more character.")
        return

    #check guarantor phone length
    if len(guarantorphone) < 10 or len(guarantorphone ) > 10:
        messagebox.showwarning("Warning","Number should not be less than 10 or more character.")
        return 
    try:
        connection = get_connection()
        cursor = connection.cursor()
        
        today = date.today()
        today_str = today.strftime("%Y-%m-%d")
        query = "INSERT INTO borrowers (full_name,phone,address,occupation,collateral,id_number,guarantor_name,guarantor_phone,date_registered) VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s)"
        values = (full_name.title(),phone,address.title(),job.title(),collateral.title(),id_number,guarantor.title(),guarantorphone, today_str)
        cursor.execute(query,values)
        
        connection.commit()
        cursor.close()
        connection.close()
        messagebox.showinfo("Success", f"{full_name} registered successfully.")
        window.destroy()
        
    except Exception as e:
        messagebox.showerror("Error", f"Full error:{str(e)}")
        print("ERROR:", e)
            
        
def open_register_borrower_window():
    win = tk.Tk()
    win.title("Register Borrower")
    win.geometry("450x400")
    win.configure(bg="navy")
    
    tk.Label(win,text="Register New Borrower", font=("Arial", 25,"bold"),bg="navy",fg="white").pack(pady=(10,40))
    
    #create frame for label and entries
    frame1 = tk.Frame(win,relief="raised",bg="navy")
    frame1.pack(pady=15)
    
    # full name
    tk.Label(
        frame1,
        text="Full Name *",
        bg="navy",
        fg="white",
        font=("Arial",10,)).grid(row=0,column=0)
    name_entry = tk.Entry(frame1,font=("Arial", 15), width=30)
    name_entry.grid(row=1,column=0,padx=10,pady=10)
    
    # phone
    tk.Label(
        frame1,
        text="Phone Number *",
        bg="navy",
        fg="white",
        font=("Arial", 10)).grid(row=2,column=0)
    phone_entry = tk.Entry(frame1,font=("Arial", 15),width=30)
    phone_entry.grid(row=3,column=0,padx=10)
    
    # address
    tk.Label(
        frame1,
        text="Address *",
        bg="navy",
        fg="white",
        font=("Arial",10)).grid(row=0,column=1)
    address_entry = tk.Entry(frame1, font=("Arial",15), width=30)
    address_entry.grid(row=1,column=1,padx=10,pady=10)

    # occupation 
    tk.Label(
        frame1,
        text="Occupation *",
        bg="navy",
        fg="white",font=("Arial",10)).grid(row=2,column=1)
    occupation_entry = tk.Entry(frame1, font=("Arial",15),width=30)
    occupation_entry.grid(row=3,column=1,padx=10)
    
    # id number
    tk.Label(
        frame1,
        text="Nation ID Number *",
        bg="navy",
        fg='White',
        font=("Arial", 10)).grid(row=4,column=0)
    id_entry = tk.Entry(frame1,font=("Arial",15), width=30)
    id_entry.grid(row=5,column=0,padx=10)

    # collateral
    tk.Label(
        frame1,
        text="Collateral *",
        bg="navy",
        fg="white",
        font=("Arial",10)).grid(row=4,column=1)
    collateral_entry = tk.Entry(frame1,font=("Arial",15),width=30)
    collateral_entry.grid(row=5,column=1)

    #guarantor name label
    tk.Label(
        frame1,
        text="Guarantor name *",
        bg="navy",
        fg="white",font=("Arial",10)).grid(row=6,column=0)
    guarantor_entry = tk.Entry(
        frame1,
        font=("Arial",15),width=30)
    guarantor_entry.grid(row=7,column=0)

    #guarantor phone label
    tk.Label(
        frame1,
        text="Guarantor phone *",
        bg="navy",
        fg="white",font=("Arial",10)).grid(row=6,column=1)
    GPhone_entry = tk.Entry(frame1,font=("Arial",15),width=30)
    GPhone_entry.grid(row=7,column=1)
    
    #save button and cancel button frame
    frame2 = tk.Frame(win,bg="navy",relief="raised")
    frame2.pack() 
    
    # save button
    tk.Button(
        frame2,
        text="SAVE BORROWER",
        font=("Arial",11,"bold"),
        bg="orange",fg="white",
        width=20,height=2,
        command=lambda:save_brrower(
            name_entry.get().strip(),
            phone_entry.get().strip(),
            address_entry.get().strip(),
            id_entry.get().strip(),
            occupation_entry.get().strip(),
            collateral_entry.get().strip(),
            guarantor_entry.get().strip(),
            GPhone_entry.get().strip(),
            win)).grid(row=0,column=0,padx=5,pady=10)
    
    # cancel button
    tk.Button(
        frame2,
        text="Cancel",
        font=("Arial", 11),
        bg="red",fg="white",
        width=20,height=2,relief="raised",
        command=win.destroy).grid(row=0, column=1,padx=5,pady=10)
    
    win.mainloop() 

if __name__ == "__main__":
    open_register_borrower_window()      
    
