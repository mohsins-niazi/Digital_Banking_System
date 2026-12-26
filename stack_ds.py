# stack_ds.py
# Custom LIFO Stack for the Transaction Undo system.
# When a financial transaction succeeds, it is pushed here.
# The user can pop the top transaction and reverse it.

class StackNode:
    """
    A single node in the stack.
    Holds one Transaction object and a pointer downward in the stack.
    """

    def __init__(self, transaction):
        self.transaction = transaction   # Transaction object (the reversible record)
        self.below       = None          # Points to the node below this one


class Stack:
    """
    Custom LIFO stack using linked nodes.

    top → most recently pushed transaction (first to be popped/undone)

    push — O(1)
    pop  — O(1)
    peek — O(1)

    Only successful, non-reversed financial transactions live here.
    Balance inquiries are never pushed.
    """

    def __init__(self):
        self.top   = None   # Points to the topmost StackNode
        self.count = 0      # Number of transactions currently on the stack

    # ── Push ────────────────────────────────────────────────────────────────

    def push(self, transaction):
        """
        Place a transaction on top of the stack.
        Time Complexity: O(1).
        """
        new_node       = StackNode(transaction)
        new_node.below = self.top   # New node points down to the old top
        self.top       = new_node   # Update the top pointer
        self.count    += 1

    # ── Pop ─────────────────────────────────────────────────────────────────

    def pop(self):
        """
        Remove and return the top transaction.
        Time Complexity: O(1).
        Returns the Transaction object, or None if the stack is empty.
        """
        if self.is_empty():
            return None

        top_node  = self.top
        self.top  = self.top.below   # Move top pointer down
        self.count -= 1

        top_node.below = None   # Detach the removed node
        return top_node.transaction

    # ── Peek ────────────────────────────────────────────────────────────────

    def peek(self):
        """
        Return the top transaction WITHOUT removing it.
        Time Complexity: O(1).
        Returns the Transaction object or None if empty.
        """
        if self.is_empty():
            return None
        return self.top.transaction

    # ── Display ─────────────────────────────────────────────────────────────

    def display(self):
        """
        Traverse from top to bottom and return a list of Transaction objects.
        Time Complexity: O(n).
        """
        result  = []
        current = self.top
        while current is not None:
            result.append(current.transaction)
            current = current.below
        return result

    # ── Helpers ─────────────────────────────────────────────────────────────

    def is_empty(self):
        return self.top is None

    def size(self):
        return self.count
