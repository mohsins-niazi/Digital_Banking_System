# transaction.py
# Defines the Transaction class and a custom linked list for transaction history.
# Every financial event is recorded as a Transaction node.

class Transaction:
    """
    Represents a single financial transaction.
    Types: Deposit, Withdrawal, Transfer, Reversal
    Statuses: Successful, Reversed, Failed
    """

    def __init__(self, transaction_id, source_account, dest_account,
                 trans_type, amount, sequence_number, status="Successful"):
        self.transaction_id    = transaction_id      # e.g. TXN0001
        self.source_account    = source_account      # account number that initiated
        self.dest_account      = dest_account        # receiving account (or None)
        self.trans_type        = trans_type          # Deposit / Withdrawal / Transfer / Reversal
        self.amount            = amount              # positive float
        self.sequence_number   = sequence_number     # chronological order counter
        self.status            = status              # Successful / Reversed / Failed
        self.reversed          = False               # True once an undo has been applied

    def to_dict(self):
        return {
            "transaction_id":  self.transaction_id,
            "source_account":  self.source_account,
            "dest_account":    self.dest_account,
            "trans_type":      self.trans_type,
            "amount":          self.amount,
            "sequence_number": self.sequence_number,
            "status":          self.status,
            "reversed":        self.reversed
        }

    def from_dict(data):
        """Create a Transaction from a saved dictionary."""
        t = Transaction(
            transaction_id  = data["transaction_id"],
            source_account  = data["source_account"],
            dest_account    = data["dest_account"],
            trans_type      = data["trans_type"],
            amount          = data["amount"],
            sequence_number = data["sequence_number"],
            status          = data.get("status", "Successful")
        )
        t.reversed = data.get("reversed", False)
        return t

    def __str__(self):
        dest = self.dest_account if self.dest_account else "—"
        rev  = " [REVERSED]" if self.reversed else ""
        return (
            f"{self.transaction_id} | {self.trans_type} | "
            f"From: {self.source_account} To: {dest} | "
            f"Amount: {self.amount:.2f} | {self.status}{rev}"
        )


# ──────────────────────────────────────────────
# Custom linked list for transaction history
# ──────────────────────────────────────────────

class TransactionNode:
    """A single node in the transaction linked list."""

    def __init__(self, transaction):
        self.transaction = transaction   # Transaction object
        self.next        = None          # Pointer to the next node


class TransactionLinkedList:
    """
    Custom singly-linked list that stores Transaction objects in
    chronological order (newest appended to the tail).
    """

    def __init__(self):
        self.head  = None   # First node
        self.tail  = None   # Last node  (kept for O(1) append)
        self.count = 0      # Total number of records

    def append(self, transaction):
        """Add a transaction to the end of the list. O(1) with tail pointer."""
        new_node = TransactionNode(transaction)
        if self.head is None:
            self.head = new_node
            self.tail = new_node
        else:
            self.tail.next = new_node
            self.tail = new_node
        self.count += 1

    def find_by_id(self, transaction_id):
        """
        Search for a transaction by its ID.
        Traverses from head to tail — O(n).
        Returns the Transaction object or None.
        """
        current = self.head
        while current is not None:
            if current.transaction.transaction_id == transaction_id:
                return current.transaction
            current = current.next
        return None

    def get_by_account(self, account_number):
        """
        Return a plain list of all transactions that involve a given account.
        Checks both source and destination. O(n).
        """
        results = []
        current = self.head
        while current is not None:
            t = current.transaction
            if t.source_account == account_number or t.dest_account == account_number:
                results.append(t)
            current = current.next
        return results

    def get_all(self):
        """Return every transaction as a plain list (for display). O(n)."""
        results = []
        current = self.head
        while current is not None:
            results.append(current.transaction)
            current = current.next
        return results

    def is_empty(self):
        return self.head is None
