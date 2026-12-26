# account.py
# Defines the Account class used throughout the banking system.
# Each account holds all customer and financial information.

class Account:
    """
    Represents a single bank account.
    Stores the customer's name, CNIC, account type, balance, and status.
    """

    def __init__(self, account_number, customer_name, cnic, account_type, balance):
        # Unique account number, e.g. 100001
        self.account_number = account_number

        # Customer's full name
        self.customer_name = customer_name

        # Simulated national ID number
        self.cnic = cnic

        # Either "Savings" or "Current"
        self.account_type = account_type

        # Current balance (a float)
        self.balance = balance

        # "Active" or "Closed"
        self.status = "Active"

    def to_dict(self):
        """
        Convert account to a plain dictionary so it can be saved to JSON.
        """
        return {
            "account_number": self.account_number,
            "customer_name": self.customer_name,
            "cnic": self.cnic,
            "account_type": self.account_type,
            "balance": self.balance,
            "status": self.status
        }

    def from_dict(data):
        """
        Create an Account object from a dictionary loaded from JSON.
        This is a static-style method (called as Account.from_dict(data)).
        """
        acc = Account(
            account_number=data["account_number"],
            customer_name=data["customer_name"],
            cnic=data["cnic"],
            account_type=data["account_type"],
            balance=data["balance"]
        )
        acc.status = data.get("status", "Active")
        return acc

    def __str__(self):
        return (
            f"Account #{self.account_number} | {self.customer_name} | "
            f"{self.account_type} | Balance: {self.balance:.2f} | {self.status}"
        )
