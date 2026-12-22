import mysql.connector
from mysql.connector import Error

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="abdul12345", 
        database="bank"
    )

def register_user(cursor, conn):
    print("\n--- User Registration ---")
    username = input("Enter new username: ").strip()
    password = input("Enter new password: ").strip()
    confirm_password = input("Confirm password: ").strip()

    if password != confirm_password:
        print("Error: Passwords do not match. Registration failed.")
        return False

    try:
        cursor.execute("INSERT INTO users (username, password) VALUES (%s, %s)", (username, password))
        conn.commit()
        print("Registration successful! Redirecting to login...")
        return True
    except mysql.connector.IntegrityError:
        print("Error: Username already exists.")
        return False
    except Error as e:
        conn.rollback()
        print(f"Database error: {e}")
        return False

# --- Banking Menu Functions ---
def create_account(cursor, conn, username):
    print("\n--- 1. Create Account ---")
    holder_name = input("Enter Account Holder Name: ").strip()
    pin = input("Set a 4-digit PIN: ").strip()
    try:
        initial_deposit = float(input("Enter initial deposit amount: "))
        if initial_deposit < 0:
            print("Initial deposit cannot be negative.")
            return

        query = "INSERT INTO accounts (username, holder_name, pin, balance) VALUES (%s, %s, %s, %s)"
        cursor.execute(query, (username, holder_name, pin, initial_deposit))
        conn.commit()
        print(f"Account created successfully! Your Account Number is: {cursor.lastrowid}")
    except ValueError:
        print("Invalid amount entered.")
    except Error as e:
        conn.rollback()
        print(f"Failed to create account: {e}")

def display_account_details(cursor, username):
    print("\n--- 2. Display Account Details ---")
    acc_no = input("Enter Account Number: ").strip()
    pin = input("Enter PIN: ").strip()

    query = "SELECT acc_no, holder_name, balance FROM accounts WHERE acc_no = %s AND username = %s AND pin = %s"
    cursor.execute(query, (acc_no, username, pin))
    account = cursor.fetchone()

    if account:
        print(f"\nAccount Number : {account[0]}")
        print(f"Holder Name    : {account[1]}")
        print(f"Balance        : {account[2]:.2f}")
    else:
        print("Invalid Account Number or PIN.")

def delete_account(cursor, conn, username):
    print("\n--- 3. Delete Account ---")
    acc_no = input("Enter Account Number to delete: ").strip()
    pin = input("Enter PIN: ").strip()

    try:
        query = "DELETE FROM accounts WHERE acc_no = %s AND username = %s AND pin = %s"
        cursor.execute(query, (acc_no, username, pin))
        conn.commit()
        if cursor.rowcount > 0:
            print("Account deleted successfully.")
        else:
            print("Account not found or incorrect PIN.")
    except Error as e:
        conn.rollback()
        print(f"Error deleting account: {e}")

def update_pin(cursor, conn, username):
    print("\n--- 4. Update PIN ---")
    acc_no = input("Enter Account Number: ").strip()
    old_pin = input("Enter Current PIN: ").strip()
    new_pin = input("Enter New PIN: ").strip()

    try:
        query = "UPDATE accounts SET pin = %s WHERE acc_no = %s AND username = %s AND pin = %s"
        cursor.execute(query, (new_pin, acc_no, username, old_pin))
        conn.commit()
        if cursor.rowcount > 0:
            print("PIN updated successfully.")
        else:
            print("Invalid Account Number or Current PIN.")
    except Error as e:
        conn.rollback()
        print(f"Error updating PIN: {e}")

def deposit(cursor, conn, username):
    print("\n--- 5. Deposit ---")
    acc_no = input("Enter Account Number: ").strip()
    try:
        amount = float(input("Enter amount to deposit: "))
        if amount <= 0:
            print("Deposit amount must be greater than zero.")
            return

        query = "UPDATE accounts SET balance = balance + %s WHERE acc_no = %s AND username = %s"
        cursor.execute(query, (amount, acc_no, username))
        conn.commit()
        if cursor.rowcount > 0:
            print(f"Successfully deposited {amount:.2f}.")
        else:
            print("Account not found under your profile.")
    except ValueError:
        print("Invalid amount entered.")
    except Error as e:
        conn.rollback()
        print(f"Deposit failed: {e}")

def withdraw(cursor, conn, username):
    print("\n--- 6. Withdraw ---")
    acc_no = input("Enter Account Number: ").strip()
    pin = input("Enter PIN: ").strip()
    try:
        amount = float(input("Enter amount to withdraw: "))
        if amount <= 0:
            print("Withdrawal amount must be greater than zero.")
            return

        cursor.execute("SELECT balance FROM accounts WHERE acc_no = %s AND username = %s AND pin = %s", (acc_no, username, pin))
        result = cursor.fetchone()

        if not result:
            print("Invalid Account Number or PIN.")
        elif result[0] < amount:
            print("Insufficient balance.")
        else:
            cursor.execute("UPDATE accounts SET balance = balance - %s WHERE acc_no = %s", (amount, acc_no))
            conn.commit()
            print(f"Successfully withdrew {amount:.2f}.")
    except ValueError:
        print("Invalid amount entered.")
    except Error as e:
        conn.rollback()
        print(f"Withdrawal failed: {e}")

def transfer(cursor, conn, username):
    print("\n--- 7. Transfer ---")
    sender_acc = input("Enter Your Account Number: ").strip()
    pin = input("Enter Your PIN: ").strip()
    receiver_acc = input("Enter Receiver's Account Number: ").strip()

    try:
        amount = float(input("Enter amount to transfer: "))
        if amount <= 0:
            print("Transfer amount must be greater than zero.")
            return

        # Verify sender
        cursor.execute("SELECT balance FROM accounts WHERE acc_no = %s AND username = %s AND pin = %s", (sender_acc, username, pin))
        sender = cursor.fetchone()
        if not sender:
            print("Invalid sender account or PIN.")
            return
        if sender[0] < amount:
            print("Insufficient balance for transfer.")
            return

        # Verify receiver
        cursor.execute("SELECT acc_no FROM accounts WHERE acc_no = %s", (receiver_acc,))
        if not cursor.fetchone():
            print("Receiver account does not exist.")
            return

        # Execute atomic transfer
        cursor.execute("UPDATE accounts SET balance = balance - %s WHERE acc_no = %s", (amount, sender_acc))
        cursor.execute("UPDATE accounts SET balance = balance + %s WHERE acc_no = %s", (amount, receiver_acc))
        conn.commit()
        print(f"Successfully transferred {amount:.2f} to Account {receiver_acc}.")
    except ValueError:
        print("Invalid amount entered.")
    except Error as e:
        conn.rollback()
        print(f"Transfer failed and rolled back: {e}")

# --- Banking Dashboard ---
def banking_menu(cursor, conn, username):
    while True:
        print("\n===============================")
        print(f"   BANKING MENU ({username})")
        print("===============================")
        print("1. Create Account")
        print("2. Display Account details")
        print("3. Delete Account")
        print("4. Update PIN")
        print("5. Deposit")
        print("6. Withdraw")
        print("7. Transfer")
        print("8. Logout / Exit")
        
        choice = input("Select an option (1-8): ").strip()

        if choice == '1':
            create_account(cursor, conn, username)
        elif choice == '2':
            display_account_details(cursor, username)
        elif choice == '3':
            delete_account(cursor, conn, username)
        elif choice == '4':
            update_pin(cursor, conn, username)
        elif choice == '5':
            deposit(cursor, conn, username)
        elif choice == '6':
            withdraw(cursor, conn, username)
        elif choice == '7':
            transfer(cursor, conn, username)
        elif choice == '8':
            print("Logging out...")
            break
        else:
            print("Invalid choice. Please try again.")

# --- Main Application Entry Point ---
def main():
    try:
        conn = get_connection()
        cursor = conn.cursor()
    except Error as e:
        print(f"Could not connect to MySQL database: {e}")
        return

    try:
        while True:
            print("\n=== Enter into Application (Banking) ===")
            username = input("Enter Username: ").strip()
            password = input("Enter Password: ").strip()

            cursor.execute("SELECT * FROM users WHERE username = %s AND password = %s", (username, password))
            user = cursor.fetchone()

            if user:
                print("\nLogin success!")
                banking_menu(cursor, conn, username)
                break  # Exits application after logging out of the menu
            else:
                choice = input("\nLogin failed, want to register (yes / no): ").strip().lower()
                if choice == 'yes':
                    register_user(cursor, conn)
                    # Loop naturally restarts at "Enter into Application" once registration completes
                else:
                    print("Exiting application. Goodbye!")
                    break
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    main()
