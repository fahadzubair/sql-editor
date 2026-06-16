import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import SQLAlchemyError
import traceback

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL not found in .env file")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

app = FastAPI(title="SQL Editor Backend", version="1.0.0")

# Add CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class QueryRequest(BaseModel):
    query: str

class QueryResponse(BaseModel):
    success: bool
    columns: list = []
    rows: list = []
    row_count: int = 0
    error: str = None

class SchemaTable(BaseModel):
    name: str
    columns: list

class SchemaResponse(BaseModel):
    tables: list

# Health check endpoint
@app.get("/api/health")
def health_check():
    """Check if the API and database are healthy"""
    try:
        session = SessionLocal()
        session.execute(text("SELECT 1"))
        session.close()
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        raise HTTPException(status_code=503, detail="Database connection failed")

# Schema endpoint
@app.get("/api/schema")
def get_schema():
    """Get the database schema (all tables and columns)"""
    try:
        inspector = inspect(engine)
        tables = []

        for table_name in inspector.get_table_names():
            columns = []
            for column in inspector.get_columns(table_name):
                columns.append({
                    "name": column["name"],
                    "type": str(column["type"]),
                    "nullable": column["nullable"],
                    "primary_key": column.get("primary_key", False)
                })

            # Get foreign keys
            foreign_keys = []
            for fk in inspector.get_foreign_keys(table_name):
                foreign_keys.append({
                    "column": fk["constrained_columns"][0],
                    "references_table": fk["referred_table"],
                    "references_column": fk["referred_columns"][0]
                })

            tables.append({
                "name": table_name,
                "columns": columns,
                "foreign_keys": foreign_keys
            })

        return {"tables": tables}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching schema: {str(e)}")

# Execute query endpoint
@app.post("/api/execute")
def execute_query(request: QueryRequest):
    """Execute a SQL query and return results"""
    session = SessionLocal()

    try:
        # Validate query is not empty
        if not request.query or not request.query.strip():
            raise ValueError("Query cannot be empty")

        query_text = request.query.strip()

        # Execute the query
        result = session.execute(text(query_text))

        # For SELECT queries, fetch results
        if query_text.upper().startswith("SELECT"):
            rows = result.fetchall()
            columns = result.keys()

            # Convert rows to list of dicts for easier frontend consumption
            rows_data = []
            for row in rows:
                row_dict = {}
                for i, col in enumerate(columns):
                    value = row[i]
                    # Convert datetime objects to strings for JSON serialization
                    if hasattr(value, 'isoformat'):
                        value = value.isoformat()
                    row_dict[col] = value
                rows_data.append(row_dict)

            return QueryResponse(
                success=True,
                columns=list(columns),
                rows=rows_data,
                row_count=len(rows_data)
            )

        # For INSERT, UPDATE, DELETE queries
        else:
            session.commit()
            return QueryResponse(
                success=True,
                row_count=result.rowcount
            )

    except SQLAlchemyError as e:
        session.rollback()
        error_msg = str(e.orig) if hasattr(e, 'orig') else str(e)
        return QueryResponse(
            success=False,
            error=f"Database Error: {error_msg}"
        )

    except ValueError as e:
        return QueryResponse(
            success=False,
            error=str(e)
        )

    except Exception as e:
        session.rollback()
        return QueryResponse(
            success=False,
            error=f"Error: {str(e)}\n{traceback.format_exc()}"
        )

    finally:
        session.close()

# Root endpoint
@app.get("/")
def root():
    """Root endpoint with API information"""
    return {
        "message": "SQL Editor Backend API",
        "endpoints": {
            "health": "GET /api/health",
            "schema": "GET /api/schema",
            "execute": "POST /api/execute",
            "docs": "/docs"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
