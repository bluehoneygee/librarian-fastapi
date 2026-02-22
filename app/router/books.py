from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.models.engine import get_db
from app.models.models import Book
from app.schema.book import BookCreate, BookResponse, BookUpdate

books_router = APIRouter(prefix="/books", tags=["Books"])


@books_router.get("/", response_model=list[BookResponse])
def get_books(db: Session = Depends(get_db)):
    query = select(Book)
    books = db.exec(query).all()
    return books


@books_router.get("/{id}", response_model=BookResponse)
def get_book_by_id(id: int, db: Session = Depends(get_db)):
    book = db.get(Book, id)
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    return book


@books_router.post("/", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
def create_book(payload: BookCreate, db: Session = Depends(get_db)):
    book = Book.model_validate(payload)
    db.add(book)
    db.commit()
    db.refresh(book)
    return book


@books_router.put("/{id}", response_model=BookResponse)
def update_book(id: int, payload: BookUpdate, db: Session = Depends(get_db)):
    book = db.get(Book, id)
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")

    updates = payload.model_dump(exclude_unset=True)
    for key, value in updates.items():
        setattr(book, key, value)

    db.add(book)
    db.commit()
    db.refresh(book)
    return book


@books_router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_book(id: int, db: Session = Depends(get_db)):
    book = db.get(Book, id)
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")

    db.delete(book)
    db.commit()
    return None
