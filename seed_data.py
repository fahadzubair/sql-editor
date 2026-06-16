import os
from datetime import datetime, timedelta
from dotenv import load_dotenv
from faker import Faker
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base, Department, Teacher, Subject, Class, ClassSubject, Student, Mark
import random

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL not found in .env file")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
fake = Faker()

def create_tables():
    """Create all tables in the database"""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    print("✓ Tables created successfully")

def seed_departments(session, count=5):
    """Generate and insert departments"""
    dept_names = ["Computer Science", "Electronics", "Mechanical", "Civil", "Information Technology"]
    departments = [Department(name=name) for name in dept_names[:count]]
    session.add_all(departments)
    session.commit()
    print(f"✓ Created {count} departments")
    return departments

def seed_teachers(session, departments, count=30):
    """Generate and insert teachers"""
    teachers = []
    for _ in range(count):
        teacher = Teacher(
            name=fake.name(),
            email=fake.email(),
            phone=fake.phone_number(),
            department_id=random.choice(departments).id,
            hire_date=fake.date_between(start_date="-5y")
        )
        teachers.append(teacher)
    session.add_all(teachers)
    session.commit()
    print(f"✓ Created {count} teachers")
    return teachers

def seed_subjects(session, teachers, count=20):
    """Generate and insert subjects"""
    subject_names = [
        "Data Structures", "Database Management", "Web Development",
        "Machine Learning", "Algorithms", "Operating Systems",
        "Computer Networks", "Software Engineering", "Cloud Computing",
        "Mobile Development", "AI & ML", "Cybersecurity",
        "Digital Electronics", "Microprocessors", "Control Systems",
        "Thermodynamics", "Fluid Mechanics", "Structural Analysis",
        "Surveying", "Transportation Engineering"
    ]

    subjects = []
    for i in range(count):
        subject = Subject(
            name=subject_names[i] if i < len(subject_names) else fake.word(),
            code=f"SUB{i+1:03d}",
            teacher_id=random.choice(teachers).id,
            credits=random.randint(2, 4)
        )
        subjects.append(subject)
    session.add_all(subjects)
    session.commit()
    print(f"✓ Created {count} subjects")
    return subjects

def seed_classes(session, departments, count=15):
    """Generate and insert classes"""
    classes = []
    for i in range(count):
        class_obj = Class(
            name=f"Class {chr(65 + (i % 3))}-{i // 3 + 1}",
            grade=random.randint(1, 4),
            department_id=random.choice(departments).id,
            max_students=random.randint(40, 60)
        )
        classes.append(class_obj)
    session.add_all(classes)
    session.commit()
    print(f"✓ Created {count} classes")
    return classes

def seed_class_subjects(session, classes, subjects, count=40):
    """Create relationships between classes and subjects"""
    class_subjects = []
    for _ in range(count):
        cs = ClassSubject(
            class_id=random.choice(classes).id,
            subject_id=random.choice(subjects).id
        )
        class_subjects.append(cs)
    session.add_all(class_subjects)
    session.commit()
    print(f"✓ Created {count} class-subject relationships")

def seed_students(session, classes, count=150):
    """Generate and insert students"""
    students = []
    for _ in range(count):
        student = Student(
            name=fake.name(),
            email=fake.email(),
            phone=fake.phone_number(),
            class_id=random.choice(classes).id,
            enrollment_date=fake.date_between(start_date="-2y")
        )
        students.append(student)
    session.add_all(students)
    session.commit()
    print(f"✓ Created {count} students")
    return students

def seed_marks(session, students, subjects, teachers, count=400):
    """Generate and insert marks"""
    marks = []
    for _ in range(count):
        mark = Mark(
            student_id=random.choice(students).id,
            subject_id=random.choice(subjects).id,
            teacher_id=random.choice(teachers).id,
            obtained_marks=round(random.uniform(20, 100), 2),
            total_marks=100.0,
            exam_date=fake.date_between(start_date="-1y")
        )
        marks.append(mark)
    session.add_all(marks)
    session.commit()
    print(f"✓ Created {count} marks")

def main():
    """Run the complete seeding process"""
    session = SessionLocal()

    try:
        print("\n🚀 Starting database seeding...\n")

        create_tables()

        departments = seed_departments(session, count=5)
        teachers = seed_teachers(session, departments, count=30)
        subjects = seed_subjects(session, teachers, count=20)
        classes = seed_classes(session, departments, count=15)
        seed_class_subjects(session, classes, subjects, count=40)
        students = seed_students(session, classes, count=150)
        seed_marks(session, students, subjects, teachers, count=400)

        print("\n✅ Database seeding completed successfully!\n")

    except Exception as e:
        print(f"\n❌ Error during seeding: {e}\n")
        session.rollback()
    finally:
        session.close()

if __name__ == "__main__":
    main()
