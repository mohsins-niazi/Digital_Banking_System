# Algorithm Complexity Notes
## Digital Banking and Transaction Management System
### DSA Course — Fall 2026

---

> **Important:** These analyses describe the **actual code in this project**, not
> generic textbook pseudocode. Every complexity claim corresponds to a real method
> you can find in the referenced file.

---

## 1. Linked List Operations (`linked_list.py`)

### 1.1 Linked List Insertion — `LinkedList.insert(account)`

| Property | Detail |
|---|---|
| **Purpose** | Add a new account to the end of the account list |
| **Input** | An Account object |
| **Output** | The node is attached; `size` increments |
| **Data Structure** | Singly-linked list with `head` and `tail` pointers |
| **Best Case** | O(1) |
| **Average Case** | O(1) |
| **Worst Case** | O(1) |
| **Space** | O(1) — one new node allocated |

**Why O(1)?**  
We keep a `tail` pointer. Adding a new node only requires updating `tail.next`
and moving `tail` forward. No traversal is needed.

**Step-by-step:**
1. Create a new Node wrapping the account.
2. If the list is empty: set `head = new_node`, `tail = new_node`.
3. Otherwise: `tail.next = new_node`, then `tail = new_node`.
4. Increment `size`.

---

### 1.2 Linked List Search — `LinkedList.search(account_number)`

| Property | Detail |
|---|---|
| **Purpose** | Find an account by account number |
| **Input** | Integer account number |
| **Output** | Account object or None |
| **Data Structure** | Singly-linked list |
| **Best Case** | O(1) — first node matches |
| **Average Case** | O(n/2) ≈ O(n) |
| **Worst Case** | O(n) — not found, or found at the last node |
| **Space** | O(1) — only a `current` pointer used |

**Why O(n)?**  
There is no ordering in the linked list. We must start at `head` and check
every node until we find a match or reach the end.

**Step-by-step:**
1. Set `current = head`.
2. While `current` is not None:
   - If `current.account.account_number == target`: return account.
   - Move: `current = current.next`.
3. Return None (not found).

---

### 1.3 Linked List Deletion — `LinkedList.delete(account_number)`

| Property | Detail |
|---|---|
| **Purpose** | Remove an account node by account number |
| **Input** | Integer account number |
| **Output** | True if deleted, False if not found |
| **Data Structure** | Singly-linked list |
| **Best Case** | O(1) — deleting the head |
| **Average Case** | O(n) |
| **Worst Case** | O(n) — node is last, or not found |
| **Space** | O(1) |

**Why O(n)?**  
We must traverse to find the node, tracking the `previous` pointer so we can
bypass the deleted node.

**Three cases handled:**
1. Node is the head — update `head`.
2. Node is in the middle — `previous.next = current.next`.
3. Node is the tail — also update `tail`.

---

## 2. Binary Search Tree Operations (`bst.py`)

### 2.1 BST Insertion — `BST.insert(account)`

| Property | Detail |
|---|---|
| **Purpose** | Add an account into the BST keyed on account number |
| **Input** | Account object |
| **Output** | TreeNode added at the correct position |
| **Data Structure** | Unbalanced BST |
| **Best Case** | O(1) — inserting into an empty tree (root) |
| **Average Case** | O(log n) — with randomly distributed account numbers |
| **Worst Case** | O(n) — if account numbers are inserted in strictly ascending or descending order (tree becomes a chain) |
| **Space** | O(1) — one new TreeNode |

**Step-by-step (iterative, no recursion):**
1. Create new TreeNode.
2. If `root` is None: set `root = new_node`, done.
3. Set `current = root`.
4. Loop:
   - If new acc_num < current acc_num: go left.
     - If `current.left` is None: attach here, done.
     - Else: `current = current.left`.
   - If new acc_num > current acc_num: go right (similar).
   - If equal: update existing node's account (no duplicate keys).

**Average case explained:**  
With randomly inserted numbers, the tree tends to be balanced. Each comparison
eliminates roughly half the remaining nodes, giving O(log n) steps.

---

### 2.2 BST Search — `BST.search(account_number)`

| Property | Detail |
|---|---|
| **Purpose** | Find an account by its number efficiently |
| **Input** | Integer account number |
| **Output** | Account object or None |
| **Data Structure** | Unbalanced BST |
| **Best Case** | O(1) — root node matches |
| **Average Case** | O(log n) |
| **Worst Case** | O(n) — degenerate tree |
| **Space** | O(1) |

**Comparison with linked list:**
- Linked list search: always O(n).
- BST search: O(log n) average, but O(n) worst case.
- For 1000 accounts: BST needs ~10 comparisons on average vs. 500 on average
  for the linked list.

---

### 2.3 BST Deletion — `BST.delete(account_number)`

| Property | Detail |
|---|---|
| **Purpose** | Remove an account node from the BST |
| **Input** | Integer account number |
| **Output** | True/False |
| **Data Structure** | Unbalanced BST |
| **Best Case** | O(log n) avg |
| **Worst Case** | O(n) |
| **Space** | O(1) |

**Three cases handled:**
1. **Leaf node** (no children): simply remove it.
2. **One child**: link parent directly to the child.
3. **Two children**: replace with the in-order successor (smallest value in
   the right subtree), then delete the successor node.

---

### 2.4 BST In-Order Traversal — `BST.inorder()`

| Property | Detail |
|---|---|
| **Purpose** | Return all accounts sorted by account number |
| **Input** | None |
| **Output** | List of Account objects in ascending order |
| **Data Structure** | BST + explicit stack (Python list used as a temporary stack) |
| **Best Case** | O(n) |
| **Average Case** | O(n) |
| **Worst Case** | O(n) |
| **Space** | O(h) where h = tree height; O(log n) avg, O(n) worst |

**Why always O(n)?**  
Every node must be visited exactly once to produce a complete sorted list.

---

## 3. Queue Operations (`queue_ds.py`)

### 3.1 Queue Enqueue — `Queue.enqueue(...)`

| Property | Detail |
|---|---|
| **Purpose** | Add a customer to the back of the service queue |
| **Input** | Token number, account number, name, service purpose |
| **Output** | New node attached at rear |
| **Data Structure** | Linked-node queue with `front` and `rear` pointers |
| **Best/Avg/Worst** | O(1) |
| **Space** | O(1) |

**Why O(1)?**  
We always add at `rear`. No traversal needed.

---

### 3.2 Queue Dequeue — `Queue.dequeue()`

| Property | Detail |
|---|---|
| **Purpose** | Serve the next customer (FIFO) |
| **Input** | None |
| **Output** | Dictionary with served customer's data, or None if empty |
| **Data Structure** | Linked-node queue |
| **Best/Avg/Worst** | O(1) |
| **Space** | O(1) |

**Why O(1)?**  
We always remove from `front`. One pointer update, no loop.

---

## 4. Stack Operations (`stack_ds.py`)

### 4.1 Stack Push — `Stack.push(transaction)`

| Property | Detail |
|---|---|
| **Purpose** | Record a reversible transaction on the undo stack |
| **Input** | Transaction object |
| **Output** | New node placed on top |
| **Data Structure** | Linked-node stack with `top` pointer |
| **Best/Avg/Worst** | O(1) |
| **Space** | O(1) |

---

### 4.2 Stack Pop — `Stack.pop()`

| Property | Detail |
|---|---|
| **Purpose** | Retrieve the most recent reversible transaction |
| **Input** | None |
| **Output** | Transaction object or None if empty |
| **Data Structure** | Linked-node stack |
| **Best/Avg/Worst** | O(1) |
| **Space** | O(1) |

---

## 5. Financial Operations (`banking_system.py`)

### 5.1 Deposit — `BankingSystem.deposit(account_number, amount)`

| Property | Detail |
|---|---|
| **Purpose** | Credit funds to an active account |
| **Input** | Account number, amount |
| **Output** | Success/failure, Transaction object, before/after balances |
| **Main Cost** | BST search: O(log n) average |
| **Best/Avg/Worst** | O(log n) avg / O(n) worst |
| **Space** | O(1) |

**Step-by-step:**
1. Validate inputs (O(1)).
2. Search account via BST — O(log n) avg.
3. Check status and amount.
4. Update `acc.balance`.
5. Create Transaction object and append to transaction history — O(1) with tail pointer.
6. Push to undo stack — O(1).
7. Save to JSON.

---

### 5.2 Withdrawal — `BankingSystem.withdraw(account_number, amount)`

| Property | Detail |
|---|---|
| **Main Cost** | BST search: O(log n) average |
| **Best/Avg/Worst** | O(log n) avg / O(n) worst |

Same structure as Deposit with an additional sufficient-balance check.

---

### 5.3 Money Transfer — `BankingSystem.transfer(sender, receiver, amount)`

| Property | Detail |
|---|---|
| **Purpose** | Move funds between two active accounts atomically |
| **Input** | Sender acc #, receiver acc #, amount |
| **Main Cost** | Two BST searches: O(log n) average each |
| **Best/Avg/Worst** | O(log n) avg / O(n) worst |
| **Space** | O(1) |

**Key design decision:**  
All validation happens before any balance change. If any check fails,
neither balance is modified. This guarantees consistency.

---

### 5.4 Transaction Reversal — `BankingSystem.undo_last_transaction()`

| Property | Detail |
|---|---|
| **Purpose** | Reverse the most recent reversible transaction |
| **Main Cost** | Stack pop O(1) + 1–2 BST searches O(log n) avg |
| **Best/Avg/Worst** | O(log n) avg |
| **Space** | O(1) |

---

## 6. Graph Operations (`graph_ds.py`)

### 6.1 Add Edge — `Graph.add_edge(acc_a, acc_b)`

| Property | Detail |
|---|---|
| **Purpose** | Record a transfer relationship between two accounts |
| **Input** | Two account numbers |
| **Main Cost** | Finding vertices: O(V) where V = number of vertices |
| **Best/Avg/Worst** | O(V) |
| **Space** | O(1) for the two new AdjNodes |

---

### 6.2 Get Neighbours — `Graph.get_neighbours(account_number)`

| Property | Detail |
|---|---|
| **Purpose** | Find all accounts that have transferred with a given account |
| **Input** | Account number |
| **Output** | List of account numbers |
| **Cost** | O(V) to find vertex + O(degree) to traverse adjacency list |
| **Space** | O(degree) for the returned list |

---

## 7. Summary Comparison Table

| Operation | Data Structure | Best | Average | Worst |
|---|---|---|---|---|
| Account insert | Linked List | O(1) | O(1) | O(1) |
| Account insert | BST | O(1) | O(log n) | O(n) |
| Account search | Linked List | O(1) | O(n) | O(n) |
| Account search | BST | O(1) | O(log n) | O(n) |
| Enqueue | Queue | O(1) | O(1) | O(1) |
| Dequeue | Queue | O(1) | O(1) | O(1) |
| Stack push | Stack | O(1) | O(1) | O(1) |
| Stack pop | Stack | O(1) | O(1) | O(1) |
| Deposit | BST-backed | O(1) | O(log n) | O(n) |
| Withdrawal | BST-backed | O(1) | O(log n) | O(n) |
| Transfer | BST-backed | O(1) | O(log n) | O(n) |
| Reversal | Stack + BST | O(1) | O(log n) | O(n) |

---

## 8. Important Notes on BST Worst Case

An **unbalanced BST** (which we use deliberately for simplicity) can degrade
to O(n) in its worst case. This happens when account numbers are inserted in
already-sorted order, turning the tree into a straight chain (each node only
has a right child). In this project, account numbers are generated
sequentially (100001, 100002, …), which is sorted input for the BST.

**Consequence:** In production, this would require a self-balancing BST
(e.g., AVL or Red-Black tree). For this educational project, the unbalanced
BST is used as specified, and the worst-case limitation is acknowledged.

The benchmarking module (`benchmark.py`) uses shuffled input to demonstrate
average-case O(log n) behaviour. For a fair academic comparison, the
benchmark should be understood as a demonstration of the average case, not
a proof of the worst case.
