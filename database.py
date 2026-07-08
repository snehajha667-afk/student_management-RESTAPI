# Import necessary SQLAlchemy components
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# This is the database URL - using SQLite (creates a local file called students.db)
# No extra setup needed for SQLite
DATABASE_URL = "sqlite:///./students.db"

# Create the database engine - this is the connection to the database
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}  # Needed only for SQLite to allow multiple threads
)

# SessionLocal is a factory - every time we call it, we get a new database session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class that all our database models will inherit from
Base = declarative_base()

# Define the Student table/model
class Student(Base):
    __tablename__ = "students"          # This is the actual table name in the database

    id = Column(Integer, primary_key=True, index=True)   # Auto-increment primary key
    name = Column(String, index=True)                     # Student name column
    grade = Column(String)                                # Student grade column (A, B, C...)
    subject = Column(String)                              # Subject name column

# Create all tables in the database (runs CREATE TABLE if not exists)
Base.metadata.create_all(bind=engine)

# Function to add sample data so we have something to query
def seed_data():
    db = SessionLocal()  # Open a new database session
    
    # Check if data already exists - if yes, skip seeding
    if db.query(Student).first():
        db.close()
        return
    
    # Create sample student records
    students = [
        Student(name="Alice", grade="A", subject="Math"),
        Student(name="Bob", grade="B", subject="Science"),
        Student(name="Alice", grade="A+", subject="English"),
        Student(name="Charlie", grade="C", subject="Math"),
        Student(name="Bob", grade="A", subject="History"),
    ]
    
    db.add_all(students)   # Add all records to the session
    db.commit()            # Save/commit to the database
    db.close()             # Always close the session when done

# Run seed when this file is imported
seed_data()
