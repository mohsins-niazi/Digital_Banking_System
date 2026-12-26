# linked_list.py
# Custom singly-linked list that stores Account objects.
# This is the PRIMARY collection of all account records.
# Every account is stored here and can be traversed, searched, or deleted.

class Node:
    """
    A single node in the linked list.
    Holds one Account object and a pointer to the next node.
    """

    def __init__(self, account):
        self.account = account   # The Account object stored in this node
        self.next    = None      # Reference to the next Node (or None if last)


class LinkedList:
    """
    Custom singly-linked list for storing bank accounts.

    Operations:
        insert   — O(1) insert at tail (we keep a tail pointer)
        search   — O(n) linear traversal
        delete   — O(n) traversal to find then remove
        display  — O(n) traversal
    """

    def __init__(self):
        self.head  = None   # Points to the first Node
        self.tail  = None   # Points to the last Node (for fast O(1) append)
        self.size  = 0      # Number of accounts stored

    # ── Insert ──────────────────────────────────────────────────────────────

    def insert(self, account):
        """
        Add a new account node at the end of the list.
        Time Complexity: O(1) because we have a tail pointer.
        """
        new_node = Node(account)
        if self.head is None:
            # List is empty — head and tail both point to the new node
            self.head = new_node
            self.tail = new_node
        else:
            # Attach after the current tail and update tail
            self.tail.next = new_node
            self.tail = new_node
        self.size += 1

    # ── Search ──────────────────────────────────────────────────────────────

    def search(self, account_number):
        """
        Find an account by account number using linear traversal.
        Time Complexity: O(n) — must visit every node until found.
        Returns the Account object if found, otherwise None.
        """
        current = self.head
        while current is not None:
            if current.account.account_number == account_number:
                return current.account
            current = current.next
        return None

    # ── Delete ──────────────────────────────────────────────────────────────

    def delete(self, account_number):
        """
        Remove the node that holds the given account number.
        Time Complexity: O(n) — we must traverse to find the node.
        Returns True if deleted, False if not found.
        """
        current  = self.head
        previous = None

        while current is not None:
            if current.account.account_number == account_number:
                if previous is None:
                    # Deleting the head node
                    self.head = current.next
                else:
                    # Bypass the current node
                    previous.next = current.next

                # Update tail if we deleted the last node
                if current.next is None:
                    self.tail = previous

                self.size -= 1
                return True

            previous = current
            current  = current.next

        return False   # Account not found

    # ── Display all ─────────────────────────────────────────────────────────

    def display_all(self):
        """
        Traverse every node and return a list of Account objects.
        Time Complexity: O(n).
        """
        accounts = []
        current = self.head
        while current is not None:
            accounts.append(current.account)
            current = current.next
        return accounts

    # ── Display active only ──────────────────────────────────────────────────

    def display_active(self):
        """Return only accounts with status == 'Active'. O(n)."""
        accounts = []
        current = self.head
        while current is not None:
            if current.account.status == "Active":
                accounts.append(current.account)
            current = current.next
        return accounts

    # ── Display closed only ──────────────────────────────────────────────────

    def display_closed(self):
        """Return only accounts with status == 'Closed'. O(n)."""
        accounts = []
        current = self.head
        while current is not None:
            if current.account.status == "Closed":
                accounts.append(current.account)
            current = current.next
        return accounts

    def is_empty(self):
        return self.head is None

    def __len__(self):
        return self.size
