from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.models.engine import get_db
from app.models.models import Book, BorrowingRecord, Member
from app.schema.borrowing import BorrowingCreate, BorrowingResponse, BorrowingReturn

borrowing_router = APIRouter(prefix="/borrowings", tags=["Borrowings"])


@borrowing_router.get("/", response_model=list[BorrowingResponse])
def get_borrowings(db: Session = Depends(get_db)):
    query = select(BorrowingRecord)
    borrowings = db.exec(query).all()
    return borrowings


@borrowing_router.get("/{id}", response_model=BorrowingResponse)
def get_borrowing_by_id(id: int, db: Session = Depends(get_db)):
    borrowing = db.get(BorrowingRecord, id)
    if not borrowing:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Borrowing not found")
    return borrowing


@borrowing_router.post("/", response_model=BorrowingResponse, status_code=status.HTTP_201_CREATED)
def create_borrowing(payload: BorrowingCreate, db: Session = Depends(get_db)):
    book = db.get(Book, payload.book_id)
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")

    member = db.get(Member, payload.member_id)
    if not member:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Member not found")

    active_borrowing = db.exec(
        select(BorrowingRecord).where(
            BorrowingRecord.book_id == payload.book_id,
            BorrowingRecord.return_date.is_(None),
        )
    ).first()
    if active_borrowing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Book is currently borrowed",
        )

    borrow_date = payload.borrow_date or date.today()
    borrowing = BorrowingRecord(
        book_id=payload.book_id,
        member_id=payload.member_id,
        borrow_date=borrow_date,
        return_date=None,
    )
    db.add(borrowing)
    db.commit()
    db.refresh(borrowing)
    return borrowing


@borrowing_router.patch("/{id}/return", response_model=BorrowingResponse)
def return_borrowing(id: int, payload: BorrowingReturn, db: Session = Depends(get_db)):
    borrowing = db.get(BorrowingRecord, id)
    if not borrowing:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Borrowing not found")
    if borrowing.return_date is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Borrowing already returned",
        )

    borrowing.return_date = payload.return_date or date.today()
    db.add(borrowing)
    db.commit()
    db.refresh(borrowing)
    return borrowing


@borrowing_router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_borrowing(id: int, db: Session = Depends(get_db)):
    borrowing = db.get(BorrowingRecord, id)
    if not borrowing:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Borrowing not found")

    db.delete(borrowing)
    db.commit()
    return None
