from datetime import date, timedelta

from library_system.models.member import Member
from library_system.services.catalog import Catalog
from library_system.services.lending import LendingService
from library_system.services.reports.inventory_report import inventory_summary
from library_system.services.reports.member_report import fines_summary, overdue_report


def build_demo_library():
    catalog = Catalog()
    catalog.add_book("978-0132350884", "Clean Code", "Robert C. Martin", 2008, copies=2)
    catalog.add_book("978-0201633610", "Design Patterns", "Erich Gamma", 1994)
    catalog.add_book("978-0134685991", "Effective Java", "Joshua Bloch", 2018, copies=3)
    lending = LendingService(catalog)
    lending.register_member(Member("M001", "Asha Rao", "asha@example.com"))
    lending.register_member(Member("M002", "Ben Ortiz", "ben@example.com", "premium"))
    return catalog, lending


def run_demo():
    catalog, lending = build_demo_library()
    past = date.today() - timedelta(days=20)
    late_loan = lending.checkout("M001", "978-0132350884", start_date=past)
    lending.checkout("M002", "978-0201633610")
    print("Inventory:", inventory_summary(catalog))
    print("Overdue:", overdue_report(lending))
    fine = lending.return_book(late_loan.loan_id)
    print(f"Fine charged on return: {fine:.2f}")
    print("Fines:", fines_summary(lending))


if __name__ == "__main__":
    run_demo()
