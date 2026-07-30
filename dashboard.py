import tkinter as tk
from apply_loan import open_apply_loan_window
from register_borrower import open_register_borrower_window
from record_repayment import open_record_repayment_window
from view_reports import open_view_reports_window
from manage_users import open_manage_users_window
from search_borrower import open_search_borrower_window
from change_password import open_change_password_window
from about import open_about_window
from borrower_statement import open_borrower_statement_window

def open_dashboard(username):
    
    dash = tk.Tk()
    dash.title("BIM Global - Dashboard")
    dash.geometry("700x580")
    dash.configure(bg="navy")
    
    # Welcome message a top 
    tk.Label(
        dash,
        text=f"Welcome,{username}!",
        font=("Arial", 25, "bold"),
        bg="navy",
        fg="white").pack(pady=15)
    
    tk.Label(
        dash,
        text="BIM Global Loan MAnagement System",
        font=("Arial", 16),
        bg="navy",
        fg="white").pack(pady=10)
    
    tk.Label(
        dash,
        text="What would you like to do today?",
        font=("Arial", 10),
        bg="navy",
        fg="lightgray").pack(pady=20)
    
    # button  frame 
    btn_frame = tk.Frame(dash, bg="navy",)
    btn_frame.pack(pady=20)
    
    # register borrower button
    registerBtn = tk.Button(
        btn_frame,
        text="Register Borrower",
        font=("Arial",12,"bold"),
        bg="#635e5e",
        fg="#cccccc",
        width=25,
        height=2,
        relief="raised",
        command=open_register_borrower_window)
    registerBtn.grid(row=0,column=0,padx=10,pady=10)
    
    # Apply for loan button
    tk.Button( 
              btn_frame, 
              text="Apply for Loan",
              font=("Arial", 12,"bold"),
              bg="#635e5e",
              fg="#cccccc",
              width=25,
              height=2,
              relief="raised",
              command=lambda: open_apply_loan_window(parent=dash)
    ).grid(row=1,column=0,padx=10,pady=10)
    
    # record repayment button
    tk.Button(
        btn_frame,
        text="Record Repayment",
        font=("Arial", 12,"bold"),
        bg="#635e5e",
        fg="#cccccc",
        width=25,
        height=2,
        relief="raised",
        command=open_record_repayment_window
    ).grid(row=0,column=1,padx=40,pady=10)
    
# search borrower button 
    tk.Button(
        btn_frame,
        text="Search Borrowers",
        font=("Arial", 12,"bold"),
        bg="#635e5e",
        fg="#cccccc",
        width=25,
        height=2,
        relief="raised",
        command=open_search_borrower_window
    ).grid(row=1,column=1,padx=40,pady=10)
    
    # view report button
    tk.Button(
        btn_frame,
        text="View Reports",
        font=("Arial", 12,"bold"),
        bg="#635e5e",
        fg="#cccccc",
        width=25,
        height=2,
        relief="raised",
        command=open_view_reports_window
    ).grid(row=0,column=2,padx=10,pady=10)
    
# manage users button 
    tk.Button(
        btn_frame,
        text="Manage Users",
        font=("Arial", 12,"bold"),
        bg="#635e5e",
        fg="#cccccc",
        width=25,
        height=2,
        relief="raised",
        command=open_manage_users_window
    ).grid(row=1,column=2,padx=10,pady=10)

    # repayment statement button
    tk.Button(
        btn_frame,
        text="Repayment Statement",
        font=("Arial", 12, "bold"),
        bg="#635e5e",
        fg="#cccccc",
        width=25,
        height=2,
        relief="raised",
        command=lambda: open_borrower_statement_window(dash)
    ).grid(row=2, column=1, padx=10, pady=10)
    
    # Bottom buttons frame
    bottom_frame = tk.Frame(dash, bg="navy")
    bottom_frame.pack(pady=10)

# change password button     
    tk.Button(
        bottom_frame,
        text="Change Password",
        font=("Arial", 10, "bold"),
        bg="green",
        fg="white",
        width=15,
        command=lambda:open_change_password_window(username)
    ).grid(row=0,column=0,sticky="nsew",padx=5,pady=10)
    
# about button    
    tk.Button(
        bottom_frame,
        text="About",
        font=("Arial", 10,"bold"),
        bg="orange",
        fg="white",
        width=12,
        command=open_about_window
    ).grid(row=0,column=1,sticky="nsew",padx=5,pady=10)

# logout button 
    tk.Button(
        bottom_frame,
        text="Logout",
        font=("Arial", 12,"bold"),
        bg="red",
        fg="white",
        width=10,
        command=dash.destroy
    ).grid(row=0,column=3,sticky="nsew",padx=5,pady=10)
    
    dash.mainloop()
# test the dashboard directly
if __name__ == "__main__":
    open_dashboard('Administrator')
    