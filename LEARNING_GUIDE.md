# Learning Guide
## Digital Banking and Transaction Management System
### For Viva and Presentation Preparation

---

> This guide explains everything in simple language so you can confidently answer
> questions from your instructor. Each section gives you a plain-English
> explanation, the why behind the design, and a step-by-step example.
>
> **Note:** This guide is study material to help you understand the project.
> Your official written report must be your own original work as required by
> the assignment.

---

## Part 1 — What Each Class Does

### `Account` (account.py)

An Account is a container for one customer's information:
- account_number, customer_name, cnic, account_type, balance, status.

It has two helper methods:
- `to_dict()` — converts the account to a plain dictionary so it can be saved to JSON.
- `from_dict(data)` — rebuilds an Account from a saved dictionary when the
  application restarts.

---

### `Node` and `LinkedList` (linked_list.py)

A `Node` wraps one Account and has a `next` pointer pointing to the next node.

The `LinkedList` keeps two pointers:
- `head` — the first node.
- `tail` — the last node (this is why insertion is O(1); we don't need to walk
  to the end).

The linked list is the **primary storage** for all accounts. Every account
is stored here.

---

### `TreeNode` and `BST` (bst.py)

A `TreeNode` holds one Account and two pointers: `left` and `right`.

The rule is: a node's left child has a smaller account number, and its right
child has a larger one. This is what makes searching fast — at each step you
eliminate half the remaining nodes.

The BST is used for **searching**. When you deposit into account 100003, the
system calls `bst.search(100003)`, which navigates the tree quickly.

---

### `QueueNode` and `Queue` (queue_ds.py)

A `QueueNode` holds one customer's token information.

The Queue keeps two pointers:
- `front` — the next customer to be served (dequeue happens here).
- `rear` — the last customer who joined (enqueue happens here).

This gives O(1) for both enqueue and dequeue.

---

### `StackNode` and `Stack` (stack_ds.py)

A `StackNode` holds one Transaction and a `below` pointer.

The Stack keeps one pointer: `top`. When you push a transaction, it goes on
top. When you undo, the top transaction is popped off first (last in, first out).

---

### `Transaction` and `TransactionLinkedList` (transaction.py)

A `Transaction` records everything about one financial event: its ID, type,
accounts involved, amount, and status.

`TransactionLinkedList` is a separate linked list just for transactions.
It has a `tail` pointer so appending is O(1).

---

### `Graph`, `GraphVertex`, `AdjNode` (graph_ds.py)

The Graph keeps a linked list of `GraphVertex` objects.
Each vertex represents one account.
Each vertex has its own adjacency linked list (`AdjNode` chain) listing the
accounts it has transferred money with.

When account A sends money to account B, `graph.add_edge(A, B)` is called,
adding B to A's list and A to B's list (undirected).

---

### `BankingSystem` (banking_system.py)

This is the brain of the application. It holds references to all the data
structures and implements every banking operation. The GUI calls methods on
this object; it never touches the data structures directly.

---

### `BankingApp` (gui.py)

The Tkinter window. Every screen is a method (`show_dashboard`,
`show_deposit`, etc.) that clears the content area and rebuilds it.

The GUI calls `BankingSystem` methods and displays the results.

---

## Part 2 — Why Each Data Structure is Used

| Structure | Reason it's used here |
|---|---|
| **Linked List** | Stores all account records. We insert frequently, and insertion is O(1) with a tail pointer. |
| **BST** | Every transaction requires finding an account. BST gives O(log n) average search vs. O(n) for linked list. |
| **Queue** | Customer service tokens must be served in the order they arrive (FIFO). A queue naturally models this. |
| **Stack** | We always undo the most recent transaction first (LIFO). A stack naturally models "last done, first undone." |
| **Graph** | Transfer relationships form a network. Accounts are nodes, transfers are edges. |

---

## Part 3 — How Data Moves Between Structures

**When an account is created:**
1. A new Account object is created.
2. It is inserted into the **Linked List** (primary storage).
3. The same Account object is inserted into the **BST** (for fast search).
4. Data is saved to JSON.

Both structures hold a **reference** to the same Account object — not a copy.
So when the balance is updated, it updates in both places automatically.

**When a transaction happens:**
1. BST searches for the account.
2. Balance is updated on the Account object (visible in linked list too).
3. A Transaction object is created.
4. It is appended to the **Transaction Linked List** (history).
5. If reversible (Deposit/Withdrawal/Transfer), it is pushed to the **Stack**.
6. For transfers, `graph.add_edge()` is called.
7. Everything is saved to JSON.

---

## Part 4 — Step-by-Step Examples

### Example A: Creating Account 100001

```
Input: Name="Ali Hassan", CNIC="12345-6789012-3", Type="Savings", Deposit=5000

Step 1: Validate inputs — name not empty, CNIC format correct, deposit >= 0.
Step 2: account_counter = 100000 + 1 = 100001.
Step 3: Create Account(100001, "Ali Hassan", "12345-6789012-3", "Savings", 5000).
Step 4: linked_list.insert(account) — O(1), attached at tail.
Step 5: bst.insert(account) — navigates from root, finds correct position.
Step 6: Save to JSON.
Step 7: Return (True, 100001, "Account 100001 created successfully.").
```

### Example B: Depositing PKR 2,000 into Account 100001

```
Starting state: Account 100001 balance = 5000.

Step 1: Validate amount: 2000 > 0 ✓
Step 2: bst.search(100001) → returns Account object.
Step 3: Check status = "Active" ✓
Step 4: prev_balance = 5000
Step 5: acc.balance += 2000 → balance = 7000
Step 6: Create Transaction("TXN0001", 100001, None, "Deposit", 2000, 1, "Successful")
Step 7: transaction_history.append(TXN0001) — O(1)
Step 8: undo_stack.push(TXN0001) — O(1)
Step 9: Save to JSON.
Step 10: Return (True, TXN0001, 5000, 7000, "Deposit successful.")
```

### Example C: Transferring PKR 1,000 from 100001 to 100002

```
Starting state: Account 100001 balance = 7000, Account 100002 balance = 3000.

Step 1: Validate 100001 ≠ 100002 ✓
Step 2: bst.search(100001) → Sender found, status Active ✓
Step 3: bst.search(100002) → Receiver found, status Active ✓
Step 4: Validate amount 1000 > 0 ✓
Step 5: Check 7000 >= 1000 ✓
Step 6: sender.balance -= 1000 → 6000
Step 7: receiver.balance += 1000 → 4000
Step 8: Create Transaction("TXN0002", 100001, 100002, "Transfer", 1000, ...)
Step 9: transaction_history.append(TXN0002)
Step 10: undo_stack.push(TXN0002)
Step 11: graph.add_edge(100001, 100002)
Step 12: Save to JSON.
Step 13: Return (True, TXN0002, 7000, 6000, 3000, 4000, "Transfer successful.")
```

### Example D: Undoing the Transfer (TXN0002)

```
Stack before undo: top → [TXN0002 (Transfer, 1000)] → [TXN0001 (Deposit, 2000)]
Current balances:  100001 = 6000,  100002 = 4000

Step 1: undo_stack.peek() → TXN0002, type=Transfer, not reversed ✓
Step 2: User confirms.
Step 3: bst.search(100001) → Sender
Step 4: bst.search(100002) → Receiver
Step 5: Check receiver.balance (4000) >= 1000 ✓
Step 6: receiver.balance -= 1000 → 3000
Step 7: sender.balance += 1000 → 7000
Step 8: TXN0002.reversed = True, TXN0002.status = "Reversed"
Step 9: undo_stack.pop() — TXN0002 removed.
Step 10: Create Reversal transaction "TXN0003", append to history.
Step 11: Save to JSON.

Stack after undo: top → [TXN0001 (Deposit, 2000)]
Balances restored: 100001 = 7000, 100002 = 3000
```

### Example E: Queue Demonstration

```
Three customers request tokens:
  1. Account 100001, "Ali",   "Deposit"    → Token T001, enqueued at rear.
  2. Account 100002, "Sara",  "Withdrawal" → Token T002, enqueued at rear.
  3. Account 100003, "Ahmed", "Transfer"   → Token T003, enqueued at rear.

Queue state:  front[T001 → T002 → T003]rear

Staff presses "Serve Next":
  dequeue() → returns T001 (Ali, Deposit).
  Queue state: front[T002 → T003]rear

Staff presses "Serve Next" again:
  dequeue() → returns T002 (Sara, Withdrawal).
  Queue state: front[T003]rear

FIFO confirmed: T001 was first in, T001 was first out.
```

---

## Part 5 — How JSON Persistence Works

**Saving:**
1. Walk the linked list and convert each Account to a dictionary.
2. Walk the transaction linked list and convert each Transaction to a dictionary.
3. Get graph edges as a list of pairs.
4. Write everything as a single JSON file.

**Loading on startup:**
1. Read the JSON file. If missing/empty/corrupted, start fresh (safe recovery).
2. Create empty data structures.
3. For each account dictionary: create Account, insert into linked list AND BST.
4. For each transaction dictionary: create Transaction, append to transaction history.
5. Walk the transaction history. For every successful, non-reversed
   Deposit/Withdrawal/Transfer: push to the undo stack.
6. For each graph edge pair: call graph.add_edge().

**Why not just use dictionaries?**  
JSON is only the **file format**. The application uses linked lists, BSTs,
stacks, and queues as its actual runtime data structures. JSON is just a
snapshot stored on disk.

---

## Part 6 — Common Viva Questions and Answers

**Q: Why use a BST AND a linked list? Isn't that redundant?**  
A: They serve different purposes. The linked list is the primary store of all
accounts — any time we need to show all accounts or display only active/closed
ones, we traverse it. The BST is for fast search by account number. Because the
same Account object lives in both, there is no data duplication — just two
different ways to navigate to the same data.

**Q: What happens if two accounts have the same number?**  
A: The BST insert checks for equal keys and updates the existing node rather
than creating a duplicate. The linked list insert doesn't prevent duplicates by
itself, but the counter that generates account numbers always increments,
so duplicates never arise in normal operation.

**Q: Why is the BST worst case O(n)?**  
A: If we insert account numbers in sorted order (100001, 100002, 100003...),
each new node only gets a right child and the tree becomes a straight chain.
Searching such a tree requires visiting every node, just like a linked list.
In practice this project does insert numbers in sorted order, so for large
real data sets an AVL tree (self-balancing) would be better. We use an
unbalanced BST here as specified by the assignment.

**Q: Can an undo be undone?**  
A: No. When a transaction is reversed, it is marked as `reversed = True` and
removed from the stack. The reversal is recorded as a new "Reversal"
transaction but is NOT pushed onto the undo stack.

**Q: What prevents a negative balance after an undo?**  
A: Before any reversal, the system checks whether the account has sufficient
funds. For example, to undo a deposit, the account must still hold at least
the deposited amount. If not, the reversal is rejected with a clear message.

**Q: How is the graph used?**  
A: Every successful transfer calls `graph.add_edge(sender, receiver)`. The
graph then contains an undirected edge between the two accounts. This is for
display purposes on the DSA Info screen — it shows which accounts have
exchanged money. The graph never reads or modifies balances.
