"""
SmartFinBot projekt inicializáló script
Ez a script segít a projekt kezdeti beállításában
"""

import os
import secrets
from pathlib import Path

def create_secret_key():
    """Generál egy biztonságos SECRET_KEY-t"""
    return secrets.token_hex(32)

def setup_env_file():
    """Létrehozza a .env fájlt, ha még nem létezik"""
    env_path = Path(".env")
    env_example_path = Path(".env.example")
    
    if env_path.exists():
        print("✅ .env fájl már létezik")
        return
    
    if not env_example_path.exists():
        print("❌ .env.example fájl nem található!")
        return
    
    
    with open(env_example_path, 'r') as f:
        content = f.read()
    
    
    secret_key = create_secret_key()
    content = content.replace(
        'your-super-secret-key-change-this-in-production-use-openssl-rand-hex-32',
        secret_key
    )
    
    
    with open(env_path, 'w') as f:
        f.write(content)
    
    print("✅ .env fájl sikeresen létrehozva!")
    print(f"🔑 Generált SECRET_KEY: {secret_key[:16]}...")

def create_app_structure():
    """Létrehozza a szükséges könyvtárstruktúrát"""
    directories = [
        "app",
        "app/routes",
        "tests",
        "data",
        "logs"
    ]
    
    for directory in directories:
        path = Path(directory)
        path.mkdir(exist_ok=True)
        
        
        if directory.startswith("app"):
            init_file = path / "__init__.py"
            if not init_file.exists():
                init_file.touch()
    
    print("✅ Könyvtárstruktúra létrehozva!")

def create_gitignore():
    """Létrehozza a .gitignore fájlt"""
    gitignore_content = """# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
env/
ENV/

# Database
*.db
*.sqlite
*.sqlite3

# Environment
.env
.env.local

# IDE
.vscode/
.idea/
*.swp
*.swo

# Logs
logs/
*.log

# OS
.DS_Store
Thumbs.db

# Project specific
data/generated/
temp/
"""
    
    gitignore_path = Path(".gitignore")
    if not gitignore_path.exists():
        with open(gitignore_path, 'w') as f:
            f.write(gitignore_content)
        print("✅ .gitignore fájl létrehozva!")
    else:
        print("✅ .gitignore fájl már létezik")

def main():
    print("🚀 SmartFinBot projekt inicializálása...\n")
    
    
    create_app_structure()
    create_gitignore()
    setup_env_file()
    
    print("\n" + "="*50)
    print("✨ Projekt inicializálás sikeres!")
    print("="*50)
    print("\n📝 Következő lépések:")
    print("1. Telepítsd a függőségeket: pip install -r requirements.txt")
    print("2. Ellenőrizd a .env fájlt és módosítsd szükség szerint")
    print("3. Indítsd el a szervert: uvicorn main:app --reload")
    print("4. Nyisd meg a böngészőben: http://localhost:8000/docs")
    print("\n💡 További segítség: Olvasd el a README.md fájlt!")

if __name__ == "__main__":
    main()