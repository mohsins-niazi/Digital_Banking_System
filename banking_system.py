# banking_system.py
# Core banking logic.  All account management and financial operations live here.
# This module is completely independent of the GUI — it can be tested on its own.

import re
import storage

from account     import Account
from transaction import Transaction, TransactionLinkedList
from linked_list import LinkedList
from bst         import BST
from stack_ds    import Stack
from queue_ds    import Queue
from graph_ds    import Graph


class BankingSystem:
    """
    Integrates all data structures and implements every banking operation.

    Data structures used
    --------------------
    accounts_ll         : LinkedList   — primary account storage, O(n) search
    accounts_bst        : BST          — fast O(log n) avg account search
    transaction_history : TransactionLinkedList — ordered history of every txn
    undo_stack          : Stack        — LIFO — top = most recent reversible txn
    service_queue       : Queue        — FIFO — customer service tokens
    graph               : Graph        — undirected transfer relationship graph
    """

    def __init__(self):
        # Custom data structures
        self.accounts_ll         = LinkedList()
        self.accounts_bst        = BST()
        self.transaction_history = TransactionLinkedList()
        self.undo_stack          = Stack()
        self.service_queue       = Queue()
        self.graph               = Graph()

        # Counters (loaded from / saved to JSON)
        self.account_counter     = 100000   # Next account number = counter + 1
        self.transaction_counter = 0        # Increments with every new transaction
        self.token_counter       = 0        # Increments with every new service token

    # ════════════════════════════════════════════════════════════════════════
    # ACCOUNT MANAGEMENT
    # ════════════════════════════════════════════════════════════════════════

    def create_account(self, customer_name, cnic, account_type, initial_deposit):
        """
        Create a new account, insert it into the linked list and BST, save data.

        Returns (True, account_number, message) on success.
        Returns (False, None, error_message) on failure.
        """
        # --- Input validation ---
        name = customer_name.strip()
        if not name:
            return False, None, "Customer name cannot be empty."

        cnic_clean = cnic.strip()
        if not cnic_clean:
            return False, None, "CNIC cannot be empty."
        # Accept formats like 12345-1234567-1 or 13 raw digits
        cnic_pattern = re.compile(r"^\d{5}-\d{7}-\d$|^\d{13}$")
        if not cnic_pattern.match(cnic_clean):
            return False, None, "CNIC format is invalid. Use 12345-1234567-1 or 13 digits."

        if account_type not in ("Savings", "Current"):
            return False, None, "Account type must be 'Savings' or 'Current'."

        try:
            deposit = float(initial_deposit)
        except (ValueError, TypeError):
            return False, None, "Initial deposit must be a valid number."

        if deposit < 0:
            return False, None, "Initial deposit cannot be negative."

        # --- Generate unique account number ---
        self.account_counter += 1
        new_acc_num = self.account_counter

        # --- Create account object ---
        new_account = Account(new_acc_num, name, cnic_clean, account_type, deposit)

        # --- Insert into both structures ---
        self.accounts_ll.insert(new_account)
        self.accounts_bst.insert(new_account)

        # --- Save ---
        storage.save_data(self)

        return True, new_acc_num, f"Account {new_acc_num} created successfully."

    # ── Search ──────────────────────────────────────────────────────────────

    def search_account(self, account_number):
        """
        Search using the BST (O(log n) average).
        Returns the Account object or None.
        """
        try:
            acc_num = int(account_number)
        except (ValueError, TypeError):
            return None
        return self.accounts_bst.search(acc_num)

    # ── Update customer info ─────────────────────────────────────────────────

    def update_account(self, account_number, new_name, new_cnic):
        """
        Update the customer name and/or CNIC for an existing account.
        The same Account object lives in both the linked list and the BST,
        so updating it here updates both structures.
        """
        acc = self.search_account(account_number)
        if acc is None:
            return False, "Account not found."

        name = new_name.strip()
        if not name:
            return False, "Customer name cannot be empty."

        cnic_clean = new_cnic.strip()
        if not cnic_clean:
            return False, "CNIC cannot be empty."

        cnic_pattern = re.compile(r"^\d{5}-\d{7}-\d$|^\d{13}$")
        if not cnic_pattern.match(cnic_clean):
            return False, "CNIC format is invalid."

        acc.customer_name = name
        acc.cnic          = cnic_clean

        storage.save_data(self)
        return True, "Account information updated successfully."

    # ── Close account ────────────────────────────────────────────────────────

    def close_account(self, account_number):
        """
        Mark an account as Closed.
        Balance must be zero.
        Historical records are preserved; account is kept in structures
        but transactions will be blocked.
        """
        acc = self.search_account(account_number)
        if acc is None:
            return False, "Account not found."

        if acc.status == "Closed":
            return False, "Account is already closed."

        if abs(acc.balance) > 0.001:
            return False, f"Balance must be zero before closing. Current balance: {acc.balance:.2f}"

        acc.status = "Closed"

        storage.save_data(self)
        return True, f"Account {account_number} closed successfully."

    # ── Display helpers ──────────────────────────────────────────────────────

    def get_all_accounts(self):
        return self.accounts_ll.display_all()

    def get_active_accounts(self):
        return self.accounts_ll.display_active()

    def get_closed_accounts(self):
        return self.accounts_ll.display_closed()

    # ════════════════════════════════════════════════════════════════════════
    # TRANSACTION ID GENERATOR
    # ════════════════════════════════════════════════════════════════════════

    def _next_txn_id(self):
        self.transaction_counter += 1
        return f"TXN{self.transaction_counter:04d}"

    # ════════════════════════════════════════════════════════════════════════
    # FINANCIAL TRANSACTIONS
    # ════════════════════════════════════════════════════════════════════════

    # ── Deposit ─────────────────────────────────────────────────────────────

    def deposit(self, account_number, amount):
        """
        Deposit money into an active account.

        Returns (True, Transaction, prev_balance, new_balance, message) on success.
        Returns (False, None, None, None, error_message) on failure.
        """
        acc = self.search_account(account_number)
        if acc is None:
            return False, None, None, None, "Account not found."
        if acc.status == "Closed":
            return False, None, None, None, "Cannot deposit into a closed account."

        try:
            amt = float(amount)
        except (ValueError, TypeError):
            return False, None, None, None, "Amount must be a valid number."

        if amt <= 0:
            return False, None, None, None, "Deposit amount must be greater than zero."

        prev_balance = acc.balance
        acc.balance += amt
        new_balance  = acc.balance

        txn_id = self._next_txn_id()
        txn = Transaction(
            transaction_id  = txn_id,
            source_account  = acc.account_number,
            dest_account    = None,
            trans_type      = "Deposit",
            amount          = amt,
            sequence_number = self.transaction_counter,
            status          = "Successful"
        )
        self.transaction_history.append(txn)
        self.undo_stack.push(txn)   # Deposit is reversible

        storage.save_data(self)

        return True, txn, prev_balance, new_balance, "Deposit successful."

    # ── Withdrawal ──────────────────────────────────────────────────────────

    def withdraw(self, account_number, amount):
        """
        Withdraw money from an active account.
        """
        acc = self.search_account(account_number)
        if acc is None:
            return False, None, None, None, "Account not found."
        if acc.status == "Closed":
            return False, None, None, None, "Cannot withdraw from a closed account."

        try:
            amt = float(amount)
        except (ValueError, TypeError):
            return False, None, None, None, "Amount must be a valid number."

        if amt <= 0:
            return False, None, None, None, "Withdrawal amount must be greater than zero."

        if acc.balance < amt:
            return False, None, None, None, (
                f"Insufficient balance. Available: {acc.balance:.2f}, Requested: {amt:.2f}"
            )

        prev_balance = acc.balance
        acc.balance -= amt
        new_balance  = acc.balance

        txn_id = self._next_txn_id()
        txn = Transaction(
            transaction_id  = txn_id,
            source_account  = acc.account_number,
            dest_account    = None,
            trans_type      = "Withdrawal",
            amount          = amt,
            sequence_number = self.transaction_counter,
            status          = "Successful"
        )
        self.transaction_history.append(txn)
        self.undo_stack.push(txn)   # Withdrawal is reversible

        storage.save_data(self)

        return True, txn, prev_balance, new_balance, "Withdrawal successful."

    # ── Transfer ────────────────────────────────────────────────────────────

    def transfer(self, sender_acc_num, receiver_acc_num, amount):
        """
        Transfer money from one active account to another.
        Both balance changes happen together — if any check fails,
        neither balance is changed.
        """
        # Validate inputs first (no balance changes yet)
        try:
            s_num = int(sender_acc_num)
            r_num = int(receiver_acc_num)
        except (ValueError, TypeError):
            return False, None, None, None, None, None, "Invalid account number format."

        if s_num == r_num:
            return False, None, None, None, None, None, "Sender and receiver cannot be the same account."

        sender   = self.search_account(s_num)
        receiver = self.search_account(r_num)

        if sender is None:
            return False, None, None, None, None, None, "Sender account not found."
        if receiver is None:
            return False, None, None, None, None, None, "Receiver account not found."
        if sender.status == "Closed":
            return False, None, None, None, None, None, "Sender account is closed."
        if receiver.status == "Closed":
            return False, None, None, None, None, None, "Receiver account is closed."

        try:
            amt = float(amount)
        except (ValueError, TypeError):
            return False, None, None, None, None, None, "Amount must be a valid number."

        if amt <= 0:
            return False, None, None, None, None, None, "Transfer amount must be greater than zero."

        if sender.balance < amt:
            return False, None, None, None, None, None, (
                f"Insufficient balance. Sender has: {sender.balance:.2f}, "
                f"Requested: {amt:.2f}"
            )

        # --- Perform both balance updates atomically ---
        sender_prev   = sender.balance
        receiver_prev = receiver.balance

        sender.balance   -= amt
        receiver.balance += amt

        sender_new   = sender.balance
        receiver_new = receiver.balance

        txn_id = self._next_txn_id()
        txn = Transaction(
            transaction_id  = txn_id,
            source_account  = s_num,
            dest_account    = r_num,
            trans_type      = "Transfer",
            amount          = amt,
            sequence_number = self.transaction_counter,
            status          = "Successful"
        )
        self.transaction_history.append(txn)
        self.undo_stack.push(txn)   # Transfer is reversible

        # Add graph relationship
        self.graph.add_edge(s_num, r_num)

        storage.save_data(self)

        return (True, txn,
                sender_prev, sender_new,
                receiver_prev, receiver_new,
                "Transfer successful.")

    # ── Balance inquiry ──────────────────────────────────────────────────────

    def balance_inquiry(self, account_number):
        """
        Return the balance of an account.
        Does NOT create a transaction record and does NOT push to the undo stack.
        """
        acc = self.search_account(account_number)
        if acc is None:
            return False, None, "Account not found."
        return True, acc.balance, f"Balance for account {account_number}: {acc.balance:.2f}"

    # ════════════════════════════════════════════════════════════════════════
    # UNDO (TRANSACTION REVERSAL)
    # ════════════════════════════════════════════════════════════════════════

    def undo_last_transaction(self):
        """
        Reverse the most recent eligible transaction from the undo stack.

        Rules
        -----
        - Undo Deposit  : deduct the amount from the account (must have enough balance).
        - Undo Withdrawal: return the amount to the account.
        - Undo Transfer : take the amount from the receiver and return to sender
                          (receiver must have enough balance).
        - Each transaction can only be reversed once.

        Returns (True, reversal_txn, message) on success.
        Returns (False, None, error_message) on failure.
        """
        if self.undo_stack.is_empty():
            return False, None, "No transactions available to undo."

        txn = self.undo_stack.peek()

        # Safety: skip already-reversed transactions at the top of the stack
        # (shouldn't happen in normal flow, but guard anyway)
        while txn is not None and txn.reversed:
            self.undo_stack.pop()
            txn = self.undo_stack.peek()

        if txn is None:
            return False, None, "No reversible transactions available."

        # --- Attempt reversal ---
        if txn.trans_type == "Deposit":
            acc = self.search_account(txn.source_account)
            if acc is None:
                return False, None, "Original account no longer exists."
            if acc.balance < txn.amount:
                return False, None, (
                    f"Cannot reverse deposit: account balance ({acc.balance:.2f}) "
                    f"is less than the deposit amount ({txn.amount:.2f})."
                )
            acc.balance -= txn.amount

        elif txn.trans_type == "Withdrawal":
            acc = self.search_account(txn.source_account)
            if acc is None:
                return False, None, "Original account no longer exists."
            acc.balance += txn.amount

        elif txn.trans_type == "Transfer":
            sender   = self.search_account(txn.source_account)
            receiver = self.search_account(txn.dest_account)
            if sender is None or receiver is None:
                return False, None, "One of the original accounts no longer exists."
            if receiver.balance < txn.amount:
                return False, None, (
                    f"Cannot reverse transfer: receiver balance ({receiver.balance:.2f}) "
                    f"is less than the transfer amount ({txn.amount:.2f})."
                )
            receiver.balance -= txn.amount
            sender.balance   += txn.amount

        else:
            return False, None, f"Transaction type '{txn.trans_type}' cannot be reversed."

        # --- Mark original transaction as reversed ---
        txn.reversed = True
        txn.status   = "Reversed"

        # Remove from stack (it has been consumed)
        self.undo_stack.pop()

        # --- Record the reversal as a new transaction ---
        rev_id = self._next_txn_id()
        reversal = Transaction(
            transaction_id  = rev_id,
            source_account  = txn.source_account,
            dest_account    = txn.dest_account,
            trans_type      = "Reversal",
            amount          = txn.amount,
            sequence_number = self.transaction_counter,
            status          = "Successful"
        )
        self.transaction_history.append(reversal)
        # Reversals are NOT pushed back onto the undo stack

        storage.save_data(self)

        return True, reversal, f"Transaction {txn.transaction_id} reversed successfully."

    def peek_undo(self):
        """Return the top stack transaction (the one that WOULD be reversed) or None."""
        if self.undo_stack.is_empty():
            return None

        # Find the first non-reversed transaction from the top
        items = self.undo_stack.display()
        for t in items:
            if not t.reversed:
                return t
        return None

    # ════════════════════════════════════════════════════════════════════════
    # CUSTOMER SERVICE TOKEN QUEUE
    # ════════════════════════════════════════════════════════════════════════

    def generate_token(self, account_number, service_purpose):
        """
        Issue a service token for a customer and add them to the queue.
        """
        try:
            acc_num = int(account_number)
        except (ValueError, TypeError):
            return False, None, "Invalid account number."

        acc = self.search_account(acc_num)
        if acc is None:
            return False, None, "Account not found."

        if not service_purpose.strip():
            return False, None, "Service purpose cannot be empty."

        self.token_counter += 1
        token_num = f"T{self.token_counter:03d}"

        self.service_queue.enqueue(
            token_number    = token_num,
            account_number  = acc_num,
            customer_name   = acc.customer_name,
            service_purpose = service_purpose.strip()
        )

        storage.save_data(self)

        return True, token_num, f"Token {token_num} generated. You are in the queue."

    def serve_next_customer(self):
        """
        Remove and return the next customer from the queue (FIFO).
        """
        if self.service_queue.is_empty():
            return False, None, "The service queue is empty."

        served = self.service_queue.dequeue()

        storage.save_data(self)

        return True, served, (
            f"Now serving Token {served['token_number']} — "
            f"{served['customer_name']} (Account {served['account_number']})."
        )

    def get_queue_display(self):
        return self.service_queue.display()

    # ════════════════════════════════════════════════════════════════════════
    # TRANSACTION HISTORY HELPERS
    # ════════════════════════════════════════════════════════════════════════

    def get_all_transactions(self):
        return self.transaction_history.get_all()

    def get_account_transactions(self, account_number):
        try:
            acc_num = int(account_number)
        except (ValueError, TypeError):
            return []
        return self.transaction_history.get_by_account(acc_num)

    # ════════════════════════════════════════════════════════════════════════
    # DASHBOARD STATISTICS
    # ════════════════════════════════════════════════════════════════════════

    def get_dashboard_stats(self):
        """Return a dictionary of statistics for the dashboard screen."""
        all_accounts  = self.get_all_accounts()
        active_count  = sum(1 for a in all_accounts if a.status == "Active")
        closed_count  = sum(1 for a in all_accounts if a.status == "Closed")
        total_balance = sum(a.balance for a in all_accounts if a.status == "Active")

        all_txns = self.get_all_transactions()
        successful_txns = [t for t in all_txns if t.status == "Successful"]

        # Last 5 transactions — copy the slice so we do not mutate the original list
        recent_slice = all_txns[-5:] if len(all_txns) >= 5 else list(all_txns)
        recent = list(reversed(recent_slice))   # Show newest first, non-mutating

        return {
            "total_accounts":       len(all_accounts),
            "active_accounts":      active_count,
            "closed_accounts":      closed_count,
            "total_active_balance": total_balance,
            "total_transactions":   len(successful_txns),
            "recent_transactions":  recent
        }
