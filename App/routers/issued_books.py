from fastapi import Body, APIRouter, Depends, HTTPException, Path, status
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator
from typing import Optional
from models import IssuedBook, Student, Book
from database import get_db
from sqlalchemy.orm import Session
from sqlalchemy import func, case
from datetime import date
from .auth import get_current_user



class IssuedBookRequest(BaseModel):

    student_id: int = Field(description="The ID of the student")
    book_id: int = Field(description="The ID of the book")
    #issue_date: str = Field(description="The date when the book was issued")
    #return_date: str = Field(description="The date when the book is expected to be returned")
    
    model_config = {
    "json_schema_extra": {
        "example": {
            "student_id": 1,
            "book_id": 1
        }
    }
}
    
class IssuedBookResponse(BaseModel):
    id: int
    student_id: int
    book_id: int
    issue_date: str
    return_date: Optional[str] = Field(default=None)
    created_at: date
    updated_at: date
    created_by: str
    updated_by: str
    deleted: bool

    model_config = ConfigDict(from_attributes=True)

class StudentBookReportResponse(BaseModel):
    student_id: int
    student_name: str
    email: str
    total_issued: int        # all time
    currently_holding: int   # not yet returned
    total_returned: int      # returned books

    
router = APIRouter(prefix="/issuebooks", tags=["issued_books"], dependencies=[Depends(get_current_user)])

@router.post("/issue", response_model=IssuedBookResponse, status_code=status.HTTP_201_CREATED)
def issue_book(issued_book_request: IssuedBookRequest = Body(...), db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.id == issued_book_request.student_id and Student.deleted == False).first()
    if not student:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")
    
    book = db.query(Book).filter(Book.id == issued_book_request.book_id and Book.deleted == False).first()
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    
    issued_book = db.query(IssuedBook).filter(IssuedBook.student_id == issued_book_request.student_id).filter(IssuedBook.book_id == issued_book_request.book_id).filter(IssuedBook.return_date == None).filter(IssuedBook.deleted == False).first()

    if issued_book:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="This book is already issued to the student")
    
    if book.quantity <= 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Book is out of stock")
    
    book.quantity -= 1
    db.commit()
    
    issued_book = IssuedBook(**issued_book_request.model_dump())
    issued_book.issue_date = date.today()
    issued_book.created_at = date.today()
    issued_book.updated_at = date.today()
    issued_book.created_by = "admin"
    issued_book.updated_by = "admin"
    
    db.add(issued_book)
    db.commit()
    db.refresh(issued_book)
    
    return issued_book

@router.post("/return", status_code=status.HTTP_200_OK)
def return_book(issued_book_request: IssuedBookRequest = Body(...), db: Session = Depends(get_db)):
    issued_book = db.query(IssuedBook).filter(IssuedBook.id == issued_book_request.student_id 
                                              and IssuedBook.book_id == issued_book_request.book_id
                                               and IssuedBook.deleted == False)
    issued_book = issued_book.first()
    if not issued_book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Issued book record not found")
    
    book = db.query(Book).filter(Book.id == issued_book.book_id and Book.deleted == False).first()
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    
    book.quantity += 1
    db.commit()
    
    issued_book.return_date = date.today()
    issued_book.updated_at = date.today()
    issued_book.updated_by = "admin"
    db.commit()
    
    return {"message": "Book returned successfully"}

@router.get("/", response_model=list[IssuedBookResponse], status_code=status.HTTP_200_OK)
def get_issued_books(db: Session = Depends(get_db)):
    return db.query(IssuedBook).filter(IssuedBook.deleted == False).all()

@router.get("/student/{student_id}", response_model=list[IssuedBookResponse], status_code=status.HTTP_200_OK)
def get_issued_books_by_student(student_id: int = Path(gt=0), db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.id == student_id and Student.deleted == False).first()
    if not student:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")
    
    issued_books = db.query(IssuedBook).filter(IssuedBook.student_id == student_id and IssuedBook.deleted == False).all()
    return issued_books 

@router.get("/book/{book_id}", response_model=list[IssuedBookResponse], status_code=status.HTTP_200_OK)
def get_issued_books_by_book(book_id: int = Path(gt=0), db: Session = Depends(get_db)):
    book = db.query(Book).filter(Book.id == book_id and Book.deleted == False).first()
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    
    issued_books = db.query(IssuedBook).filter(IssuedBook.book_id == book_id and IssuedBook.deleted == False).all()
    return issued_books  

@router.get("/{issued_book_id}/{student_id}", response_model=IssuedBookResponse, status_code=status.HTTP_200_OK)
def get_issued_book(issued_book_id: int = Path(gt=0), student_id: int = Path(gt=0), db: Session = Depends(get_db)):
    issued_book = db.query(IssuedBook).filter(IssuedBook.id == issued_book_id and IssuedBook.student_id == student_id and IssuedBook.deleted == False).first()
    if not issued_book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Issued book record not found")
    return issued_book

@router.get("/statistics", status_code=status.HTTP_200_OK)
def get_statistics(db: Session = Depends(get_db)):
    total_issued_books = db.query(IssuedBook).filter(IssuedBook.deleted == False).count()
    total_students = db.query(Student).filter(Student.deleted == False).count()
    total_books = db.query(Book).filter(Book.deleted == False).add_columns(func.sum(Book.quantity).label("total_available")).first().total_available or 0
    
    return {
        "total_issued_books": total_issued_books,
        "total_students": total_students,
        "total_books": total_books
    }

@router.get("/report", response_model=list[StudentBookReportResponse], status_code=status.HTTP_200_OK)
def get_student_book_report(db: Session = Depends(get_db)):
    results = (
        db.query(Student)
        .outerjoin(IssuedBook, IssuedBook.student_id == Student.id)
        .filter(Student.deleted == False)
        .group_by(Student.id)
        .add_columns(
            func.count(IssuedBook.id).label("total_issued"),
            func.sum(
                case((IssuedBook.return_date == None, 1), else_=0)
            ).label("currently_holding")
        )
        .all()
    )

    report = [
        StudentBookReportResponse(
            student_id=student.id,
            student_name=student.name,
            email=student.email,
            total_issued=total_issued or 0,
            currently_holding=currently_holding or 0,
            total_returned=(total_issued or 0) - (currently_holding or 0)
        )
        for student, total_issued, currently_holding in results
    ]

    return report

        