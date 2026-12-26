# gui.py
# Complete Tkinter GUI for the Digital Banking and Transaction Management System.
# Every screen is a separate method that clears the main content area and rebuilds it.

import tkinter as tk
from tkinter import ttk, messagebox


# ── Colour palette ───────────────────────────────────────────────────────────
BG_MAIN     = "#F0F4F8"   # Light grey-blue background
BG_SIDEBAR  = "#1A2E4A"   # Dark navy sidebar
BG_CARD     = "#FFFFFF"   # White cards
FG_SIDEBAR  = "#FFFFFF"   # White sidebar text
FG_HEADING  = "#1A2E4A"   # Dark navy headings
FG_BODY     = "#2D3748"   # Near-black body text
FG_MUTED    = "#718096"   # Grey muted text

COLOR_PRIMARY   = "#2B6CB0"   # Blue buttons
COLOR_SUCCESS   = "#276749"   # Dark green success
COLOR_ERROR     = "#C53030"   # Red error
COLOR_WARNING   = "#B7791F"   # Amber warning
COLOR_BTN_TEXT  = "#FFFFFF"

FONT_HEADING  = ("Segoe UI", 18, "bold")
FONT_SUBHEAD  = ("Segoe UI", 13, "bold")
FONT_BODY     = ("Segoe UI", 11)
FONT_SMALL    = ("Segoe UI", 10)
FONT_LABEL    = ("Segoe UI", 11, "bold")
FONT_BTN      = ("Segoe UI", 11, "bold")
FONT_MONO     = ("Consolas", 10)

SIDEBAR_BTN_ACTIVE = "#2B6CB0"
SIDEBAR_BTN_HOVER  = "#2A4A6B"


class BankingApp:
    """
    Main application window.
    Uses a sidebar for navigation and a main content frame that is
    cleared and rebuilt whenever the user switches screens.
    """

    def __init__(self, banking_system, load_status="ok"):
        self.bank = banking_system
        self.load_status = load_status

        # ── Root window ─────────────────────────────────────────────────────
        self.root = tk.Tk()
        self.root.title("Digital Banking & Transaction Management System")
        self.root.geometry("1200x720")
        self.root.minsize(900, 600)
        self.root.configure(bg=BG_MAIN)

        # Track which sidebar button is selected
        self.active_nav = None
        self.nav_buttons = {}

        self._build_layout()
        self.show_dashboard()

        # Show a one-time warning if data was corrupted on startup
        if self.load_status == "corrupted":
            messagebox.showwarning(
                "Data File Warning",
                "The banking data file was corrupted and could not be loaded.\n\n"
                "The application has started with an empty state.\n"
                "Your original file was not overwritten."
            )

        self.root.mainloop()

    # ════════════════════════════════════════════════════════════════════════
    # LAYOUT SKELETON
    # ════════════════════════════════════════════════════════════════════════

    def _build_layout(self):
        """Create the sidebar and the main content area."""
        # Sidebar
        self.sidebar = tk.Frame(self.root, bg=BG_SIDEBAR, width=220)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)
        self.sidebar.pack_propagate(False)

        # Brand area
        brand_frame = tk.Frame(self.sidebar, bg=BG_SIDEBAR, pady=20)
        brand_frame.pack(fill=tk.X)
        tk.Label(brand_frame, text="🏦", font=("Segoe UI", 28),
                 bg=BG_SIDEBAR, fg=FG_SIDEBAR).pack()
        tk.Label(brand_frame, text="DigiBank", font=("Segoe UI", 15, "bold"),
                 bg=BG_SIDEBAR, fg=FG_SIDEBAR).pack()
        tk.Label(brand_frame, text="DSA Banking System", font=FONT_SMALL,
                 bg=BG_SIDEBAR, fg="#A0AEC0").pack()

        tk.Frame(self.sidebar, bg="#2D4A6B", height=1).pack(fill=tk.X, pady=8)

        # Navigation items
        nav_items = [
            ("📊  Dashboard",          "dashboard",    self.show_dashboard),
            ("➕  Create Account",      "create",       self.show_create_account),
            ("🗂  Manage Accounts",     "manage",       self.show_manage_accounts),
            ("💰  Deposit",             "deposit",      self.show_deposit),
            ("💸  Withdrawal",          "withdrawal",   self.show_withdrawal),
            ("🔄  Transfer",            "transfer",     self.show_transfer),
            ("🔍  Balance Inquiry",     "balance",      self.show_balance_inquiry),
            ("📜  Transaction History", "history",      self.show_transaction_history),
            ("↩  Undo Transaction",    "undo",         self.show_undo),
            ("🎫  Service Queue",       "queue",        self.show_service_queue),
            ("📐  DSA Info",            "dsa",          self.show_dsa_info),
        ]

        for label, key, command in nav_items:
            btn = tk.Button(
                self.sidebar, text=label, anchor="w",
                font=FONT_SMALL, bg=BG_SIDEBAR, fg=FG_SIDEBAR,
                activebackground=SIDEBAR_BTN_ACTIVE, activeforeground=FG_SIDEBAR,
                relief=tk.FLAT, bd=0, padx=18, pady=10,
                cursor="hand2", command=lambda c=command, k=key: self._nav_click(c, k)
            )
            btn.pack(fill=tk.X)
            self.nav_buttons[key] = btn

        # Main content area (scrollable)
        content_outer = tk.Frame(self.root, bg=BG_MAIN)
        content_outer.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.canvas = tk.Canvas(content_outer, bg=BG_MAIN, highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(content_outer, orient="vertical",
                                       command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.content = tk.Frame(self.canvas, bg=BG_MAIN)
        self.canvas_window = self.canvas.create_window(
            (0, 0), window=self.content, anchor="nw")

        self.content.bind("<Configure>", self._on_frame_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

        # Status bar
        self.status_var = tk.StringVar(value="Ready.")
        status_bar = tk.Frame(self.root, bg="#E2E8F0", height=28)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        tk.Label(status_bar, textvariable=self.status_var,
                 font=FONT_SMALL, bg="#E2E8F0", fg=FG_BODY,
                 anchor="w", padx=12).pack(fill=tk.X)

    def _on_frame_configure(self, event):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas_configure(self, event):
        self.canvas.itemconfig(self.canvas_window, width=event.width)

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _nav_click(self, command, key):
        # Highlight the active sidebar button
        for k, btn in self.nav_buttons.items():
            btn.configure(bg=BG_SIDEBAR)
        self.nav_buttons[key].configure(bg=SIDEBAR_BTN_ACTIVE)
        self.active_nav = key
        command()

    def _clear_content(self):
        """Remove all widgets from the main content area."""
        for widget in self.content.winfo_children():
            widget.destroy()

    def _set_status(self, message, color=FG_BODY):
        self.status_var.set(message)

    # ── Reusable widget helpers ──────────────────────────────────────────────

    def _card(self, parent, padx=20, pady=20):
        """Return a white card frame."""
        frame = tk.Frame(parent, bg=BG_CARD, relief=tk.FLAT, bd=0,
                         padx=padx, pady=pady)
        frame.configure(highlightbackground="#CBD5E0", highlightthickness=1)
        return frame

    def _heading(self, parent, text):
        tk.Label(parent, text=text, font=FONT_HEADING,
                 bg=BG_MAIN, fg=FG_HEADING).pack(anchor="w", padx=24, pady=(20, 4))

    def _subheading(self, parent, text):
        tk.Label(parent, text=text, font=FONT_SUBHEAD,
                 bg=BG_CARD, fg=FG_HEADING).pack(anchor="w", pady=(0, 10))

    def _label_entry(self, parent, label_text, row, default=""):
        """Create a label and entry widget on a grid parent. Returns the Entry."""
        tk.Label(parent, text=label_text, font=FONT_LABEL,
                 bg=BG_CARD, fg=FG_BODY).grid(row=row, column=0, sticky="e",
                                               padx=(0, 12), pady=6)
        entry = tk.Entry(parent, font=FONT_BODY, width=30,
                         relief=tk.FLAT, bd=1,
                         highlightbackground="#CBD5E0", highlightthickness=1,
                         highlightcolor=COLOR_PRIMARY)
        entry.grid(row=row, column=1, sticky="w", pady=6)
        if default:
            entry.insert(0, default)
        return entry

    def _btn(self, parent, text, command, color=COLOR_PRIMARY, width=18):
        return tk.Button(
            parent, text=text, command=command,
            font=FONT_BTN, bg=color, fg=COLOR_BTN_TEXT,
            relief=tk.FLAT, padx=12, pady=7, width=width,
            cursor="hand2",
            activebackground="#1E4E8C", activeforeground=COLOR_BTN_TEXT
        )

    def _result_label(self, parent, text="", color=FG_BODY):
        lbl = tk.Label(parent, text=text, font=FONT_BODY,
                       bg=BG_CARD, fg=color, wraplength=600, justify="left")
        lbl.pack(anchor="w", pady=4)
        return lbl

    def _make_table(self, parent, columns, data, col_widths=None):
        """Build a ttk Treeview table."""
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Custom.Treeview",
                        background=BG_CARD, foreground=FG_BODY,
                        rowheight=28, fieldbackground=BG_CARD,
                        font=FONT_SMALL)
        style.configure("Custom.Treeview.Heading",
                        background=COLOR_PRIMARY, foreground="white",
                        font=FONT_LABEL, relief="flat")
        style.map("Custom.Treeview",
                  background=[("selected", "#BEE3F8")])

        frame = tk.Frame(parent, bg=BG_CARD)
        frame.pack(fill=tk.BOTH, expand=True, pady=8)

        scrollbar = ttk.Scrollbar(frame, orient="vertical")
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        tree = ttk.Treeview(frame, columns=columns, show="headings",
                            style="Custom.Treeview",
                            yscrollcommand=scrollbar.set)
        scrollbar.configure(command=tree.yview)

        for i, col in enumerate(columns):
            w = col_widths[i] if col_widths and i < len(col_widths) else 120
            tree.heading(col, text=col)
            tree.column(col, width=w, anchor="center")

        for row in data:
            tree.insert("", tk.END, values=row)

        tree.pack(fill=tk.BOTH, expand=True)
        return tree

    # ════════════════════════════════════════════════════════════════════════
    # SCREEN: DASHBOARD
    # ════════════════════════════════════════════════════════════════════════

    def show_dashboard(self):
        self._clear_content()
        self._heading(self.content, "📊  Dashboard")

        stats = self.bank.get_dashboard_stats()

        # ── KPI tiles row ───────────────────────────────────────────────────
        tile_frame = tk.Frame(self.content, bg=BG_MAIN)
        tile_frame.pack(fill=tk.X, padx=24, pady=8)

        kpi_data = [
            ("Total Accounts",        str(stats["total_accounts"]),       "#2B6CB0"),
            ("Active Accounts",       str(stats["active_accounts"]),      "#276749"),
            ("Closed Accounts",       str(stats["closed_accounts"]),      "#744210"),
            ("Active Balance (PKR)",  f"{stats['total_active_balance']:,.2f}", "#553C9A"),
            ("Successful Txns",       str(stats["total_transactions"]),   "#2C5282"),
        ]

        for title, value, accent in kpi_data:
            tile = tk.Frame(tile_frame, bg=BG_CARD, padx=16, pady=14,
                            highlightbackground="#CBD5E0", highlightthickness=1)
            tile.pack(side=tk.LEFT, expand=True, fill=tk.BOTH, padx=6)
            tk.Label(tile, text=value, font=("Segoe UI", 20, "bold"),
                     bg=BG_CARD, fg=accent).pack()
            tk.Label(tile, text=title, font=FONT_SMALL,
                     bg=BG_CARD, fg=FG_MUTED).pack()

        # ── Recent transactions table ────────────────────────────────────────
        card = self._card(self.content)
        card.pack(fill=tk.X, padx=24, pady=12)
        self._subheading(card, "Recent Transactions")

        cols   = ("Txn ID", "Type", "From", "To", "Amount", "Status")
        widths = [90, 110, 90, 90, 100, 90]
        rows   = []
        for t in stats["recent_transactions"]:
            dest = str(t.dest_account) if t.dest_account else "—"
            rows.append((
                t.transaction_id,
                t.trans_type,
                str(t.source_account),
                dest,
                f"{t.amount:,.2f}",
                t.status + (" [R]" if t.reversed else "")
            ))

        if rows:
            self._make_table(card, cols, rows, widths)
        else:
            tk.Label(card, text="No transactions yet.", font=FONT_BODY,
                     bg=BG_CARD, fg=FG_MUTED).pack(anchor="w", pady=4)

        self._set_status("Dashboard loaded.")

    # ════════════════════════════════════════════════════════════════════════
    # SCREEN: CREATE ACCOUNT
    # ════════════════════════════════════════════════════════════════════════

    def show_create_account(self):
        self._clear_content()
        self._heading(self.content, "➕  Create New Account")

        card = self._card(self.content)
        card.pack(padx=24, pady=12, anchor="nw")

        form = tk.Frame(card, bg=BG_CARD)
        form.pack(anchor="w")

        name_entry  = self._label_entry(form, "Customer Name:",  0)
        cnic_entry  = self._label_entry(form, "CNIC:",           1, "12345-1234567-1")
        
        # Account type dropdown
        tk.Label(form, text="Account Type:", font=FONT_LABEL,
                 bg=BG_CARD, fg=FG_BODY).grid(row=2, column=0, sticky="e",
                                               padx=(0, 12), pady=6)
        acc_type_var = tk.StringVar(value="Savings")
        type_menu = ttk.Combobox(form, textvariable=acc_type_var,
                                 values=["Savings", "Current"],
                                 font=FONT_BODY, state="readonly", width=28)
        type_menu.grid(row=2, column=1, sticky="w", pady=6)

        deposit_entry = self._label_entry(form, "Initial Deposit (PKR):", 3, "0")

        result_lbl = self._result_label(card)

        def do_create():
            ok, acc_num, msg = self.bank.create_account(
                name_entry.get(),
                cnic_entry.get(),
                acc_type_var.get(),
                deposit_entry.get()
            )
            if ok:
                result_lbl.configure(
                    text=f"✅  {msg}  |  Account Number: {acc_num}",
                    fg=COLOR_SUCCESS)
                name_entry.delete(0, tk.END)
                cnic_entry.delete(0, tk.END)
                cnic_entry.insert(0, "12345-1234567-1")
                deposit_entry.delete(0, tk.END)
                deposit_entry.insert(0, "0")
                self._set_status(f"Account {acc_num} created.")
            else:
                result_lbl.configure(text=f"❌  {msg}", fg=COLOR_ERROR)
                self._set_status("Account creation failed.")

        def do_clear():
            name_entry.delete(0, tk.END)
            cnic_entry.delete(0, tk.END)
            cnic_entry.insert(0, "12345-1234567-1")
            deposit_entry.delete(0, tk.END)
            deposit_entry.insert(0, "0")
            result_lbl.configure(text="")

        btn_frame = tk.Frame(card, bg=BG_CARD)
        btn_frame.pack(anchor="w", pady=10)
        self._btn(btn_frame, "Create Account", do_create).pack(side=tk.LEFT, padx=(0, 10))
        self._btn(btn_frame, "Clear Form", do_clear,
                  color="#718096", width=14).pack(side=tk.LEFT)

    # ════════════════════════════════════════════════════════════════════════
    # SCREEN: MANAGE ACCOUNTS
    # ════════════════════════════════════════════════════════════════════════

    def show_manage_accounts(self):
        self._clear_content()
        self._heading(self.content, "🗂  Manage Accounts")

        # ── Filter row ───────────────────────────────────────────────────────
        filter_card = self._card(self.content, padx=16, pady=10)
        filter_card.pack(fill=tk.X, padx=24, pady=8)
        filter_row = tk.Frame(filter_card, bg=BG_CARD)
        filter_row.pack(fill=tk.X)

        tk.Label(filter_row, text="Filter:", font=FONT_LABEL,
                 bg=BG_CARD, fg=FG_BODY).pack(side=tk.LEFT, padx=(0, 8))
        filter_var = tk.StringVar(value="All")
        for opt in ("All", "Active", "Closed"):
            tk.Radiobutton(filter_row, text=opt, variable=filter_var, value=opt,
                           font=FONT_BODY, bg=BG_CARD, fg=FG_BODY,
                           activebackground=BG_CARD,
                           command=lambda: refresh_table()).pack(side=tk.LEFT, padx=6)

        tk.Label(filter_row, text="   Search by #:", font=FONT_LABEL,
                 bg=BG_CARD, fg=FG_BODY).pack(side=tk.LEFT, padx=(16, 4))
        search_var = tk.StringVar()
        search_entry = tk.Entry(filter_row, textvariable=search_var,
                                font=FONT_BODY, width=14,
                                relief=tk.FLAT, bd=1,
                                highlightbackground="#CBD5E0", highlightthickness=1)
        search_entry.pack(side=tk.LEFT)
        self._btn(filter_row, "Search", lambda: refresh_table(),
                  width=8).pack(side=tk.LEFT, padx=8)

        # ── Accounts table ───────────────────────────────────────────────────
        table_card = self._card(self.content)
        table_card.pack(fill=tk.X, padx=24, pady=4)

        cols   = ("Acc #", "Name", "CNIC", "Type", "Balance (PKR)", "Status")
        widths = [80, 170, 150, 90, 130, 90]
        tree_holder = [None]

        def refresh_table():
            # Destroy all children of table_card and rebuild cleanly
            for w in table_card.winfo_children():
                w.destroy()
            self._subheading(table_card, "Account Records")

            filt    = filter_var.get()
            search  = search_var.get().strip()

            if filt == "All":
                accounts = self.bank.get_all_accounts()
            elif filt == "Active":
                accounts = self.bank.get_active_accounts()
            else:
                accounts = self.bank.get_closed_accounts()

            if search:
                try:
                    snum = int(search)
                    accounts = [a for a in accounts if a.account_number == snum]
                except ValueError:
                    accounts = [a for a in accounts
                                if search.lower() in a.customer_name.lower()]

            rows = []
            for a in accounts:
                rows.append((
                    a.account_number,
                    a.customer_name,
                    a.cnic,
                    a.account_type,
                    f"{a.balance:,.2f}",
                    a.status
                ))

            tree = self._make_table(table_card, cols, rows, widths)
            tree_holder[0] = tree

        refresh_table()

        # ── Action buttons ───────────────────────────────────────────────────
        action_card = self._card(self.content, padx=16, pady=12)
        action_card.pack(fill=tk.X, padx=24, pady=4)
        tk.Label(action_card, text="Selected Account Actions",
                 font=FONT_LABEL, bg=BG_CARD, fg=FG_BODY).pack(anchor="w", pady=(0, 8))

        acc_num_var = tk.StringVar()
        row_frame = tk.Frame(action_card, bg=BG_CARD)
        row_frame.pack(anchor="w")
        tk.Label(row_frame, text="Account Number:", font=FONT_LABEL,
                 bg=BG_CARD, fg=FG_BODY).pack(side=tk.LEFT, padx=(0, 8))
        acc_entry = tk.Entry(row_frame, textvariable=acc_num_var, font=FONT_BODY,
                             width=14, relief=tk.FLAT, bd=1,
                             highlightbackground="#CBD5E0", highlightthickness=1)
        acc_entry.pack(side=tk.LEFT)

        result_lbl = self._result_label(action_card)

        def view_details():
            acc = self.bank.search_account(acc_num_var.get())
            if acc is None:
                result_lbl.configure(
                    text="❌  Account not found.", fg=COLOR_ERROR)
                return
            info = (
                f"Account #: {acc.account_number}\n"
                f"Name: {acc.customer_name}\n"
                f"CNIC: {acc.cnic}\n"
                f"Type: {acc.account_type}\n"
                f"Balance: PKR {acc.balance:,.2f}\n"
                f"Status: {acc.status}"
            )
            messagebox.showinfo("Account Details", info)

        def show_update_dialog():
            acc = self.bank.search_account(acc_num_var.get())
            if acc is None:
                result_lbl.configure(
                    text="❌  Account not found.", fg=COLOR_ERROR)
                return

            dlg = tk.Toplevel(self.root)
            dlg.title(f"Update Account {acc.account_number}")
            dlg.geometry("400x220")
            dlg.resizable(False, False)
            dlg.configure(bg=BG_CARD)
            dlg.grab_set()

            frm = tk.Frame(dlg, bg=BG_CARD, padx=20, pady=20)
            frm.pack(fill=tk.BOTH, expand=True)

            tk.Label(frm, text=f"Updating Account #{acc.account_number}",
                     font=FONT_SUBHEAD, bg=BG_CARD, fg=FG_HEADING).pack(anchor="w",
                                                                          pady=(0, 10))

            inner = tk.Frame(frm, bg=BG_CARD)
            inner.pack(anchor="w")

            tk.Label(inner, text="New Name:", font=FONT_LABEL,
                     bg=BG_CARD, fg=FG_BODY).grid(row=0, column=0, sticky="e",
                                                   padx=(0, 10), pady=6)
            new_name = tk.Entry(inner, font=FONT_BODY, width=26,
                                relief=tk.FLAT, bd=1,
                                highlightbackground="#CBD5E0", highlightthickness=1)
            new_name.insert(0, acc.customer_name)
            new_name.grid(row=0, column=1, sticky="w")

            tk.Label(inner, text="New CNIC:", font=FONT_LABEL,
                     bg=BG_CARD, fg=FG_BODY).grid(row=1, column=0, sticky="e",
                                                   padx=(0, 10), pady=6)
            new_cnic = tk.Entry(inner, font=FONT_BODY, width=26,
                                relief=tk.FLAT, bd=1,
                                highlightbackground="#CBD5E0", highlightthickness=1)
            new_cnic.insert(0, acc.cnic)
            new_cnic.grid(row=1, column=1, sticky="w")

            msg_lbl = tk.Label(frm, text="", font=FONT_SMALL, bg=BG_CARD)
            msg_lbl.pack(anchor="w", pady=4)

            def do_update():
                ok, msg = self.bank.update_account(
                    acc.account_number, new_name.get(), new_cnic.get())
                if ok:
                    msg_lbl.configure(text=f"✅  {msg}", fg=COLOR_SUCCESS)
                    result_lbl.configure(text=f"✅  {msg}", fg=COLOR_SUCCESS)
                    refresh_table()
                    self.root.after(1000, dlg.destroy)
                else:
                    msg_lbl.configure(text=f"❌  {msg}", fg=COLOR_ERROR)

            self._btn(frm, "Save Changes", do_update, width=16).pack(anchor="w", pady=6)

        def close_account():
            acc_num = acc_num_var.get().strip()
            if not acc_num:
                result_lbl.configure(text="❌  Enter an account number.", fg=COLOR_ERROR)
                return
            confirm = messagebox.askyesno(
                "Close Account",
                f"Are you sure you want to close account {acc_num}?\n"
                "Balance must be zero."
            )
            if not confirm:
                return
            ok, msg = self.bank.close_account(acc_num)
            if ok:
                result_lbl.configure(text=f"✅  {msg}", fg=COLOR_SUCCESS)
                refresh_table()
                self._set_status(msg)
            else:
                result_lbl.configure(text=f"❌  {msg}", fg=COLOR_ERROR)

        btn_row = tk.Frame(action_card, bg=BG_CARD)
        btn_row.pack(anchor="w", pady=8)
        self._btn(btn_row, "View Details",    view_details,       width=14).pack(side=tk.LEFT, padx=(0, 8))
        self._btn(btn_row, "Update Info",     show_update_dialog, width=14).pack(side=tk.LEFT, padx=(0, 8))
        self._btn(btn_row, "Close Account",   close_account,
                  color=COLOR_ERROR, width=14).pack(side=tk.LEFT)

    # ════════════════════════════════════════════════════════════════════════
    # SCREEN: DEPOSIT
    # ════════════════════════════════════════════════════════════════════════

    def show_deposit(self):
        self._clear_content()
        self._heading(self.content, "💰  Deposit")

        card = self._card(self.content)
        card.pack(padx=24, pady=12, anchor="nw")

        form = tk.Frame(card, bg=BG_CARD)
        form.pack(anchor="w")

        acc_entry = self._label_entry(form, "Account Number:", 0)
        amt_entry = self._label_entry(form, "Amount (PKR):",   1)

        info_card = tk.Frame(card, bg="#EBF8FF", padx=14, pady=12,
                             highlightbackground="#90CDF4", highlightthickness=1)
        info_lbl  = tk.Label(info_card, text="", font=FONT_BODY,
                             bg="#EBF8FF", fg=FG_BODY, justify="left")
        result_lbl = self._result_label(card)

        def do_deposit():
            ok, txn, prev_bal, new_bal, msg = self.bank.deposit(
                acc_entry.get(), amt_entry.get())

            if ok:
                info_card.pack(anchor="w", pady=8, fill=tk.X)
                info_lbl.configure(
                    text=(
                        f"Transaction ID : {txn.transaction_id}\n"
                        f"Account        : {txn.source_account}\n"
                        f"Previous Bal   : PKR {prev_bal:,.2f}\n"
                        f"Deposit Amount : PKR {txn.amount:,.2f}\n"
                        f"New Balance    : PKR {new_bal:,.2f}"
                    )
                )
                info_lbl.pack()
                result_lbl.configure(text=f"✅  {msg}", fg=COLOR_SUCCESS)
                amt_entry.delete(0, tk.END)
                self._set_status(f"Deposit {txn.transaction_id} successful.")
            else:
                info_card.pack_forget()
                result_lbl.configure(text=f"❌  {msg}", fg=COLOR_ERROR)
                self._set_status("Deposit failed.")

        self._btn(card, "Deposit", do_deposit).pack(anchor="w", pady=10)

    # ════════════════════════════════════════════════════════════════════════
    # SCREEN: WITHDRAWAL
    # ════════════════════════════════════════════════════════════════════════

    def show_withdrawal(self):
        self._clear_content()
        self._heading(self.content, "💸  Withdrawal")

        card = self._card(self.content)
        card.pack(padx=24, pady=12, anchor="nw")

        form = tk.Frame(card, bg=BG_CARD)
        form.pack(anchor="w")

        acc_entry = self._label_entry(form, "Account Number:", 0)
        amt_entry = self._label_entry(form, "Amount (PKR):",   1)

        info_card = tk.Frame(card, bg="#FFF5F5", padx=14, pady=12,
                             highlightbackground="#FEB2B2", highlightthickness=1)
        info_lbl  = tk.Label(info_card, text="", font=FONT_BODY,
                             bg="#FFF5F5", fg=FG_BODY, justify="left")
        result_lbl = self._result_label(card)

        def do_withdraw():
            ok, txn, prev_bal, new_bal, msg = self.bank.withdraw(
                acc_entry.get(), amt_entry.get())

            if ok:
                info_card.pack(anchor="w", pady=8, fill=tk.X)
                info_lbl.configure(
                    text=(
                        f"Transaction ID    : {txn.transaction_id}\n"
                        f"Account           : {txn.source_account}\n"
                        f"Previous Balance  : PKR {prev_bal:,.2f}\n"
                        f"Withdrawn Amount  : PKR {txn.amount:,.2f}\n"
                        f"New Balance       : PKR {new_bal:,.2f}"
                    )
                )
                info_lbl.pack()
                result_lbl.configure(text=f"✅  {msg}", fg=COLOR_SUCCESS)
                amt_entry.delete(0, tk.END)
                self._set_status(f"Withdrawal {txn.transaction_id} successful.")
            else:
                info_card.pack_forget()
                result_lbl.configure(text=f"❌  {msg}", fg=COLOR_ERROR)
                self._set_status("Withdrawal failed.")

        self._btn(card, "Withdraw", do_withdraw).pack(anchor="w", pady=10)

    # ════════════════════════════════════════════════════════════════════════
    # SCREEN: TRANSFER
    # ════════════════════════════════════════════════════════════════════════

    def show_transfer(self):
        self._clear_content()
        self._heading(self.content, "🔄  Money Transfer")

        card = self._card(self.content)
        card.pack(padx=24, pady=12, anchor="nw")

        form = tk.Frame(card, bg=BG_CARD)
        form.pack(anchor="w")

        sender_entry   = self._label_entry(form, "Sender Account #:",   0)
        receiver_entry = self._label_entry(form, "Receiver Account #:", 1)
        amt_entry      = self._label_entry(form, "Amount (PKR):",       2)

        info_card = tk.Frame(card, bg="#F0FFF4", padx=14, pady=12,
                             highlightbackground="#9AE6B4", highlightthickness=1)
        info_lbl  = tk.Label(info_card, text="", font=FONT_BODY,
                             bg="#F0FFF4", fg=FG_BODY, justify="left")
        result_lbl = self._result_label(card)

        def do_transfer():
            result = self.bank.transfer(
                sender_entry.get(), receiver_entry.get(), amt_entry.get())
            ok       = result[0]
            txn      = result[1]
            s_prev   = result[2]
            s_new    = result[3]
            r_prev   = result[4]
            r_new    = result[5]
            msg      = result[6]

            if ok:
                info_card.pack(anchor="w", pady=8, fill=tk.X)
                info_lbl.configure(
                    text=(
                        f"Transaction ID       : {txn.transaction_id}\n"
                        f"Sender Account       : {txn.source_account}\n"
                        f"  Prev Balance       : PKR {s_prev:,.2f}\n"
                        f"  New Balance        : PKR {s_new:,.2f}\n"
                        f"Receiver Account     : {txn.dest_account}\n"
                        f"  Prev Balance       : PKR {r_prev:,.2f}\n"
                        f"  New Balance        : PKR {r_new:,.2f}\n"
                        f"Amount Transferred   : PKR {txn.amount:,.2f}"
                    )
                )
                info_lbl.pack()
                result_lbl.configure(text=f"✅  {msg}", fg=COLOR_SUCCESS)
                amt_entry.delete(0, tk.END)
                self._set_status(f"Transfer {txn.transaction_id} successful.")
            else:
                info_card.pack_forget()
                result_lbl.configure(text=f"❌  {msg}", fg=COLOR_ERROR)
                self._set_status("Transfer failed.")

        self._btn(card, "Transfer", do_transfer).pack(anchor="w", pady=10)

    # ════════════════════════════════════════════════════════════════════════
    # SCREEN: BALANCE INQUIRY
    # ════════════════════════════════════════════════════════════════════════

    def show_balance_inquiry(self):
        self._clear_content()
        self._heading(self.content, "🔍  Balance Inquiry")

        card = self._card(self.content)
        card.pack(padx=24, pady=12, anchor="nw")

        form = tk.Frame(card, bg=BG_CARD)
        form.pack(anchor="w")

        acc_entry = self._label_entry(form, "Account Number:", 0)

        # Result display area
        info_card = tk.Frame(card, bg="#EBF8FF", padx=14, pady=12,
                             highlightbackground="#90CDF4", highlightthickness=1)
        info_lbl  = tk.Label(info_card, text="", font=FONT_BODY,
                             bg="#EBF8FF", fg=FG_BODY, justify="left")
        result_lbl = self._result_label(card)

        def do_inquiry():
            acc = self.bank.search_account(acc_entry.get())
            if acc is None:
                info_card.pack_forget()
                result_lbl.configure(text="❌  Account not found.", fg=COLOR_ERROR)
                self._set_status("Account not found.")
                return

            info_card.pack(anchor="w", pady=8, fill=tk.X)
            info_lbl.configure(
                text=(
                    f"Account Number  : {acc.account_number}\n"
                    f"Customer Name   : {acc.customer_name}\n"
                    f"Account Type    : {acc.account_type}\n"
                    f"Status          : {acc.status}\n"
                    f"Current Balance : PKR {acc.balance:,.2f}"
                )
            )
            info_lbl.pack()
            result_lbl.configure(
                text=f"✅  Balance retrieved. No transaction recorded.",
                fg=COLOR_SUCCESS)
            self._set_status(
                f"Balance inquiry: Account {acc.account_number} — PKR {acc.balance:,.2f}")

        self._btn(card, "Check Balance", do_inquiry).pack(anchor="w", pady=10)

    # ════════════════════════════════════════════════════════════════════════
    # SCREEN: TRANSACTION HISTORY
    # ════════════════════════════════════════════════════════════════════════

    def show_transaction_history(self):
        self._clear_content()
        self._heading(self.content, "📜  Transaction History")

        filter_card = self._card(self.content, padx=16, pady=10)
        filter_card.pack(fill=tk.X, padx=24, pady=8)

        row = tk.Frame(filter_card, bg=BG_CARD)
        row.pack(fill=tk.X)
        tk.Label(row, text="Filter by Account #:", font=FONT_LABEL,
                 bg=BG_CARD, fg=FG_BODY).pack(side=tk.LEFT, padx=(0, 8))
        filter_var = tk.StringVar()
        tk.Entry(row, textvariable=filter_var, font=FONT_BODY, width=14,
                 relief=tk.FLAT, bd=1,
                 highlightbackground="#CBD5E0", highlightthickness=1).pack(side=tk.LEFT)
        self._btn(row, "Filter", lambda: refresh(), width=8).pack(side=tk.LEFT, padx=8)
        self._btn(row, "Show All", lambda: (filter_var.set(""), refresh()),
                  color="#718096", width=10).pack(side=tk.LEFT)

        table_card = self._card(self.content)
        table_card.pack(fill=tk.X, padx=24, pady=4)

        cols   = ("Txn ID", "Type", "From Acc", "To Acc", "Amount (PKR)", "Seq #", "Status")
        widths = [90, 110, 90, 90, 120, 60, 110]

        def refresh():
            for w in table_card.winfo_children():
                w.destroy()

            filt = filter_var.get().strip()
            if filt:
                try:
                    txns = self.bank.get_account_transactions(int(filt))
                except ValueError:
                    txns = []
            else:
                txns = self.bank.get_all_transactions()

            rows = []
            for t in reversed(txns):
                dest   = str(t.dest_account) if t.dest_account else "—"
                status = t.status + (" [R]" if t.reversed else "")
                rows.append((
                    t.transaction_id,
                    t.trans_type,
                    str(t.source_account),
                    dest,
                    f"{t.amount:,.2f}",
                    t.sequence_number,
                    status
                ))

            if rows:
                self._make_table(table_card, cols, rows, widths)
            else:
                tk.Label(table_card, text="No transactions found.", font=FONT_BODY,
                         bg=BG_CARD, fg=FG_MUTED, pady=12).pack()

        refresh()

    # ════════════════════════════════════════════════════════════════════════
    # SCREEN: UNDO TRANSACTION
    # ════════════════════════════════════════════════════════════════════════

    def show_undo(self):
        self._clear_content()
        self._heading(self.content, "↩  Undo Last Transaction")

        card = self._card(self.content)
        card.pack(padx=24, pady=12, anchor="nw", fill=tk.X)

        self._subheading(card, "Most Recent Reversible Transaction")

        txn = self.bank.peek_undo()

        if txn is None:
            tk.Label(card, text="⚠  No reversible transactions on the stack.",
                     font=FONT_BODY, bg=BG_CARD, fg=COLOR_WARNING).pack(anchor="w", pady=8)
            return

        # Display the transaction details
        info_frame = tk.Frame(card, bg="#FFFFF0", padx=14, pady=12,
                              highlightbackground="#F6E05E", highlightthickness=1)
        info_frame.pack(anchor="w", fill=tk.X, pady=8)

        dest = str(txn.dest_account) if txn.dest_account else "N/A"
        tk.Label(info_frame,
                 text=(
                     f"Transaction ID  : {txn.transaction_id}\n"
                     f"Type            : {txn.trans_type}\n"
                     f"Source Account  : {txn.source_account}\n"
                     f"Destination     : {dest}\n"
                     f"Amount          : PKR {txn.amount:,.2f}\n"
                     f"Status          : {txn.status}"
                 ),
                 font=FONT_BODY, bg="#FFFFF0", fg=FG_BODY,
                 justify="left").pack(anchor="w")

        result_lbl = self._result_label(card)

        def do_undo():
            confirm = messagebox.askyesno(
                "Confirm Reversal",
                f"Reverse transaction {txn.transaction_id}?\n"
                f"Type: {txn.trans_type}  |  Amount: PKR {txn.amount:,.2f}\n\n"
                "This cannot be undone again."
            )
            if not confirm:
                return

            ok, rev_txn, msg = self.bank.undo_last_transaction()
            if ok:
                result_lbl.configure(text=f"✅  {msg}", fg=COLOR_SUCCESS)
                self._set_status(msg)
                # Refresh the undo screen immediately after reversal
                self.show_undo()
            else:
                result_lbl.configure(text=f"❌  {msg}", fg=COLOR_ERROR)
                self._set_status("Reversal failed.")

        self._btn(card, "Reverse This Transaction", do_undo,
                  color=COLOR_ERROR, width=26).pack(anchor="w", pady=8)

        # Show current stack contents
        stack_card = self._card(self.content)
        stack_card.pack(fill=tk.X, padx=24, pady=4)
        self._subheading(stack_card, "Undo Stack (top = most recent)")

        stack_items = self.bank.undo_stack.display()
        if stack_items:
            cols   = ("Position", "Txn ID", "Type", "Account", "Amount (PKR)", "Status")
            widths = [80, 90, 110, 90, 120, 90]
            rows   = []
            for i, t in enumerate(stack_items):
                label = "⬅ TOP" if i == 0 else str(i + 1)
                rows.append((
                    label,
                    t.transaction_id,
                    t.trans_type,
                    str(t.source_account),
                    f"{t.amount:,.2f}",
                    t.status
                ))
            self._make_table(stack_card, cols, rows, widths)
        else:
            tk.Label(stack_card, text="Stack is empty.", font=FONT_BODY,
                     bg=BG_CARD, fg=FG_MUTED, pady=8).pack()

    # ════════════════════════════════════════════════════════════════════════
    # SCREEN: SERVICE QUEUE
    # ════════════════════════════════════════════════════════════════════════

    def show_service_queue(self):
        self._clear_content()
        self._heading(self.content, "🎫  Customer Service Token Queue")

        # Token generation card
        gen_card = self._card(self.content)
        gen_card.pack(padx=24, pady=12, anchor="nw", fill=tk.X)
        self._subheading(gen_card, "Generate Service Token")

        form = tk.Frame(gen_card, bg=BG_CARD)
        form.pack(anchor="w")

        acc_entry     = self._label_entry(form, "Account Number:",  0)
        purpose_entry = self._label_entry(form, "Service Purpose:", 1)

        result_lbl = self._result_label(gen_card)

        def do_generate():
            ok, token_num, msg = self.bank.generate_token(
                acc_entry.get(), purpose_entry.get())
            if ok:
                result_lbl.configure(
                    text=f"✅  Token {token_num} issued.  |  {msg}",
                    fg=COLOR_SUCCESS)
                purpose_entry.delete(0, tk.END)
                self._set_status(f"Token {token_num} generated.")
                refresh_queue()
            else:
                result_lbl.configure(text=f"❌  {msg}", fg=COLOR_ERROR)

        self._btn(gen_card, "Generate Token", do_generate).pack(anchor="w", pady=8)

        # ── Queue display card ───────────────────────────────────────────────
        queue_card = self._card(self.content)
        queue_card.pack(fill=tk.X, padx=24, pady=4)

        # Fixed header area that never gets destroyed during refresh
        queue_header = tk.Frame(queue_card, bg=BG_CARD)
        queue_header.pack(fill=tk.X)

        self._subheading(queue_header, "Current Waiting Queue (FIFO Order)")

        serve_result = tk.Label(queue_header, text="", font=FONT_BODY,
                                bg=BG_CARD, fg=FG_BODY, wraplength=600, justify="left")
        serve_result.pack(anchor="w", pady=2)

        self._btn(queue_header, "Serve Next Customer ▶",
                  lambda: do_serve(),
                  color=COLOR_SUCCESS, width=22).pack(anchor="w", pady=(0, 8))

        # Scrollable table area — the only part we destroy on refresh
        queue_table_area = tk.Frame(queue_card, bg=BG_CARD)
        queue_table_area.pack(fill=tk.X)

        def do_serve():
            ok, served, msg = self.bank.serve_next_customer()
            if ok:
                serve_result.configure(text=f"✅  {msg}", fg=COLOR_SUCCESS)
                self._set_status(msg)
            else:
                serve_result.configure(text=f"⚠  {msg}", fg=COLOR_WARNING)
            refresh_queue()

        def refresh_queue():
            # Only destroy the table area, not the fixed header
            for w in queue_table_area.winfo_children():
                w.destroy()

            queue_items = self.bank.get_queue_display()
            if queue_items:
                cols   = ("Position", "Token #", "Acc #", "Name", "Service Purpose")
                widths = [80, 90, 90, 160, 220]
                rows   = []
                for i, item in enumerate(queue_items):
                    label = "→ FRONT" if i == 0 else f"  {i + 1}"
                    rows.append((
                        label,
                        item["token_number"],
                        item["account_number"],
                        item["customer_name"],
                        item["service_purpose"]
                    ))
                self._make_table(queue_table_area, cols, rows, widths)
            else:
                tk.Label(queue_table_area, text="Queue is empty.", font=FONT_BODY,
                         bg=BG_CARD, fg=FG_MUTED, pady=8).pack()

        refresh_queue()

    # ════════════════════════════════════════════════════════════════════════
    # SCREEN: DSA INFORMATION
    # ════════════════════════════════════════════════════════════════════════

    def show_dsa_info(self):
        self._clear_content()
        self._heading(self.content, "📐  Data Structures Used in This Application")

        sections = [
            (
                "🔗  Linked List — Account Records Storage",
                "File: linked_list.py  |  Classes: Node, LinkedList",
                (
                    "A singly-linked list is the PRIMARY storage for all account records.\n\n"
                    "HOW IT WORKS:\n"
                    "  Each Node holds one Account object and a 'next' pointer.\n"
                    "  The LinkedList keeps a 'head' (first node) and 'tail' (last node).\n\n"
                    "  Node Structure:\n"
                    "    [ Account Data | next → ] → [ Account Data | next → ] → None\n\n"
                    "OPERATIONS:\n"
                    "  insert  — O(1)  : new node added at the tail.\n"
                    "  search  — O(n)  : must walk every node until found.\n"
                    "  delete  — O(n)  : walk to find, then bypass the node.\n"
                    "  display — O(n)  : walk entire list.\n\n"
                    "ACTUAL USE IN THIS APP:\n"
                    "  Every created account is stored here.\n"
                    "  display_all(), display_active(), display_closed() read from here."
                )
            ),
            (
                "🌳  Binary Search Tree — Fast Account Searching",
                "File: bst.py  |  Classes: TreeNode, BST",
                (
                    "A BST provides faster average search than the linked list.\n\n"
                    "HOW IT WORKS:\n"
                    "  Each TreeNode has: account, left child, right child.\n"
                    "  Left child has a smaller account number.\n"
                    "  Right child has a larger account number.\n\n"
                    "  Example (accounts 100003 at root):\n"
                    "              100003\n"
                    "             /      \\\n"
                    "         100001    100005\n"
                    "              \\    /\n"
                    "          100002  100004\n\n"
                    "OPERATIONS:\n"
                    "  insert    — O(log n) avg, O(n) worst (sorted input)\n"
                    "  search    — O(log n) avg, O(n) worst\n"
                    "  delete    — O(log n) avg (3 cases handled)\n"
                    "  in-order  — O(n) — visits all nodes sorted\n\n"
                    "ACTUAL USE IN THIS APP:\n"
                    "  Every search_account() call uses the BST.\n"
                    "  Deposits, withdrawals, transfers all call search_account() first."
                )
            ),
            (
                "📋  Queue — Customer Service Token System",
                "File: queue_ds.py  |  Classes: QueueNode, Queue",
                (
                    "A FIFO (First In, First Out) queue for the token system.\n\n"
                    "HOW IT WORKS:\n"
                    "  QueueNode: [ token_data | next → ]\n"
                    "  Queue keeps two pointers:\n"
                    "    front → the customer served next (dequeue from here)\n"
                    "    rear  → the last customer who joined (enqueue here)\n\n"
                    "  Timeline: T001 joins → T002 joins → T001 served → T003 joins\n"
                    "  State:    front[T002] → [T003]rear\n\n"
                    "OPERATIONS:\n"
                    "  enqueue — O(1) : add at rear pointer\n"
                    "  dequeue — O(1) : remove from front pointer\n"
                    "  peek    — O(1) : read front without removing\n\n"
                    "ACTUAL USE IN THIS APP:\n"
                    "  generate_token() calls enqueue().\n"
                    "  serve_next_customer() calls dequeue()."
                )
            ),
            (
                "📚  Stack — Transaction Undo System",
                "File: stack_ds.py  |  Classes: StackNode, Stack",
                (
                    "A LIFO (Last In, First Out) stack for transaction reversal.\n\n"
                    "HOW IT WORKS:\n"
                    "  StackNode: [ Transaction | below → ]\n"
                    "  Stack keeps one pointer: top → most recently pushed txn.\n\n"
                    "  After 3 transactions pushed:\n"
                    "    top → [TXN0003 | ↓] → [TXN0002 | ↓] → [TXN0001 | None]\n\n"
                    "  Popping removes TXN0003 first (most recent first).\n\n"
                    "OPERATIONS:\n"
                    "  push — O(1) : new node placed on top\n"
                    "  pop  — O(1) : top removed and returned\n"
                    "  peek — O(1) : read top without removing\n\n"
                    "RULES:\n"
                    "  Only Deposit, Withdrawal, Transfer are pushed.\n"
                    "  Balance inquiries are NOT pushed.\n"
                    "  Reversals are NOT pushed (a reversal cannot itself be reversed).\n"
                    "  Each transaction can only be reversed once.\n\n"
                    "ACTUAL USE IN THIS APP:\n"
                    "  Every successful deposit/withdrawal/transfer pushes to the stack.\n"
                    "  undo_last_transaction() pops and reverses the top item."
                )
            ),
            (
                "🕸  Graph — Account Transfer Relationships",
                "File: graph_ds.py  |  Classes: AdjNode, GraphVertex, Graph",
                (
                    "An undirected graph that tracks which accounts have transferred\n"
                    "money to each other.  FOR DISPLAY ONLY — does not affect balances.\n\n"
                    "HOW IT WORKS:\n"
                    "  Each GraphVertex represents one account.\n"
                    "  Vertices are stored in a linked list.\n"
                    "  Each vertex has an adjacency linked list of its neighbours.\n\n"
                    "  After A→B and A→C transfers:\n"
                    "    Vertex A: adj → [B] → [C] → None\n"
                    "    Vertex B: adj → [A] → None\n"
                    "    Vertex C: adj → [A] → None\n\n"
                    "OPERATIONS:\n"
                    "  add_vertex        — O(n) : check for duplicates\n"
                    "  add_edge          — O(n) : find vertices, add adj nodes\n"
                    "  get_neighbours    — O(degree) traversal\n\n"
                    "ACTUAL USE IN THIS APP:\n"
                    "  Every successful transfer calls graph.add_edge(sender, receiver).\n"
                    "  Relationships are saved to JSON and rebuilt on startup."
                )
            ),
        ]

        for title, subtitle, content_text in sections:
            sec_card = self._card(self.content, padx=20, pady=16)
            sec_card.pack(fill=tk.X, padx=24, pady=6)

            tk.Label(sec_card, text=title, font=FONT_SUBHEAD,
                     bg=BG_CARD, fg=FG_HEADING).pack(anchor="w")
            tk.Label(sec_card, text=subtitle, font=FONT_SMALL,
                     bg=BG_CARD, fg=FG_MUTED).pack(anchor="w", pady=(0, 8))
            tk.Label(sec_card, text=content_text, font=FONT_MONO,
                     bg=BG_CARD, fg=FG_BODY, justify="left",
                     wraplength=800).pack(anchor="w")

        # Graph relationship viewer
        graph_view = self._card(self.content, padx=20, pady=16)
        graph_view.pack(fill=tk.X, padx=24, pady=6)
        self._subheading(graph_view, "Live Graph: Account Transfer Relationships")

        graph_data = self.bank.graph.display()
        if graph_data:
            cols   = ("Account #", "Connected To (Transfer Partners)")
            widths = [120, 500]
            rows   = [(v, ", ".join(str(n) for n in neighbours) or "No connections")
                      for v, neighbours in graph_data]
            self._make_table(graph_view, cols, rows, widths)
        else:
            tk.Label(graph_view,
                     text="No transfer relationships recorded yet.\n"
                          "Complete a money transfer to see relationships here.",
                     font=FONT_BODY, bg=BG_CARD, fg=FG_MUTED,
                     justify="left", pady=8).pack(anchor="w")

        self._set_status("DSA information screen loaded.")
