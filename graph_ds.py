# graph_ds.py
# Simple undirected graph to visualise which accounts have transferred money
# to each other.  This is for EDUCATIONAL DISPLAY ONLY — it never affects balances.

class AdjNode:
    """
    A node in an adjacency list.
    Represents one neighbour of a vertex.
    """

    def __init__(self, account_number):
        self.account_number = account_number   # The neighbouring account
        self.next           = None             # Next neighbour in the list


class GraphVertex:
    """
    Represents one account (vertex) in the graph.
    Keeps a linked list of its neighbours (accounts it has exchanged money with).
    """

    def __init__(self, account_number):
        self.account_number = account_number   # This vertex's account number
        self.adj_head       = None             # Head of its adjacency linked list
        self.next_vertex    = None             # Next vertex in the global vertex list


class Graph:
    """
    Undirected graph stored as an adjacency list.

    Vertices represent accounts.
    An edge (A ↔ B) is added when a successful transfer happens between A and B.

    add_vertex        — O(n) to check for duplicates
    add_edge          — O(n) to find vertices and check for duplicate edges
    get_neighbours    — O(n) traversal of the adjacency list
    display           — O(V + E)
    """

    def __init__(self):
        self.vertex_head = None   # Head of the vertex linked list
        self.vertex_count = 0

    # ── Add vertex ──────────────────────────────────────────────────────────

    def add_vertex(self, account_number):
        """
        Add an account as a vertex, if it does not already exist.
        """
        # Check if already present
        if self._find_vertex(account_number) is not None:
            return

        new_vertex = GraphVertex(account_number)

        if self.vertex_head is None:
            self.vertex_head = new_vertex
        else:
            # Append at end of vertex list
            current = self.vertex_head
            while current.next_vertex is not None:
                current = current.next_vertex
            current.next_vertex = new_vertex

        self.vertex_count += 1

    # ── Add undirected edge ──────────────────────────────────────────────────

    def add_edge(self, acc_a, acc_b):
        """
        Add an undirected edge between acc_a and acc_b.
        Ensures both vertices exist and avoids duplicate edges.
        """
        # Make sure both vertices exist
        self.add_vertex(acc_a)
        self.add_vertex(acc_b)

        vertex_a = self._find_vertex(acc_a)
        vertex_b = self._find_vertex(acc_b)

        # Add b to a's list (if not already there)
        if not self._has_neighbour(vertex_a, acc_b):
            new_adj = AdjNode(acc_b)
            new_adj.next   = vertex_a.adj_head
            vertex_a.adj_head = new_adj

        # Add a to b's list (undirected — if not already there)
        if not self._has_neighbour(vertex_b, acc_a):
            new_adj = AdjNode(acc_a)
            new_adj.next   = vertex_b.adj_head
            vertex_b.adj_head = new_adj

    # ── Get neighbours ──────────────────────────────────────────────────────

    def get_neighbours(self, account_number):
        """
        Return a plain list of account numbers that share a transfer edge
        with the given account.
        """
        vertex = self._find_vertex(account_number)
        if vertex is None:
            return []

        neighbours = []
        current = vertex.adj_head
        while current is not None:
            neighbours.append(current.account_number)
            current = current.next
        return neighbours

    # ── Display all ─────────────────────────────────────────────────────────

    def display(self):
        """
        Return a list of (account_number, [neighbours]) tuples for every vertex.
        """
        result = []
        current_vertex = self.vertex_head
        while current_vertex is not None:
            neighbours = self.get_neighbours(current_vertex.account_number)
            result.append((current_vertex.account_number, neighbours))
            current_vertex = current_vertex.next_vertex
        return result

    def get_all_edges(self):
        """
        Return a list of (acc_a, acc_b) pairs without duplicates.
        Used for saving/loading graph state.
        """
        edges = []
        seen  = set()
        current_vertex = self.vertex_head
        while current_vertex is not None:
            a = current_vertex.account_number
            current_adj = current_vertex.adj_head
            while current_adj is not None:
                b = current_adj.account_number
                pair = (min(a, b), max(a, b))
                if pair not in seen:
                    seen.add(pair)
                    edges.append(pair)
                current_adj = current_adj.next
            current_vertex = current_vertex.next_vertex
        return edges

    # ── Private helpers ──────────────────────────────────────────────────────

    def _find_vertex(self, account_number):
        """Traverse the vertex list and return the matching GraphVertex or None."""
        current = self.vertex_head
        while current is not None:
            if current.account_number == account_number:
                return current
            current = current.next_vertex
        return None

    def _has_neighbour(self, vertex, account_number):
        """Check if a vertex already has a given neighbour in its adj list."""
        current = vertex.adj_head
        while current is not None:
            if current.account_number == account_number:
                return True
            current = current.next
        return False

    def is_empty(self):
        return self.vertex_head is None
