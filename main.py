# main.py
# Entry point for the Digital Banking and Transaction Management System.
# Run this file to launch the application:  python main.py

import sys
import os

# Make sure Python can find our modules when run from any directory
sys.path.insert(0, os.path.dirname(__file__))

from banking_system import BankingSystem
from storage        import load_data, rebuild_structures
from gui            import BankingApp


def main():
    # Step 1: Create the banking system (empty structures)
    bank = BankingSystem()

    # Step 2: Load saved data from JSON
    data, status = load_data()

    # Step 3: Rebuild all custom data structures from loaded data
    rebuild_status = rebuild_structures(bank, data, status)

    # Step 4: Launch the GUI, passing the load status so it can warn the user
    app = BankingApp(bank, load_status=rebuild_status)


if __name__ == "__main__":
    main()
