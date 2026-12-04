from sqlalchemy import text
from app.db.session import SessionLocal


def test_db_connection():
    db = SessionLocal()
    try:
        result = db.execute(text("SELECT 1")).scalar()
        print("Database response:", result)
    finally:
        db.close()


if __name__ == "__main__":
    test_db_connection()

