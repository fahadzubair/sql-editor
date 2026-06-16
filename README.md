# SQL Editor 📊

A simple SQL Editor with FastAPI backend and HTML/JavaScript frontend for querying a PostgreSQL database.

## Features

- ✅ Write and execute SQL queries
- ✅ View database schema (tables, columns, types)
- ✅ Results displayed in clean table format
- ✅ Support for SELECT, INSERT, UPDATE, DELETE queries
- ✅ Real-time query validation and error messages
- ✅ Responsive design

## Project Structure

```
├── main.py              # FastAPI backend (endpoints)
├── models.py            # SQLAlchemy ORM models
├── seed_data.py         # Generate dummy data with Faker
├── verify_data.py       # Verify database population
├── index.html           # Frontend (HTML/CSS/JS)
├── requirements.txt     # Python dependencies
└── .env.example         # Environment variables template
```

## Setup

### Prerequisites
- Python 3.8+
- PostgreSQL 12+
- Virtual environment

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd SQL-Edit
   ```

2. **Create virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Setup environment**
   ```bash
   cp .env.example .env
   # Edit .env with your PostgreSQL credentials
   ```

5. **Create database and seed data**
   ```bash
   python3 seed_data.py
   ```

## Running the Application

### Start Backend
```bash
python3 main.py
```
Server runs on `http://localhost:8000`

### Open Frontend
Open `index.html` in your web browser

## API Endpoints

- `GET /api/health` - Check backend and database health
- `GET /api/schema` - Get database schema (tables, columns)
- `POST /api/execute` - Execute SQL queries

## Database

Pre-populated with School Management System data:
- 5 departments
- 30 teachers
- 20 subjects
- 15 classes
- 150 students
- 400 marks records

## Example Queries

```sql
-- View all students
SELECT * FROM students LIMIT 10;

-- Find students by class
SELECT * FROM students WHERE class_id = 1;

-- Join students with marks
SELECT s.name, sub.name, m.obtained_marks 
FROM students s 
JOIN marks m ON s.id = m.student_id 
JOIN subjects sub ON m.subject_id = sub.id 
LIMIT 5;

-- Group by department
SELECT d.name, COUNT(t.id) as teacher_count 
FROM departments d 
LEFT JOIN teachers t ON d.id = t.department_id 
GROUP BY d.id, d.name;
```

## Technologies Used

- **Backend**: FastAPI, SQLAlchemy, PostgreSQL
- **Frontend**: HTML, CSS, JavaScript (Vanilla)
- **Data Generation**: Faker
- **Server**: Uvicorn

## License

MIT