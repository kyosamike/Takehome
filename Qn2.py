import tkinter as tk
from tkinter import ttk, messagebox
import sys


# =====================================================================
# 1. CORE BUSINESS LOGIC LAYER (OOP & Encapsulation)
# =====================================================================

class BankAccount:
    """
    Represents an isolated user bank account.
    Demonstrates Encapsulation by keeping the balance private (__balance).
    """

    def __init__(self, account_number, account_holder, initial_balance=0.0):
        self.account_number = account_number
        self.account_holder = account_holder
        # Private attribute - cannot be accessed or changed directly outside this class
        self.__balance = float(initial_balance)

    def deposit(self, amount):
        """Validates input and safely adds money to the private balance."""
        if amount <= 0:
            raise ValueError("Deposit amount must be greater than $0.00.")
        self.__balance += amount
        return f"Successfully deposited ${amount:,.2f}"

    def withdraw(self, amount):
        """Validates input and subtracts money, strictly preventing overdrawing."""
        if amount <= 0:
            raise ValueError("Withdrawal amount must be greater than $0.00.")
        if amount > self.__balance:
            raise PermissionError(f"Insufficient funds!\nAvailable: ${self.__balance:,.2f}")
        self.__balance -= amount
        return f"Successfully withdrew ${amount:,.2f}"

    def get_balance(self):
        """Getter method to safely expose the private balance value."""
        return self.__balance


# =====================================================================
# 2. PRESENTATION LAYER (Tkinter Desktop Interface)
# =====================================================================

class BankApp(tk.Tk):
    def __init__(self):
        super().__init__()

        # System Storage
        self.accounts = {}
        self.next_account_number = 1001
        self.active_account = None

        # Main Window Configuration
        self.title("Apex Digital Bank Management System")
        self.geometry("600x500")
        self.resizable(False, False)

        # Applying a modern clean layout theme
        self.style = ttk.Style(self)
        self.style.theme_use("clam")
        self.style.configure("TLabel", font=("Helvetica", 11))
        self.style.configure("Header.TLabel", font=("Helvetica", 16, "bold"), foreground="#1e3d60")
        self.style.configure("Balance.TLabel", font=("Helvetica", 20, "bold"), foreground="#2e7d32")
        self.style.configure("TButton", font=("Helvetica", 10, "bold"), background="#1e3d60", foreground="white")
        self.style.map("TButton", background=[("active", "#152c46")])

        # Master Container Frame
        self.container = ttk.Frame(self)
        self.container.pack(fill="both", expand=True, padx=25, pady=25)

        # Start by showing the main hub dashboard
        self.show_main_hub()

    def clear_screen(self):
        """Clears all existing layout elements to let us redraw a new view."""
        for widget in self.container.winfo_children():
            widget.destroy()

    def show_main_hub(self):
        """The landing screen where you can choose to create or access an account."""
        self.clear_screen()
        self.active_account = None

        ttk.Label(self.container, text="🏦 APEX DIGITAL BANK", style="Header.TLabel").pack(pady=20)

        # Account Creation Frame Box
        create_frame = ttk.LabelFrame(self.container, text=" New Customers ", padding=15)
        create_frame.pack(fill="x", pady=10)

        ttk.Label(create_frame, text="Full Name:").pack(side="left", padx=5)
        name_entry = ttk.Entry(create_frame, width=25)
        name_entry.pack(side="left", padx=5)

        def handle_creation():
            name = name_entry.get().strip()
            if not name:
                messagebox.showerror("Input Error", "Account holder name field cannot be empty.")
                return

            acct_num = str(self.next_account_number)
            self.accounts[acct_num] = BankAccount(acct_num, name, 0.0)
            self.next_account_number += 1

            messagebox.showinfo("Success", f"Account created for {name}!\nYour Account Number is: {acct_num}")
            name_entry.delete(0, tk.END)

        ttk.Button(create_frame, text="Create Account", command=handle_creation).pack(side="right", padx=5)

        # Login Frame Box
        login_frame = ttk.LabelFrame(self.container, text=" Existing Customers ", padding=15)
        login_frame.pack(fill="x", pady=20)

        ttk.Label(login_frame, text="Account Number:").pack(side="left", padx=5)
        acct_entry = ttk.Entry(login_frame, width=15)
        acct_entry.pack(side="left", padx=5)

        def handle_login():
            acct_num = acct_entry.get().strip()
            if acct_num in self.accounts:
                self.active_account = self.accounts[acct_num]
                self.show_account_dashboard()
            else:
                messagebox.showerror("Not Found", f"Account number '{acct_num}' does not exist.")

        ttk.Button(login_frame, text="Access Dashboard", command=handle_login).pack(side="right", padx=5)

        # System Exit Button
        ttk.Button(self.container, text="Exit Application", command=self.destroy).pack(side="bottom", pady=10)

    def show_account_dashboard(self):
        """The transaction room opened after a user logs in successfully."""
        self.clear_screen()
        account = self.active_account

        # Top Greeting Header
        header_frame = ttk.Frame(self.container)
        header_frame.pack(fill="x", pady=10)
        ttk.Label(header_frame, text=f"Welcome, {account.account_holder}", style="Header.TLabel").pack(side="left")
        ttk.Button(header_frame, text="Logout/Exit", command=self.show_main_hub).pack(side="right")

        ttk.Label(self.container, text=f"Account Reference No: {account.account_number}", foreground="gray").pack(
            anchor="w")

        # Balance Frame Box Display
        bal_frame = ttk.Frame(self.container, relief="solid", borderwidth=1, padding=15)
        bal_frame.pack(fill="x", pady=15)
        ttk.Label(bal_frame, text="Current Available Balance:").pack()

        # StringVar automatically links our backend updates to the GUI widget text label smoothly
        self.balance_var = tk.StringVar()
        self.update_balance_display()
        ttk.Label(bal_frame, textvariable=self.balance_var, style="Balance.TLabel").pack(pady=5)

        # Transaction Operations Area Frame
        action_frame = ttk.LabelFrame(self.container, text=" Process Transaction ", padding=15)
        action_frame.pack(fill="both", expand=True, pady=10)

        ttk.Label(action_frame, text="Enter Amount ($):").grid(row=0, column=0, sticky="w", pady=10, padx=5)
        amount_entry = ttk.Entry(action_frame, width=20, font=("Helvetica", 12))
        amount_entry.grid(row=0, column=1, pady=10, padx=5)

        def validate_and_parse():
            """Validates if input is a real float value before passing it up."""
            try:
                val = float(amount_entry.get().strip())
                if val <= 0:
                    raise ValueError
                return val
            except ValueError:
                messagebox.showerror("Invalid Input", "Please enter a valid positive numerical amount (e.g., 250.50).")
                return None

        def execute_deposit():
            amt = validate_and_parse()
            if amt is not None:
                msg = account.deposit(amt)
                messagebox.showinfo("Transaction Approved", msg)
                self.update_balance_display()
                amount_entry.delete(0, tk.END)

        def execute_withdrawal():
            amt = validate_and_parse()
            if amt is not None:
                try:
                    msg = account.withdraw(amt)
                    messagebox.showinfo("Transaction Approved", msg)
                    self.update_balance_display()
                    amount_entry.delete(0, tk.END)
                except PermissionError as err:
                    messagebox.showerror("Transaction Rejected", str(err))

        # Buttons grid inside our layout panel
        ttk.Button(action_frame, text="Deposit Funds", command=execute_deposit).grid(row=1, column=0, padx=10, pady=15,
                                                                                     sticky="nsew")
        ttk.Button(action_frame, text="Withdraw Funds", command=execute_withdrawal).grid(row=1, column=1, padx=10,
                                                                                         pady=15, sticky="nsew")

        action_frame.columnconfigure(0, weight=1)
        action_frame.columnconfigure(1, weight=1)

    def update_balance_display(self):
        """Updates the tracking string dynamically using formatting style rules."""
        current_bal = self.active_account.get_balance()
        self.balance_var.set(f"${current_bal:,.2f}")


# =====================================================================
# 3. INITIALIZATION
# =====================================================================
if __name__ == "__main__":
    app = BankApp()
    app.mainloop()