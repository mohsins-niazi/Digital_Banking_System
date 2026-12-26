# queue_ds.py
# Custom FIFO Queue for the Customer Service Token System.
# Customers request tokens and are served in the order they arrived (First In, First Out).

class QueueNode:
    """
    A single node in the queue.
    Holds one token/customer record and a pointer to the next node.
    """

    def __init__(self, token_number, account_number, customer_name, service_purpose):
        self.token_number    = token_number     # Unique token, e.g. T001
        self.account_number  = account_number   # Customer's account number
        self.customer_name   = customer_name    # Customer's name
        self.service_purpose = service_purpose  # E.g. "Withdrawal", "Account Update"
        self.next            = None             # Points to the next QueueNode


class Queue:
    """
    Custom FIFO queue using linked nodes.

    front → first node (the next to be served)
    rear  → last node  (the most recently enqueued)

    enqueue — O(1): add at rear
    dequeue — O(1): remove from front
    peek    — O(1): read front without removing
    """

    def __init__(self):
        self.front = None   # First customer waiting (served next)
        self.rear  = None   # Last customer who joined
        self.count = 0      # Number of customers currently waiting

    # ── Enqueue ─────────────────────────────────────────────────────────────

    def enqueue(self, token_number, account_number, customer_name, service_purpose):
        """
        Add a new customer to the back of the queue.
        Time Complexity: O(1) — we always add at the rear pointer.
        """
        new_node = QueueNode(token_number, account_number, customer_name, service_purpose)

        if self.rear is None:
            # Queue is empty — both front and rear point to the new node
            self.front = new_node
            self.rear  = new_node
        else:
            # Link old rear to new node, then advance rear
            self.rear.next = new_node
            self.rear      = new_node

        self.count += 1

    # ── Dequeue ─────────────────────────────────────────────────────────────

    def dequeue(self):
        """
        Remove and return the front customer's data.
        Time Complexity: O(1) — we always remove from the front pointer.
        Returns a dictionary with the served customer's details, or None if empty.
        """
        if self.is_empty():
            return None

        served_node = self.front
        self.front  = self.front.next

        if self.front is None:
            # Queue is now empty
            self.rear = None

        self.count -= 1

        return {
            "token_number":    served_node.token_number,
            "account_number":  served_node.account_number,
            "customer_name":   served_node.customer_name,
            "service_purpose": served_node.service_purpose
        }

    # ── Peek ────────────────────────────────────────────────────────────────

    def peek(self):
        """
        Return the front customer's data WITHOUT removing them.
        Time Complexity: O(1).
        Returns a dictionary or None if empty.
        """
        if self.is_empty():
            return None

        node = self.front
        return {
            "token_number":    node.token_number,
            "account_number":  node.account_number,
            "customer_name":   node.customer_name,
            "service_purpose": node.service_purpose
        }

    # ── Display ─────────────────────────────────────────────────────────────

    def display(self):
        """
        Traverse the queue from front to rear and return a list of customer dicts.
        Time Complexity: O(n).
        """
        result  = []
        current = self.front
        while current is not None:
            result.append({
                "token_number":    current.token_number,
                "account_number":  current.account_number,
                "customer_name":   current.customer_name,
                "service_purpose": current.service_purpose
            })
            current = current.next
        return result

    # ── Helpers ─────────────────────────────────────────────────────────────

    def is_empty(self):
        return self.front is None

    def size(self):
        return self.count
