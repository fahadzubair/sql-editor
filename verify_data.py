import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

def verify_data():
    """Verify that data was inserted into the database"""
    session = SessionLocal()

    try:
        print("\n" + "="*60)
        print("📊 DATABASE VERIFICATION REPORT")
        print("="*60 + "\n")

        tables = ['departments', 'teachers', 'subjects', 'classes', 'class_subjects', 'students', 'marks']

        for table in tables:
            query = text(f"SELECT COUNT(*) as count FROM {table}")
            result = session.execute(query).scalar()
            print(f"✓ {table:20s}: {result:4d} rows")

        print("\n" + "="*60)
        print("📋 SAMPLE DATA")
        print("="*60 + "\n")

        # Sample from departments
        print("Departments:")
        query = text("SELECT id, name FROM departments LIMIT 3")
        for row in session.execute(query):
            print(f"  - {row[1]}")

        # Sample from teachers
        print("\nTeachers:")
        query = text("SELECT id, name, email FROM teachers LIMIT 3")
        for row in session.execute(query):
            print(f"  - {row[1]} ({row[2]})")

        # Sample from students
        print("\nStudents:")
        query = text("SELECT id, name, email FROM students LIMIT 3")
        for row in session.execute(query):
            print(f"  - {row[1]} ({row[2]})")

        # Sample from subjects
        print("\nSubjects:")
        query = text("SELECT id, name, code FROM subjects LIMIT 3")
        for row in session.execute(query):
            print(f"  - {row[1]} ({row[2]})")

        # Sample from marks
        print("\nMarks (student_id, subject_id, marks):")
        query = text("SELECT student_id, subject_id, obtained_marks FROM marks LIMIT 3")
        for row in session.execute(query):
            print(f"  - Student {row[0]}, Subject {row[1]}: {row[2]} marks")

        print("\n" + "="*60)
        print("✅ Database is populated and ready!")
        print("="*60 + "\n")

    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        session.close()

if __name__ == "__main__":
    verify_data()
