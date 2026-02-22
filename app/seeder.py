from __future__ import annotations

from datetime import date

from sqlmodel import Session, SQLModel, select

from app.models.engine import engine
from app.models.models import Book, BorrowingRecord, Member


def seed_data() -> None:
    SQLModel.metadata.create_all(engine)

    with Session(engine) as session:
        existing_book = session.exec(select(Book)).first()
        existing_member = session.exec(select(Member)).first()
        if existing_book or existing_member:
            print("Seed skipped: data already exists.")
            return

        books = [
            Book(title="Pride and Prejudice", author="Jane Austen", isbn="9780141439518"),
            Book(title="1984", author="George Orwell", isbn="9780451524935"),
            Book(title="The Hobbit", author="J.R.R. Tolkien", isbn="9780547928227"),
            Book(title="To Kill a Mockingbird", author="Harper Lee", isbn="9780061120084"),
            Book(title="The Great Gatsby", author="F. Scott Fitzgerald", isbn="9780743273565"),
        ]

        members = [
            Member(name="Maya Hartono", email="maya.hartono@example.com"),
            Member(name="Aditya Pratama", email="aditya.pratama@example.com"),
            Member(name="Nadia Putri", email="nadia.putri@example.com"),
            Member(name="Rizky Mahendra", email="rizky.mahendra@example.com"),
        ]

        session.add_all(books)
        session.add_all(members)
        session.commit()

        session.refresh(books[0])
        session.refresh(books[1])
        session.refresh(books[2])
        session.refresh(members[0])
        session.refresh(members[1])
        session.refresh(members[2])

        borrowings = [
            BorrowingRecord(
                book_id=books[0].id,
                member_id=members[0].id,
                borrow_date=date(2025, 12, 10),
                return_date=date(2025, 12, 24),
            ),
            BorrowingRecord(
                book_id=books[1].id,
                member_id=members[1].id,
                borrow_date=date(2026, 1, 5),
                return_date=None,
            ),
            BorrowingRecord(
                book_id=books[2].id,
                member_id=members[2].id,
                borrow_date=date(2026, 2, 1),
                return_date=None,
            ),
        ]

        session.add_all(borrowings)
        session.commit()

    print("Seed completed.")


if __name__ == "__main__":
    seed_data()
