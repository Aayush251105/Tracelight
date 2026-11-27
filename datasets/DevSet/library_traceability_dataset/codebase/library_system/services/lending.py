from datetime import date
from itertools import count

from library_system.models.loan import Loan
from library_system.services.fines import calculate_fine


class LendingService:
    def __init__(self, catalog):
        self.catalog = catalog
        self.members = {}
        self.loans = {}
        self._loan_ids = count(1)

    def register_member(self, member):
        if member.member_id in self.members:
            raise ValueError(f"Member {member.member_id} already registered")
        self.members[member.member_id] = member
        return member

    def checkout(self, member_id, isbn, start_date=None):
        member = self.members[member_id]
        book = self.catalog.get_book(isbn)
        if not member.can_borrow():
            raise PermissionError(f"Member {member_id} cannot borrow more books")
        if any(loan.book.isbn == isbn for loan in member.active_loans):
            raise PermissionError("Member already has a copy of this book")
        book.checkout_copy()
        loan = Loan(next(self._loan_ids), book, member, start_date)
        member.active_loans.append(loan)
        self.loans[loan.loan_id] = loan
        return loan

    def return_book(self, loan_id, returned_on=None):
        loan = self.loans[loan_id]
        if loan.is_returned():
            raise RuntimeError(f"Loan {loan_id} was already returned")
        loan.close(returned_on or date.today())
        loan.book.return_copy()
        loan.member.active_loans.remove(loan)
        fine = calculate_fine(loan)
        if fine > 0:
            loan.member.add_fine(fine)
        return fine

    def overdue_loans(self, as_of=None):
        return [
            loan
            for loan in self.loans.values()
            if not loan.is_returned() and loan.days_overdue(as_of) > 0
        ]
