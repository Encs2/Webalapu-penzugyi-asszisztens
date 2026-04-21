from sqlalchemy import create_engine, text


engine = create_engine("sqlite:///./smartfinbot.db")

with engine.connect() as conn:
   
    try:
        conn.execute(text("ALTER TABLE saving_accounts ADD COLUMN category TEXT;"))
        print("Category column added.")
    except Exception as e:
        print("Category column already exists or error:", e)

    
    try:
        conn.execute(text("""
            UPDATE saving_accounts
            SET category = 'balanced'
            WHERE package_name = 'BalancedSaver';
        """))
        print("BalancedSaver category updated.")
    except Exception as e:
        print("Error updating BalancedSaver category:", e)
