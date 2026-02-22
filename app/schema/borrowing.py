from datetime import date

from pydantic import BaseModel


class BorrowingCreate(BaseModel):
    book_id: int
    member_id: int
    borrow_date: date | None = None


class BorrowingReturn(BaseModel):
    return_date: date | None = None


class BorrowingResponse(BaseModel):
    borrow_id: int
    book_id: int
    member_id: int
    borrow_date: date
    return_date: date | None

    class Config:
        from_attributes = True
