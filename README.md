# Digital Banking and Transaction Management System
### DSA Semester Project — Fall 2026

---

## Project Overview

A complete desktop banking simulation built with Python and Tkinter. It
demonstrates five manually-implemented data structures:

- **Linked List** — primary account storage
- **Binary Search Tree (BST)** — fast account searching
- **Queue** — customer service token system (FIFO)
- **Stack** — transaction undo system (LIFO)
- **Graph** — account transfer relationships

No external libraries are used. Standard Python only.

---

## Requirements

- Python 3.8 or higher
- Tkinter (included with the standard Python installation on Windows)

**Check your Python version:**
```
python --version
```

**Check that Tkinter is available:**
```
python -m tkinter
```
A small test window should appear. Close it and proceed.

---

## Folder Structure

```
Digital_Banking_System/
│
├── main.py               ← Run this to start the application
├── account.py            ← Account class
├── linked_list.py        ← Custom linked list
├── bst.py                ← Custom binary search tree
├── queue_ds.py           ← Custom FIFO queue
├── stack_ds.py           ← Custom LIFO stack
├── transaction.py        ← Transaction class and transaction linked list
├── graph_ds.py           ← Simple account relationship graph
├── banking_system.py     ← Core banking operations
├── storage.py            ← JSON save and load
├── gui.py                ← Tkinter GUI
├── benchmark.py          ← Performance benchmarking
│
├── tests/
│   └── test_all.py       ← All automated unit tests
│
├── data/
│   └── banking_data.json ← Auto-created on first run
│
├── results/
│   └── benchmark_results.csv ← Created when benchmark runs
│
├── complexity_notes.md   ← Algorithm complexity analysis
├── LEARNING_GUIDE.md     ← Viva preparation guide
├── README.md             ← This file
└── requirements.txt      ← No external dependencies
```

---

## How to Run

### 1 — Launch the Application

Open a terminal (Command Prompt or PowerShell) in the
`Digital_Banking_System` folder and run:

```
python main.py
```

The application window will open. Data is saved automatically to
`data/banking_data.json` after every successful operation.

---

### 2 — Run the Automated Tests

From inside the `Digital_Banking_System` folder:

```
python -m unittest tests/test_all.py -v
```

All tests should pass. The tests do NOT modify `banking_data.json` because
the save function is patched to do nothing during testing.

---

### 3 — Run the Performance Benchmark

```
python benchmark.py
```

Results are printed to the terminal and saved to:
```
results/benchmark_results.csv
```

The benchmark uses only synthetic data and does not change your banking data.

---

## Quick Start Guide

1. **Create accounts** — Go to "Create Account", fill in the form, click
   "Create Account". Note the generated account number shown in the success
   message.

2. **Deposit money** — Go to "Deposit", enter the account number and amount.

3. **Transfer money** — Go to "Transfer", enter sender, receiver, and amount.

4. **Undo a transaction** — Go to "Undo Transaction" to reverse the last
   reversible transaction.

5. **Service queue** — Go to "Service Queue", enter an account number and
   service purpose, click "Generate Token". Click "Serve Next Customer" to
   process them in FIFO order.

6. **View DSA info** — Go to "DSA Info" to see explanations and diagrams of
   every data structure used, plus the live graph of account relationships.

---

## Known Limitations

1. **BST is unbalanced.** For this project's sequential account numbers, the
   BST can degrade toward O(n) search in the worst case. An AVL tree would
   fix this but is out of scope for this assignment.

2. **Queue is not persisted across restarts.** Active queue tokens are reset
   when the application closes. Account records and transaction history are
   fully persisted.

3. **No authentication.** This is an educational simulation. There is no
   login, password, or session management.

4. **Single-user.** The application is designed for one user at a time, not
   concurrent access.

---

## File Descriptions

| File | Purpose |
|---|---|
| `main.py` | Entry point. Loads data, rebuilds structures, starts GUI. |
| `account.py` | Account class with all customer and financial fields. |
| `linked_list.py` | Custom Node and LinkedList — O(1) insert, O(n) search. |
| `bst.py` | Custom TreeNode and BST — O(log n) avg search. |
| `queue_ds.py` | Custom QueueNode and Queue — FIFO, O(1) enqueue/dequeue. |
| `stack_ds.py` | Custom StackNode and Stack — LIFO, O(1) push/pop. |
| `transaction.py` | Transaction class and TransactionLinkedList for history. |
| `graph_ds.py` | Simple undirected graph for transfer relationships. |
| `banking_system.py` | All banking logic. No GUI code here. |
| `storage.py` | JSON serialization and structure rebuilding on startup. |
| `gui.py` | Complete Tkinter interface with all 10 screens. |
| `benchmark.py` | Empirical performance tests with CSV export. |
| `tests/test_all.py` | 40+ automated unit tests covering every requirement. |
