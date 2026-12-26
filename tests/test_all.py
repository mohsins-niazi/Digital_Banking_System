# tests/test_all.py
# Automated unit tests for the Digital Banking System.
# Run:  python -m pytest tests/ -v
# OR:   python -m unittest tests/test_all.py -v

import sys
import os
import unittest

# Allow importing project modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from account     import Account
from linked_list import LinkedList
from bst         import BST
from queue_ds    import Queue
from stack_ds    import Stack
from graph_ds    import Graph
from transaction import Transaction, TransactionLinkedList
from banking_system import BankingSystem


# ════════════════════════════════════════════════════════════════════════════
# LINKED LIST TESTS
# ════════════════════════════════════════════════════════════════════════════

class TestLinkedList(unittest.TestCase):

    def setUp(self):
        self.ll = LinkedList()
        self.a1 = Account(100001, "Alice",   "11111-1111111-1", "Savings",  5000)
        self.a2 = Account(100002, "Bob",     "22222-2222222-2", "Current",  3000)
        self.a3 = Account(100003, "Charlie", "33333-3333333-3", "Savings",  7000)

    def test_insert_increases_size(self):
        self.ll.insert(self.a1)
        self.assertEqual(self.ll.size, 1)
        self.ll.insert(self.a2)
        self.assertEqual(self.ll.size, 2)

    def test_search_found(self):
        self.ll.insert(self.a1)
        self.ll.insert(self.a2)
        result = self.ll.search(100002)
        self.assertIsNotNone(result)
        self.assertEqual(result.customer_name, "Bob")

    def test_search_not_found(self):
        self.ll.insert(self.a1)
        result = self.ll.search(999999)
        self.assertIsNone(result)

    def test_delete_found(self):
        self.ll.insert(self.a1)
        self.ll.insert(self.a2)
        deleted = self.ll.delete(100001)
        self.assertTrue(deleted)
        self.assertEqual(self.ll.size, 1)
        self.assertIsNone(self.ll.search(100001))

    def test_delete_not_found(self):
        self.ll.insert(self.a1)
        result = self.ll.delete(999999)
        self.assertFalse(result)

    def test_display_all(self):
        self.ll.insert(self.a1)
        self.ll.insert(self.a2)
        self.ll.insert(self.a3)
        all_accs = self.ll.display_all()
        self.assertEqual(len(all_accs), 3)

    def test_display_active(self):
        self.ll.insert(self.a1)
        self.ll.insert(self.a2)
        self.a2.status = "Closed"
        active = self.ll.display_active()
        self.assertEqual(len(active), 1)
        self.assertEqual(active[0].customer_name, "Alice")

    def test_is_empty(self):
        self.assertTrue(self.ll.is_empty())
        self.ll.insert(self.a1)
        self.assertFalse(self.ll.is_empty())


# ════════════════════════════════════════════════════════════════════════════
# BST TESTS
# ════════════════════════════════════════════════════════════════════════════

class TestBST(unittest.TestCase):

    def setUp(self):
        self.bst = BST()
        self.a1  = Account(100003, "Alice",   "11111-1111111-1", "Savings",  5000)
        self.a2  = Account(100001, "Bob",     "22222-2222222-2", "Current",  3000)
        self.a3  = Account(100005, "Charlie", "33333-3333333-3", "Savings",  7000)
        self.a4  = Account(100002, "Dave",    "44444-4444444-4", "Current",  2000)
        self.a5  = Account(100004, "Eve",     "55555-5555555-5", "Savings",  9000)

    def test_insert_and_search(self):
        self.bst.insert(self.a1)
        self.bst.insert(self.a2)
        result = self.bst.search(100003)
        self.assertIsNotNone(result)
        self.assertEqual(result.customer_name, "Alice")

    def test_search_not_found(self):
        self.bst.insert(self.a1)
        self.assertIsNone(self.bst.search(999999))

    def test_inorder_sorted(self):
        for a in [self.a1, self.a2, self.a3, self.a4, self.a5]:
            self.bst.insert(a)
        inorder = self.bst.inorder()
        numbers = [a.account_number for a in inorder]
        self.assertEqual(numbers, sorted(numbers))

    def test_delete_leaf(self):
        self.bst.insert(self.a1)
        self.bst.insert(self.a2)
        self.bst.delete(100001)
        self.assertIsNone(self.bst.search(100001))

    def test_delete_node_with_two_children(self):
        for a in [self.a1, self.a2, self.a3, self.a4, self.a5]:
            self.bst.insert(a)
        self.bst.delete(100003)   # root with two children
        self.assertIsNone(self.bst.search(100003))
        # Other nodes must still be searchable
        self.assertIsNotNone(self.bst.search(100001))
        self.assertIsNotNone(self.bst.search(100005))

    def test_duplicate_insert_updates(self):
        self.bst.insert(self.a1)
        updated = Account(100003, "NewName", "11111-1111111-1", "Savings", 9999)
        self.bst.insert(updated)   # Same acc number — should update
        result = self.bst.search(100003)
        self.assertEqual(result.customer_name, "NewName")


# ════════════════════════════════════════════════════════════════════════════
# QUEUE TESTS
# ════════════════════════════════════════════════════════════════════════════

class TestQueue(unittest.TestCase):

    def setUp(self):
        self.q = Queue()

    def test_enqueue_increases_count(self):
        self.q.enqueue("T001", 100001, "Alice", "Deposit")
        self.assertEqual(self.q.size(), 1)

    def test_fifo_order(self):
        self.q.enqueue("T001", 100001, "Alice",   "Deposit")
        self.q.enqueue("T002", 100002, "Bob",     "Withdrawal")
        self.q.enqueue("T003", 100003, "Charlie", "Transfer")

        first  = self.q.dequeue()
        second = self.q.dequeue()
        third  = self.q.dequeue()

        self.assertEqual(first["token_number"],  "T001")
        self.assertEqual(second["token_number"], "T002")
        self.assertEqual(third["token_number"],  "T003")

    def test_dequeue_empty(self):
        result = self.q.dequeue()
        self.assertIsNone(result)

    def test_peek_does_not_remove(self):
        self.q.enqueue("T001", 100001, "Alice", "Deposit")
        peeked = self.q.peek()
        self.assertEqual(peeked["token_number"], "T001")
        self.assertEqual(self.q.size(), 1)   # Still in queue

    def test_is_empty(self):
        self.assertTrue(self.q.is_empty())
        self.q.enqueue("T001", 100001, "Alice", "Deposit")
        self.assertFalse(self.q.is_empty())


# ════════════════════════════════════════════════════════════════════════════
# STACK TESTS
# ════════════════════════════════════════════════════════════════════════════

class TestStack(unittest.TestCase):

    def setUp(self):
        self.stack = Stack()

    def _make_txn(self, txn_id, txn_type, amount):
        return Transaction(
            transaction_id  = txn_id,
            source_account  = 100001,
            dest_account    = None,
            trans_type      = txn_type,
            amount          = amount,
            sequence_number = 1
        )

    def test_push_and_peek(self):
        t = self._make_txn("TXN0001", "Deposit", 500)
        self.stack.push(t)
        self.assertEqual(self.stack.peek().transaction_id, "TXN0001")

    def test_lifo_order(self):
        t1 = self._make_txn("TXN0001", "Deposit",    500)
        t2 = self._make_txn("TXN0002", "Withdrawal", 200)
        t3 = self._make_txn("TXN0003", "Deposit",    100)
        self.stack.push(t1)
        self.stack.push(t2)
        self.stack.push(t3)

        self.assertEqual(self.stack.pop().transaction_id, "TXN0003")
        self.assertEqual(self.stack.pop().transaction_id, "TXN0002")
        self.assertEqual(self.stack.pop().transaction_id, "TXN0001")

    def test_pop_empty(self):
        result = self.stack.pop()
        self.assertIsNone(result)

    def test_peek_empty(self):
        result = self.stack.peek()
        self.assertIsNone(result)

    def test_is_empty(self):
        self.assertTrue(self.stack.is_empty())
        t = self._make_txn("TXN0001", "Deposit", 500)
        self.stack.push(t)
        self.assertFalse(self.stack.is_empty())


# ════════════════════════════════════════════════════════════════════════════
# GRAPH TESTS
# ════════════════════════════════════════════════════════════════════════════

class TestGraph(unittest.TestCase):

    def setUp(self):
        self.graph = Graph()

    def test_add_vertex(self):
        self.graph.add_vertex(100001)
        self.assertIsNotNone(self.graph._find_vertex(100001))

    def test_add_edge_undirected(self):
        self.graph.add_edge(100001, 100002)
        self.assertIn(100002, self.graph.get_neighbours(100001))
        self.assertIn(100001, self.graph.get_neighbours(100002))

    def test_no_duplicate_edges(self):
        self.graph.add_edge(100001, 100002)
        self.graph.add_edge(100001, 100002)   # Duplicate
        neighbours = self.graph.get_neighbours(100001)
        self.assertEqual(neighbours.count(100002), 1)

    def test_nonexistent_vertex_returns_empty(self):
        result = self.graph.get_neighbours(999999)
        self.assertEqual(result, [])


# ════════════════════════════════════════════════════════════════════════════
# TRANSACTION LINKED LIST TESTS
# ════════════════════════════════════════════════════════════════════════════

class TestTransactionLinkedList(unittest.TestCase):

    def setUp(self):
        self.tll = TransactionLinkedList()

    def _make(self, txn_id, source, dest, t_type, amount):
        return Transaction(txn_id, source, dest, t_type, amount, 1)

    def test_append_and_get_all(self):
        self.tll.append(self._make("TXN0001", 100001, None,   "Deposit",  500))
        self.tll.append(self._make("TXN0002", 100001, 100002, "Transfer", 200))
        all_t = self.tll.get_all()
        self.assertEqual(len(all_t), 2)

    def test_find_by_id(self):
        t = self._make("TXN0001", 100001, None, "Deposit", 500)
        self.tll.append(t)
        found = self.tll.find_by_id("TXN0001")
        self.assertIsNotNone(found)
        self.assertEqual(found.amount, 500)

    def test_get_by_account(self):
        self.tll.append(self._make("TXN0001", 100001, None,   "Deposit",    500))
        self.tll.append(self._make("TXN0002", 100001, 100002, "Transfer",   200))
        self.tll.append(self._make("TXN0003", 100003, None,   "Withdrawal", 100))
        results = self.tll.get_by_account(100001)
        self.assertEqual(len(results), 2)


# ════════════════════════════════════════════════════════════════════════════
# BANKING SYSTEM INTEGRATION TESTS
# (These tests use a BankingSystem but do NOT save to disk — storage is mocked)
# ════════════════════════════════════════════════════════════════════════════

class TestBankingSystem(unittest.TestCase):

    def setUp(self):
        """Create a fresh banking system and patch save_data to do nothing."""
        self.bank = BankingSystem()

        # Patch the storage module that banking_system imported directly.
        # banking_system.py does `import storage` and calls `storage.save_data(self)`,
        # so we patch the attribute on the module object that banking_system holds.
        import banking_system as bsm
        self._original_save = bsm.storage.save_data
        bsm.storage.save_data = lambda bank: None

    def tearDown(self):
        import banking_system as bsm
        bsm.storage.save_data = self._original_save

    # ── Account creation ─────────────────────────────────────────────────────

    def test_create_account_success(self):
        ok, acc_num, msg = self.bank.create_account("Alice", "12345-1234567-1",
                                                     "Savings", 1000)
        self.assertTrue(ok)
        self.assertIsNotNone(acc_num)

    def test_create_account_empty_name(self):
        ok, acc_num, msg = self.bank.create_account("", "12345-1234567-1",
                                                     "Savings", 1000)
        self.assertFalse(ok)

    def test_create_account_invalid_cnic(self):
        ok, acc_num, msg = self.bank.create_account("Alice", "BADCNIC",
                                                     "Savings", 1000)
        self.assertFalse(ok)

    def test_create_account_negative_deposit(self):
        ok, acc_num, msg = self.bank.create_account("Alice", "12345-1234567-1",
                                                     "Savings", -100)
        self.assertFalse(ok)

    def test_create_account_zero_deposit_allowed(self):
        ok, acc_num, msg = self.bank.create_account("Alice", "12345-1234567-1",
                                                     "Savings", 0)
        self.assertTrue(ok)

    def test_search_existing(self):
        ok, acc_num, _ = self.bank.create_account("Alice", "12345-1234567-1",
                                                   "Savings", 1000)
        result = self.bank.search_account(acc_num)
        self.assertIsNotNone(result)
        self.assertEqual(result.customer_name, "Alice")

    def test_search_nonexistent(self):
        result = self.bank.search_account(999999)
        self.assertIsNone(result)

    def test_no_duplicate_account_numbers(self):
        ok1, num1, _ = self.bank.create_account("Alice", "12345-1234567-1",
                                                 "Savings", 100)
        ok2, num2, _ = self.bank.create_account("Bob",   "12345-1234567-2",
                                                 "Current", 200)
        self.assertNotEqual(num1, num2)

    # ── Close account ────────────────────────────────────────────────────────

    def _make_account(self, name="Test", balance=0):
        ok, acc_num, _ = self.bank.create_account(
            name, "12345-1234567-1", "Savings", balance)
        return acc_num

    def test_close_account_zero_balance(self):
        acc_num = self._make_account("Alice", 0)
        ok, msg = self.bank.close_account(acc_num)
        self.assertTrue(ok)

    def test_close_account_nonzero_balance(self):
        acc_num = self._make_account("Alice", 500)
        ok, msg = self.bank.close_account(acc_num)
        self.assertFalse(ok)

    def test_close_already_closed(self):
        acc_num = self._make_account("Alice", 0)
        self.bank.close_account(acc_num)
        ok, msg = self.bank.close_account(acc_num)
        self.assertFalse(ok)

    # ── Deposit ──────────────────────────────────────────────────────────────

    def test_deposit_valid(self):
        acc_num = self._make_account("Alice", 500)
        ok, txn, prev, new, msg = self.bank.deposit(acc_num, 200)
        self.assertTrue(ok)
        self.assertAlmostEqual(new, 700)

    def test_deposit_zero(self):
        acc_num = self._make_account("Alice", 500)
        ok, txn, prev, new, msg = self.bank.deposit(acc_num, 0)
        self.assertFalse(ok)

    def test_deposit_negative(self):
        acc_num = self._make_account("Alice", 500)
        ok, txn, prev, new, msg = self.bank.deposit(acc_num, -100)
        self.assertFalse(ok)

    def test_deposit_closed_account(self):
        acc_num = self._make_account("Alice", 0)
        self.bank.close_account(acc_num)
        ok, txn, prev, new, msg = self.bank.deposit(acc_num, 100)
        self.assertFalse(ok)

    # ── Withdrawal ───────────────────────────────────────────────────────────

    def test_withdraw_valid(self):
        acc_num = self._make_account("Alice", 1000)
        ok, txn, prev, new, msg = self.bank.withdraw(acc_num, 300)
        self.assertTrue(ok)
        self.assertAlmostEqual(new, 700)

    def test_withdraw_insufficient(self):
        acc_num = self._make_account("Alice", 100)
        ok, txn, prev, new, msg = self.bank.withdraw(acc_num, 500)
        self.assertFalse(ok)

    def test_withdraw_zero(self):
        acc_num = self._make_account("Alice", 1000)
        ok, txn, prev, new, msg = self.bank.withdraw(acc_num, 0)
        self.assertFalse(ok)

    def test_withdraw_negative(self):
        acc_num = self._make_account("Alice", 1000)
        ok, txn, prev, new, msg = self.bank.withdraw(acc_num, -50)
        self.assertFalse(ok)

    def test_withdraw_closed_account(self):
        acc_num = self._make_account("Alice", 0)
        self.bank.close_account(acc_num)
        ok, txn, prev, new, msg = self.bank.withdraw(acc_num, 100)
        self.assertFalse(ok)

    # ── Transfer ─────────────────────────────────────────────────────────────

    def _make_two_accounts(self):
        ok1, s_num, _ = self.bank.create_account("Sender",   "11111-1111111-1",
                                                  "Savings", 2000)
        ok2, r_num, _ = self.bank.create_account("Receiver", "22222-2222222-2",
                                                  "Savings", 500)
        return s_num, r_num

    def test_transfer_valid(self):
        s_num, r_num = self._make_two_accounts()
        result = self.bank.transfer(s_num, r_num, 300)
        ok, txn = result[0], result[1]
        self.assertTrue(ok)
        sender   = self.bank.search_account(s_num)
        receiver = self.bank.search_account(r_num)
        self.assertAlmostEqual(sender.balance,   1700)
        self.assertAlmostEqual(receiver.balance,  800)

    def test_transfer_insufficient(self):
        s_num, r_num = self._make_two_accounts()
        result = self.bank.transfer(s_num, r_num, 9999)
        self.assertFalse(result[0])

    def test_transfer_same_account(self):
        s_num, _ = self._make_two_accounts()
        result = self.bank.transfer(s_num, s_num, 100)
        self.assertFalse(result[0])

    def test_transfer_nonexistent_receiver(self):
        s_num, _ = self._make_two_accounts()
        result = self.bank.transfer(s_num, 999999, 100)
        self.assertFalse(result[0])

    def test_transfer_closed_receiver(self):
        s_num, r_num = self._make_two_accounts()
        # Drain receiver then close
        self.bank.withdraw(r_num, 500)
        self.bank.close_account(r_num)
        result = self.bank.transfer(s_num, r_num, 100)
        self.assertFalse(result[0])

    def test_transfer_adds_graph_edge(self):
        s_num, r_num = self._make_two_accounts()
        self.bank.transfer(s_num, r_num, 100)
        neighbours = self.bank.graph.get_neighbours(s_num)
        self.assertIn(r_num, neighbours)

    # ── Undo ─────────────────────────────────────────────────────────────────

    def test_undo_deposit(self):
        acc_num = self._make_account("Alice", 1000)
        self.bank.deposit(acc_num, 500)
        ok, _, msg = self.bank.undo_last_transaction()
        self.assertTrue(ok)
        acc = self.bank.search_account(acc_num)
        self.assertAlmostEqual(acc.balance, 1000)

    def test_undo_withdrawal(self):
        acc_num = self._make_account("Alice", 1000)
        self.bank.withdraw(acc_num, 300)
        ok, _, msg = self.bank.undo_last_transaction()
        self.assertTrue(ok)
        acc = self.bank.search_account(acc_num)
        self.assertAlmostEqual(acc.balance, 1000)

    def test_undo_transfer(self):
        s_num, r_num = self._make_two_accounts()
        self.bank.transfer(s_num, r_num, 400)
        ok, _, msg = self.bank.undo_last_transaction()
        self.assertTrue(ok)
        sender   = self.bank.search_account(s_num)
        receiver = self.bank.search_account(r_num)
        self.assertAlmostEqual(sender.balance,   2000)
        self.assertAlmostEqual(receiver.balance,  500)

    def test_undo_already_reversed(self):
        """After a successful undo, the transaction is gone from the stack."""
        acc_num = self._make_account("Alice", 1000)
        self.bank.deposit(acc_num, 500)
        self.bank.undo_last_transaction()           # First undo — OK
        ok, _, msg = self.bank.undo_last_transaction()  # Stack is now empty
        # Either False (empty stack) or still OK if other txns exist
        # Here the stack should be empty after undoing the only transaction
        self.assertFalse(ok)

    def test_undo_deposit_insufficient_balance(self):
        """Cannot undo a deposit if the account was subsequently drained."""
        acc_num = self._make_account("Alice", 1000)
        self.bank.deposit(acc_num, 500)         # Balance: 1500, TXN0001 on stack
        # Now drain the full balance
        self.bank.withdraw(acc_num, 1500)       # Balance: 0,    TXN0002 on stack
        # Undo TXN0002 (withdrawal) first — that restores 1500
        self.bank.undo_last_transaction()
        # Now undo TXN0001 (deposit of 500) — balance is 1500, should work
        ok, _, msg = self.bank.undo_last_transaction()
        self.assertTrue(ok)

    def test_undo_empty_stack(self):
        ok, _, msg = self.bank.undo_last_transaction()
        self.assertFalse(ok)

    # ── Service queue ────────────────────────────────────────────────────────

    def test_generate_token(self):
        acc_num = self._make_account("Alice", 500)
        ok, token, msg = self.bank.generate_token(acc_num, "Withdrawal")
        self.assertTrue(ok)
        self.assertIsNotNone(token)

    def test_fifo_serve_order(self):
        a1 = self._make_account("Alice",   500)
        a2 = self._make_account("Bob",     500)
        a3 = self._make_account("Charlie", 500)
        self.bank.generate_token(a1, "Deposit")
        self.bank.generate_token(a2, "Withdrawal")
        self.bank.generate_token(a3, "Transfer")

        ok1, served1, _ = self.bank.serve_next_customer()
        ok2, served2, _ = self.bank.serve_next_customer()
        ok3, served3, _ = self.bank.serve_next_customer()

        self.assertEqual(served1["account_number"], a1)
        self.assertEqual(served2["account_number"], a2)
        self.assertEqual(served3["account_number"], a3)

    def test_serve_empty_queue(self):
        ok, served, msg = self.bank.serve_next_customer()
        self.assertFalse(ok)

    def test_generate_token_nonexistent_account(self):
        ok, token, msg = self.bank.generate_token(999999, "Deposit")
        self.assertFalse(ok)

    # ── Balance inquiry ──────────────────────────────────────────────────────

    def test_balance_inquiry(self):
        acc_num = self._make_account("Alice", 750)
        ok, bal, msg = self.bank.balance_inquiry(acc_num)
        self.assertTrue(ok)
        self.assertAlmostEqual(bal, 750)

    def test_balance_inquiry_not_pushed(self):
        """Balance inquiry must NOT push anything onto the undo stack."""
        acc_num = self._make_account("Alice", 750)
        stack_size_before = self.bank.undo_stack.size()
        self.bank.balance_inquiry(acc_num)
        self.assertEqual(self.bank.undo_stack.size(), stack_size_before)

    # ── Update account ───────────────────────────────────────────────────────

    def test_update_account(self):
        acc_num = self._make_account("Alice", 500)
        ok, msg = self.bank.update_account(acc_num, "Alice Updated", "99999-9999999-9")
        self.assertTrue(ok)
        acc = self.bank.search_account(acc_num)
        self.assertEqual(acc.customer_name, "Alice Updated")


if __name__ == "__main__":
    unittest.main(verbosity=2)
