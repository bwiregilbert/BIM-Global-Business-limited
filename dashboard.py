import tkinter as tk
from tkinter import messagebox
import apply_loan
import register_borrower
import apply_loan
import record_repayment
import view_reports
import manage_users
import search_borrower
import change_password
import about

def open_dashboard(username):
    
    dash = tk.Tk()
    dash.title("BIM Global - Dashboard")
    dash.geometry("600x500")
    dash.configure(bg="navy")
    
    # Welcome message a top 
    tk.Label(dash, text=f"Welcome, {username}!", font=("Arial", 14, "bold"),bg="navy", fg="white").pack(pady=15)
    
    tk.Label(dash, text="BIM Global Loan MAnagement System",font=("Arial", 11), bg="navy", fg="white").pack()
    
    tk.Label(dash, text="What would you like to do today?", font=("Arial", 10), bg="navy", fg="lightgray").pack(pady=10)
    
    # button  frame 
    btn_frame = tk.Frame(dash, bg="navy",)
    btn_frame.pack(pady=20)
    
    # register borrower button
    tk.Button(btn_frame, text="Register Borrower", font=("Arial",12), bg="orange",fg="white",width=25,height=2,command=register_borrower.open_register_borrower).pack(pady=8)
    
    # Apply for loan button
    tk.Button( btn_frame, text="Apply for Loan", font=("Arial", 12),bg="green",fg="white",width=25,height=2,command=apply_loan.open_apply_loan
    ).pack(pady=8)
    
    # record repayment button
    tk.Button(
        btn_frame,
        text="Record Repayment",
        font=("Arial", 12),
        bg="purple",
        fg="white",
        width=25,
        height=2,
        command=record_repayment.open_record_repayment
    ).pack(pady=8)
    
# search borrower button 
    tk.Button(
        btn_frame,
        text="Search Borrowers",
        font=("Arial", 12),
        bg="teal",
        fg="white",
        width=25,
        height=2,
        command=search_borrower.open_search_borrower
    ).pack(pady=8)
    # view report button
    tk.Button(
        btn_frame,
        text="View Reports",
        font=("Arial", 12),
        bg="brown",
        fg="white",
        width=25,
        height=2,
        command=view_reports.open_view_reports
    ).pack(pady=8)
    
# manage users button 
    tk.Button(
        btn_frame,
        text="Manage Users",
        font=("Arial", 12),
        bg="darkblue",
        fg="white",
        width=25,
        height=2,
        command=manage_users.open_manage_users
    ).pack(pady=8)
    
    # Bottom buttons frame
    bottom_frame = tk.Frame(dash, bg="navy")
    bottom_frame.pack(pady=10)

# change password button     
    tk.Button(
        bottom_frame,
        text="Change Password",
        font=("Arial", 10, "bold"),
        bg="gray",
        fg="white",
        width=15,
        command=lambda: change_password.open_change_password(username)
    ).pack(side="left", padx=10)
    
# about button    
    tk.Button(
        bottom_frame,
        text="About",
        font=("Arial", 10),
        bg="darkblue",
        fg="white",
        width=10,
        command=about.open_about
    ).pack(side="left", padx=10)

# logout button 
    tk.Button(
        bottom_frame,
        text="Logout",
        font=("Arial", 10),
        bg="red",
        fg="white",
        width=10,
        command=dash.destroy
    ).pack(side="left", padx=10)
    
    dash.mainloop()
    
# test the dashboard directly
if __name__ == "__main__":
    open_dashboard('Administrator')
    
    