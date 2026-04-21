"""
Adatbázis újragenerálása
FIGYELEM: Ez TÖRLI a meglévő adatokat!
Használat: python reset_database.py
"""

import os
import sys

def reset_database():
    print("="*60)
    print("  🗑️  ADATBÁZIS ÚJRAGENERÁLÁS")
    print("="*60)
    
    db_file = "smartfinbot.db"
    
    if os.path.exists(db_file):
        print(f"\n⚠️  Talált adatbázis: {db_file}")
        response = input("Biztosan törlöd? Ez MINDEN adatot töröl! (igen/nem): ")
        
        if response.lower() in ['igen', 'i', 'yes', 'y']:
            try:
                os.remove(db_file)
                print(f"✅ {db_file} törölve!")
            except Exception as e:
                print(f"❌ Hiba: {e}")
                print("\nZárd be a szervert (CTRL+C) és próbáld újra!")
                return
        else:
            print("Megszakítva.")
            return
    else:
        print(f"\n✅ Nincs meglévő adatbázis ({db_file})")
    
    print("\n🔄 Adatbázis újragenerálása...")
    
    try:
        from app.database import engine, Base
        from app.models import User
        
        
        Base.metadata.create_all(bind=engine)
        
        print("✅ Adatbázis sikeresen létrehozva!")
        print("\n" + "="*60)
        print("  ✨ KÉSZ!")
        print("="*60)
        print("\n📝 Most indítsd újra a szervert:")
        print("   uvicorn main:app --reload")
        print("\nÉs próbáld meg újra a regisztrációt!")
        
    except Exception as e:
        print(f"❌ Hiba történt: {e}")
        print("\nEllenőrizd, hogy minden fájl helyesen van-e:")
        print("  - app/database.py")
        print("  - app/models.py")

if __name__ == "__main__":
    reset_database()