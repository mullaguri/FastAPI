from fastapi import Body, APIRouter, Depends, HTTPException, Path, status
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator
from typing import Optional
from .auth import get_current_user
from models import Student
from database import get_db
from sqlalchemy.orm import Session
from datetime import date

router = APIRouter(prefix="/students", tags=["students"], dependencies=[Depends(get_current_user)])

# class Student():
#     id: int
#     name: str
#     age: int
#     grade: str

#     def __init__(self, id: int, name: str, age: int, grade: str):
#         self.id = id
#         self.name = name
#         self.age = age
#         self.grade = grade

class Student_Request(BaseModel):
    id: Optional[int] = Field(default=None, description="The ID of the student, auto-generated if not provided")
    name: str = Field(min_length=2, max_length=100, description="The name of the student")
    age: int = Field(ge=0, le=150, description="The age of the student")
    grade: str = Field(min_length=1, max_length=10, description="The grade of the student")
    email: EmailStr = Field(min_length=5, max_length=100, description="The email of the student")

        # optional — e.g. restrict to a specific domain
    @field_validator("email")
    @classmethod
    def email_must_be_company_domain(cls, v):
        if not v.endswith("@school.com"):
            raise ValueError("Email must be a @school.com address")
        return v

    model_config = {
        "json_schema_extra": {
            "example": {
                "name": "Alice",
                "age": 20,
                "grade": "A",
                "email": "alice@school.com"
            }
        }
    }

class Student_Response(BaseModel):
    id: int
    name: str
    age: int
    grade: str
    email: str
    created_at: date
    updated_at: date
    created_by: str
    updated_by: str
    deleted: bool

    model_config = ConfigDict(from_attributes=True)




# STUDENTS = [Student(id=1, name="Alice", age=20, grade="A"), Student(id=2, name="Bob", age=22, grade="B"), Student(id=3, name="Charlie", age=21, grade="A")
#          , Student(id=4, name="David", age=23, grade="B"), Student(id=5, name="Eve", age=20, grade="A")]

@router.get("/", status_code=status.HTTP_200_OK)
def read_students(db: Session = Depends(get_db)):
    return db.query(Student).filter(Student.deleted == False).all()

@router.get("/{student_id}", status_code=status.HTTP_200_OK)
def read_student(student_id: int, db: Session = Depends(get_db), current_user: str = Depends(get_current_user)):
    student = db.query(Student).filter(Student.id == student_id and Student.deleted == False).first()
    if student:
        return student
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")

@router.post("/", response_model=Student_Response, status_code=status.HTTP_201_CREATED)
def create_student(student_request:Student_Request, db: Session = Depends(get_db)):
    student = Student(**student_request.model_dump())
    student.created_at = student.updated_at = date.today()
    student.created_by = student.updated_by = "admin"
    db.add(student)
    db.commit()
    db.refresh(student)
    return student

@router.put("/{student_id}", status_code=status.HTTP_200_OK)
def update_student(student_id: int, student_request: Student_Request, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.id == student_id and Student.deleted == False).first()
    if student:
        for key, value in student_request.model_dump(exclude_none=True).items():
            setattr(student, key, value)
        student.updated_at = date.today()
        student.updated_by = "admin"
        db.commit()
        db.refresh(student)
        return {"message": "Student updated successfully"}
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")   
 
@router.delete("/{student_id}", status_code=status.HTTP_200_OK)
def delete_student(student_id: int, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.id == student_id and Student.deleted == False).first()
    if student:
        student.deleted = True
        student.updated_at = date.today()
        student.updated_by = "admin"
        db.commit()
        return {"message": "Student deleted successfully"}
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")
