import mysql.connector

#Connect to MySQL
def get_connection():
    '''Creates connection to the database and returns that connection'''
    return mysql.connector.connect(
        host='localhost',
        user='root',
        password='bwire',database="Bim_Loan_System")
    
if __name__ == "__main__":
    connection = get_connection()
    cursor = connection.cursor()

    #Create a database
    cursor.execute('CREATE DATABASE IF NOT EXISTS Bim_Loan_System')
    print('Databased created!')

    #Tell mysql to use our database
    cursor.execute('USE Bim_Loan_System')

    #Create users table
    cursor.execute('CREATE TABLE IF NOT EXISTS users(id INT AUTO_INCREMENT PRIMARY KEY, full_name VARCHAR(50), username VARCHAR(50) UNIQUE, password VARCHAR(50), role VARCHAR(20))')
    print('Users table created!')

    #Create borrowers table
    cursor.execute('CREATE TABLE IF NOT EXISTS borrowers(id INT AUTO_INCREMENT PRIMARY KEY, full_name VARCHAR(50) NOT NULL, phone VARCHAR(20) NOT NULL,address VARCHAR(50) NOT NULL,occupation VARCHAR(60) NOT NULL,collateral VARCHAR(100) NOT NULL, id_number VARCHAR(50) NOT NULL UNIQUE ,guarantor_name VARCHAR(50) NOT NULL,guarantor_phone VARCHAR(20) NOT NULL, date_registered DATE)')
    print('Borrowers table created!')

    #Create loans table
    cursor.execute('CREATE TABLE IF NOT EXISTS loans (id INT AUTO_INCREMENT PRIMARY KEY, borrower_id INT, amount DECIMAL(10,2) NOT NULL, interest_rate DECIMAL(5,2) NOT NULL, duration_months INT NOT NULL, date_issued DATE, due_date DATE, status VARCHAR(20), FOREIGN KEY (borrower_id) REFERENCES borrowers(id) ) ')
    print('Loans table created!')

    #Create repayments table
    cursor.execute("CREATE TABLE IF NOT EXISTS repayments(id INT AUTO_INCREMENT PRIMARY KEY,loan_id INT, amount_paid DECIMAL(10,2) NOT NULL, date_paid DATE, FOREIGN KEY (loan_id) REFERENCES loans(id))")
    print('Repayments table is created!')

    # Add a default admin user
    cursor.execute('INSERT IGNORE INTO users (full_name, username, password, role) VALUES ("Administrator", "admin", "admin123", "admini")')

    #Save 
    connection.commit()
    print('Default admin user created!')
    print('Database setup is complete.')

    #Close
    cursor.close()
    connection.close()
