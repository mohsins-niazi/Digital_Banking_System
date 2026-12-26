# bst.py
# Custom Binary Search Tree for fast account searching by account number.
# Every account is ALSO inserted here when created so we can search in O(log n)
# on average instead of O(n) with the linked list.

class TreeNode:
    """
    One node in the Binary Search Tree.
    Holds an Account object and left/right child pointers.
    """

    def __init__(self, account):
        self.account = account   # The Account stored here
        self.left    = None      # Left child  (smaller account number)
        self.right   = None      # Right child (larger account number)


class BST:
    """
    Unbalanced Binary Search Tree keyed on account_number.

    Why BST?
        Searching the linked list costs O(n).
        A BST brings average search cost down to O(log n) when
        account numbers are inserted in a reasonably random order.
        Worst case is O(n) if numbers are inserted in sorted order
        (the tree degenerates into a chain).

    Operations implemented:
        insert    — O(log n) average, O(n) worst
        search    — O(log n) average, O(n) worst
        delete    — O(log n) average, O(n) worst
        in-order  — O(n) always (visits every node)
    """

    def __init__(self):
        self.root = None   # The root TreeNode

    # ── Insert ──────────────────────────────────────────────────────────────

    def insert(self, account):
        """
        Insert an Account into the BST using its account_number as the key.
        Uses an iterative approach (no recursion) so it is easy to follow.
        """
        new_node = TreeNode(account)

        if self.root is None:
            self.root = new_node
            return

        current = self.root
        while True:
            if account.account_number < current.account.account_number:
                # Go left
                if current.left is None:
                    current.left = new_node
                    return
                else:
                    current = current.left
            elif account.account_number > current.account.account_number:
                # Go right
                if current.right is None:
                    current.right = new_node
                    return
                else:
                    current = current.right
            else:
                # Duplicate account number — update the stored account reference
                current.account = account
                return

    # ── Search ──────────────────────────────────────────────────────────────

    def search(self, account_number):
        """
        Find and return the Account with the given account_number.
        Returns None if not found.
        Uses iterative traversal — no recursion.
        """
        current = self.root
        while current is not None:
            if account_number == current.account.account_number:
                return current.account
            elif account_number < current.account.account_number:
                current = current.left
            else:
                current = current.right
        return None

    # ── Delete ──────────────────────────────────────────────────────────────

    def delete(self, account_number):
        """
        Remove the node with the given account_number from the BST.
        Handles three cases:
          1. Node has no children (leaf) — just remove it.
          2. Node has one child — link parent directly to that child.
          3. Node has two children — replace with in-order successor.
        Returns True if deleted, False if not found.
        """
        parent  = None
        current = self.root

        # Step 1 — find the node and its parent
        while current is not None:
            if account_number == current.account.account_number:
                break
            parent = current
            if account_number < current.account.account_number:
                current = current.left
            else:
                current = current.right

        if current is None:
            return False   # Not found

        # Step 2 — handle deletion based on number of children

        # Case 3: two children
        if current.left is not None and current.right is not None:
            # Find the in-order successor (smallest value in right subtree)
            successor_parent = current
            successor        = current.right
            while successor.left is not None:
                successor_parent = successor
                successor        = successor.left

            # Copy successor's account into current node
            current.account = successor.account

            # Now delete the successor node (it has at most one right child)
            if successor_parent == current:
                successor_parent.right = successor.right
            else:
                successor_parent.left = successor.right
            return True

        # Case 1 or 2: zero or one child
        if current.left is not None:
            child = current.left
        elif current.right is not None:
            child = current.right
        else:
            child = None

        if parent is None:
            # Deleting the root
            self.root = child
        elif parent.left == current:
            parent.left = child
        else:
            parent.right = child

        return True

    # ── In-order traversal ───────────────────────────────────────────────────

    def inorder(self):
        """
        Return all accounts in ascending account_number order.
        Uses an explicit stack (a plain Python list) to avoid recursion.
        Time Complexity: O(n).
        """
        result  = []
        stack   = []
        current = self.root

        while current is not None or len(stack) > 0:
            # Reach the leftmost node
            while current is not None:
                stack.append(current)
                current = current.left

            # Process node
            current = stack.pop()
            result.append(current.account)

            # Move to right subtree
            current = current.right

        return result

    def is_empty(self):
        return self.root is None
