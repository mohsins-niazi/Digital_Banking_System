# storage.py
# Handles saving and loading all application data to/from a JSON file.
# JSON is used ONLY as a file format — the actual data structures
# (linked list, BST, stack, queue, graph) are rebuilt from the JSON on startup.

import json
import os

DATA_FILE = os.path.join(os.path.dirname(__file__), "data", "banking_data.json")

# ── Default empty state ──────────────────────────────────────────────────────

def _empty_state():
    return {
        "account_counter":     100000,
        "transaction_counter": 0,
        "token_counter":       0,
        "accounts":            [],
        "transactions":        [],
        "graph_edges":         []
    }

# ── Save ─────────────────────────────────────────────────────────────────────

def save_data(banking_system):
    """
    Serialise the entire banking system state to JSON.
    Called after every successful state-changing operation.
    """
    state = {
        "account_counter":     banking_system.account_counter,
        "transaction_counter": banking_system.transaction_counter,
        "token_counter":       banking_system.token_counter,
        "accounts":            [],
        "transactions":        [],
        "graph_edges":         []
    }

    # Collect accounts from the linked list
    current = banking_system.accounts_ll.head
    while current is not None:
        state["accounts"].append(current.account.to_dict())
        current = current.next

    # Collect all transactions from the transaction history linked list
    current_t = banking_system.transaction_history.head
    while current_t is not None:
        state["transactions"].append(current_t.transaction.to_dict())
        current_t = current_t.next

    # Collect graph edges
    state["graph_edges"] = banking_system.graph.get_all_edges()

    # Ensure the data folder exists
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)

    # Write to file
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=4)
    except IOError as e:
        print(f"[Storage] ERROR saving data: {e}")


# ── Load ─────────────────────────────────────────────────────────────────────

def load_data():
    """
    Read the JSON file and return a plain Python dict.
    Returns an empty default state if the file is missing, empty, or corrupted.
    Displays a warning (not a crash) for corrupted files.
    """
    if not os.path.exists(DATA_FILE):
        return _empty_state(), "new"          # First run

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            content = f.read().strip()
        if not content:
            return _empty_state(), "empty"    # File exists but is empty

        data = json.loads(content)

        # Validate top-level keys and supply defaults for any that are missing
        required_keys = [
            "account_counter", "transaction_counter", "token_counter",
            "accounts", "transactions", "graph_edges"
        ]
        for key in required_keys:
            if key not in data:
                data[key] = _empty_state()[key]

        return data, "ok"

    except json.JSONDecodeError:
        return _empty_state(), "corrupted"    # Bad JSON — use safe empty state


# ── Rebuild ──────────────────────────────────────────────────────────────────

def rebuild_structures(banking_system, data, status):
    """
    After loading JSON data, re-populate all custom data structures.
    This reconstructs the linked list, BST, transaction history,
    undo stack, and graph from the saved plain-data dictionaries.

    Parameters
    ----------
    banking_system : BankingSystem
        The live system object whose structures will be populated.
    data : dict
        The dictionary loaded from JSON (or the empty default).
    status : str
        "ok", "new", "empty", or "corrupted" — used to decide whether
        to warn the user.
    """
    from account     import Account
    from transaction import Transaction

    banking_system.account_counter     = data.get("account_counter",     100000)
    banking_system.transaction_counter = data.get("transaction_counter", 0)
    banking_system.token_counter       = data.get("token_counter",       0)

    # --- Rebuild accounts into linked list and BST ---
    seen_account_numbers = set()
    for acc_dict in data.get("accounts", []):
        try:
            acc = Account.from_dict(acc_dict)
            if acc.account_number in seen_account_numbers:
                continue   # Skip duplicate during rebuild
            seen_account_numbers.add(acc.account_number)
            banking_system.accounts_ll.insert(acc)
            banking_system.accounts_bst.insert(acc)
        except (KeyError, TypeError):
            continue   # Skip malformed records

    # --- Rebuild transaction history linked list ---
    seen_txn_ids = set()
    for txn_dict in data.get("transactions", []):
        try:
            txn = Transaction.from_dict(txn_dict)
            if txn.transaction_id in seen_txn_ids:
                continue
            seen_txn_ids.add(txn.transaction_id)
            banking_system.transaction_history.append(txn)
        except (KeyError, TypeError):
            continue

    # --- Rebuild undo stack ---
    # Push all successful, non-reversed, reversible transactions onto the stack
    # in chronological order so the most recent ends up on top (LIFO).
    eligible = []
    current_t = banking_system.transaction_history.head
    while current_t is not None:
        t = current_t.transaction
        if (not t.reversed
                and t.status == "Successful"
                and t.trans_type in ("Deposit", "Withdrawal", "Transfer")):
            eligible.append(t)
        current_t = current_t.next

    # Push in chronological order — the last one ends up on top
    for txn in eligible:
        banking_system.undo_stack.push(txn)

    # --- Rebuild graph ---
    for edge in data.get("graph_edges", []):
        try:
            banking_system.graph.add_edge(edge[0], edge[1])
        except (IndexError, TypeError):
            continue

    return status   # Return status so caller can display a warning if needed
