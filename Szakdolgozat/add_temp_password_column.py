from app.database import engine
from sqlalchemy import text

with engine.connect() as conn:
    conn.execute(text("ALTER TABLE users ADD COLUMN temp_password VARCHAR;"))
    conn.commit()

print("temp_password column added successfully.")
