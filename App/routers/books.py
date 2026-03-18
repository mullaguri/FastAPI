from datetime import date

from fastapi import Body, APIRouter, Depends, HTTPException, Path, status
from pydantic import BaseModel, ConfigDict, Field, PrivateAttr
from typing import Annotated, Optional

from sqlalchemy.orm import Session

from database import get_db
from models import Book
from .auth import get_current_user


router = APIRouter(prefix="/books", tags=["books"], dependencies=[Depends(get_current_user)])

# class Book():
#     id: int
#     title: str
#     author: str
#     description: str
#     rating: int
#     published_date: date
#     created_at: date
#     updated_at: date
#     created_by: str
#     updated_by: str
#     deleted: bool = False

#     def __init__(self, id: int, title: str, author: str, description: str, rating: int, published_date: date, created_at: date = date.today(), updated_at: date = date.today(), created_by: str = "admin", updated_by: str = "admin", deleted: bool = False):
#         self.id = id
#         self.title = title
#         self.author = author
#         self.description = description
#         self.rating = rating
#         self.published_date = published_date
#         self.created_at = created_at
#         self.updated_at = updated_at
#         self.created_by = created_by
#         self.updated_by = updated_by
#         self.deleted = deleted

class Book_Request(BaseModel):
    id: Optional[int] = Field(default=None, description="The ID of the book, auto-generated if not provided", )
    title: str = Field(min_length=2, max_length=100, description="The title of the book")
    author: str = Field(min_length=2, max_length=100, description="The author of the book")
    description: str = Field(max_length=200, description="A brief description of the book")
    rating: int = Field(ge=0, le=5, description="The rating of the book (0-5)")
    published_date: date = Field(description="The publication date of the book")
    quantity: Optional[int] = Field(default=0, ge=0, description="The quantity of the book in stock")

    model_config = {
        "json_schema_extra": {
            "example": {
                "title": "The Great Gatsby",   
                "author": "F. Scott Fitzgerald",
                "description": "A classic American novel",
                "rating": 5,
                "published_date": "1925-04-10",
                "quantity": 10
            }
        }
    }

class Book_Response(BaseModel):
    id: int
    title: str
    author: str
    description: str
    rating: int
    published_date: date
    created_at: date
    updated_at: date
    created_by: str
    updated_by: str
    deleted: bool = False
    quantity: int

    model_config = ConfigDict(from_attributes=True)


# BOOKS = [Book(id=1, title="The Great Gatsby", author="F. Scott Fitzgerald", description="A classic American novel", rating=5, published_date=date(1925, 4, 10), created_at=date(2023, 1, 1), updated_at=date(2023, 1, 1), created_by="admin", updated_by="admin", deleted=False),
#          Book(id=2, title="To Kill a Mockingbird", author="Harper Lee", description="A gripping tale of racial injustice", rating=4, published_date=date(1960, 7, 11), created_at=date(2023, 1, 1), updated_at=date(2023, 1, 1), created_by="admin", updated_by="admin", deleted=False),
#          Book(id=3, title="1984", author="George Orwell", description="A dystopian social science fiction novel", rating=5, published_date=date(1948, 6, 8), created_at=date(2023, 1, 1), updated_at=date(2023, 1, 1), created_by="admin", updated_by="admin", deleted=False),
#          Book(id=4, title="Pride and Prejudice", author="Jane Austen", description="A romantic novel of manners", rating=4, published_date=date(1813, 1, 28), created_at=date(2023, 1, 1), updated_at=date(2023, 1, 1), created_by="admin", updated_by="admin", deleted=False),
#          Book(id=5, title="The Catcher in the Rye", author="J.D. Salinger", description="A controversial novel about teenage rebellion", rating=3, published_date=date(1951, 7, 16), created_at=date(2023, 1, 1), updated_at=date(2023, 1, 1), created_by="admin", updated_by="admin", deleted=False)]


@router.get("/", response_model=list[Book_Response], status_code=status.HTTP_200_OK)
async def read_books(db: Session = Depends(get_db)):
    return db.query(Book).filter(Book.deleted == False).all()


@router.get("/{book_id}", response_model=Book_Response, status_code=status.HTTP_200_OK)
async def read_book(book_id: int=Path(gt=0), db: Session = Depends(get_db)):
    book = db.query(Book).filter(Book.id == book_id and Book.deleted == False).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book



@router.post("/", response_model=Book_Response, status_code=status.HTTP_201_CREATED)
async def create_book(book_request: Book_Request, db: Session = Depends(get_db)):
    book = Book(**book_request.model_dump())
    #book.id = len(BOOKS) + 1
    book.created_at = date.today()
    book.updated_at = date.today()
    book.created_by = "admin"
    book.updated_by = "admin"
    book.deleted = False
      
    db.add(book)
    db.commit()
    db.refresh(book)
    
    return book



@router.put("/{book_id}", response_model=Book_Response)
async def update_book(book_id: int=Path(gt=0), book_request: Book_Request=Body(...), db: Session = Depends(get_db)):
    book = db.query(Book).filter(Book.id == book_id and Book.deleted == False).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    
    for key, value in book_request.model_dump(exclude_none=True).items():
        setattr(book, key, value)
    
    book.updated_at = date.today()
    db.commit()
    db.refresh(book)
    
    return book



@router.delete("/{book_id}")
async def delete_book(book_id: int = Path(gt=0), db: Session = Depends(get_db)):
    book = db.query(Book).filter(Book.id == book_id and Book.deleted == False).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    
    book.deleted = True
    book.updated_at = date.today()
    book.updated_by = "admin"
    db.commit()
    
    return {"message": f"Book with id {book_id} marked as deleted"}


# GET 200 OKDefault, no need to set explicitly
# POST 201 CREATEDResource was created
# PUT / PATCH200 OKDefault, no need to set explicitly
# DELETE 204 NO_CONTENT Success but nothing to return, 
# use 200 if you want to return a message or the deleted resource
