from backend.database.db import SessionLocal

# This function creates and closes a database session safely. when you call get_db(), it gives you a session to interact with the database. After you're done, it ensures the session is closed to free up resources.
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()