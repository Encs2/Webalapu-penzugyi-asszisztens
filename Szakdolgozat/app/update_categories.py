from app.database import SessionLocal
from app.models import Transaction


mapping = {
    "food": "groceries",
    "beauty": "health_beauty",
    "entertainment": "entertainment",
    "travel": "travel",
    "payment": "salary",      
    "fizetés": "salary"       
}

db = SessionLocal()

for old, new in mapping.items():
    print(f"Updating '{old}' → '{new}'...")
    db.query(Transaction).filter(Transaction.category == old).update(
        {"category": new},
        synchronize_session=False
    )

db.commit()
db.close()

print("Kategória frissítés kész!")
