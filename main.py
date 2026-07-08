from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
# BaseModel is used to define what data we expect in POST request body
from pydantic import BaseModel
from database import SessionLocal, Student

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# This class defines the shape of data user must send to add a student
# Pydantic automatically validates the data types
class StudentInput(BaseModel):
    name: str       # Must be a string
    grade: str      # Must be a string
    subject: str    # Must be a string

# Serve the HTML frontend
@app.get("/", response_class=HTMLResponse)
def serve_frontend():
    with open("index.html", "r", encoding="utf-8") as f:
        return f.read()

# GET all students
@app.get("/students")
def get_all_students(db: Session = Depends(get_db)):
    results = db.query(Student).all()
    return JSONResponse(content=[
        {"id": s.id, "name": s.name, "grade": s.grade, "subject": s.subject}
        for s in results
    ])

# GET student by name
@app.get("/student/{name}")
def get_student(name: str, db: Session = Depends(get_db)):
    results = db.query(Student).filter(
        Student.name.ilike(f"%{name}%")
    ).all()
    if not results:
        raise HTTPException(status_code=404, detail=f"No student found with name: {name}")
    return JSONResponse(content=[
        {"id": s.id, "name": s.name, "grade": s.grade, "subject": s.subject}
        for s in results
    ])

# POST route to ADD a new student
# Receives JSON body, validates it against StudentInput, saves to database
@app.post("/student/add")
def add_student(student: StudentInput, db: Session = Depends(get_db)):
    # Check if student with same name AND subject already exists
    existing = db.query(Student).filter(
        Student.name == student.name,        # Match name
        Student.subject == student.subject   # Match subject
    ).first()

    # If already exists, return error instead of adding duplicate
    if existing:
        raise HTTPException(
            status_code=400,
            detail=f"{student.name} already has a grade for {student.subject}"
        )

    # Create a new Student object from the input data
    new_student = Student(
        name=student.name,
        grade=student.grade,
        subject=student.subject
    )

    db.add(new_student)     # Add to the session
    db.commit()             # Save to database
    db.refresh(new_student) # Refresh to get the auto-generated ID from database

    # Return success message with the new student's data
    return JSONResponse(content={
        "message": "Student added successfully!",
        "student": {
            "id": new_student.id,
            "name": new_student.name,
            "grade": new_student.grade,
            "subject": new_student.subject
        }
    })

# DELETE student by ID
@app.delete("/student/delete/{student_id}")
def delete_student(student_id: int, db: Session = Depends(get_db)):
    # Find student by ID
    student = db.query(Student).filter(Student.id == student_id).first()

    # If not found, return 404 error
    if not student:
        raise HTTPException(status_code=404, detail=f"Student with ID {student_id} not found")

    db.delete(student)   # Delete from session
    db.commit()          # Save changes to database

    return JSONResponse(content={"message": f"Student with ID {student_id} deleted!"})
