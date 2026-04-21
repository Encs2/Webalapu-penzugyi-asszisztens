"""
SmartFinBot projekt ellenőrző és javító script
Használat: python check_project.py
"""

import os

def check_and_create_files():
    """Ellenőrzi és létrehozza a hiányzó fájlokat"""
    
    print("="*70)
    print("  🔍 SmartFinBot Projekt Ellenőrző")
    print("="*70)
    
    files_to_check = {
        "app/__init__.py": '# SmartFinBot Application Package\n__version__ = "1.0.0"\n',
        "app/routes/__init__.py": 'from app.routes import users\n\n__all__ = ["users"]\n',
        "app/database.py": None,  
        "app/models.py": None,
        "app/schemas.py": None,
        "app/auth.py": None,
        "app/routes/users.py": None,
        "static/auth.html": None,
        "main.py": None,
        ".env": None,
        "requirements.txt": None,
    }
    
    missing_files = []
    existing_files = []
    
    print("\n📋 Fájlok ellenőrzése:\n")
    
    for file_path, content in files_to_check.items():
        if os.path.exists(file_path):
            print(f"  ✅ {file_path}")
            existing_files.append(file_path)
        else:
            print(f"  ❌ HIÁNYZIK: {file_path}")
            missing_files.append(file_path)
            
           
            if content and file_path.endswith("__init__.py"):
                os.makedirs(os.path.dirname(file_path), exist_ok=True)
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                print(f"     ➜ Automatikusan létrehozva!")
    
    print("\n" + "="*70)
    print(f"  ✅ Megtalált fájlok: {len(existing_files)}")
    print(f"  ❌ Hiányzó fájlok: {len(missing_files)}")
    print("="*70)
    
    if missing_files:
        print("\n⚠️  A KÖVETKEZŐ FÁJLOKAT KELL LÉTREHOZNI:\n")
        for f in missing_files:
            if not f.endswith("__init__.py"): 
                print(f"  • {f}")
        
        print("\n💡 MEGOLDÁS:")
        print("  1. Másold be a hiányzó fájlokat a dokumentációból")
        print("  2. Vagy futtasd: python create_missing_files.py")
    else:
        print("\n✅ MINDEN FÁJL MEGVAN! Indítsd el:")
        print("   uvicorn main:app --reload")

if __name__ == "__main__":
    check_and_create_files()