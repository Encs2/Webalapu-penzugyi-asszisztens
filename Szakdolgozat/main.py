import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.routes import recommendation_feedback
from app.routes import saving_accounts


from app.database import engine, Base
from app.routes import users, transactions, chatbot, recommendations


app = FastAPI(
    title="SmartFinBot API",
    description="AI-alapú pénzügyi chatbot backend",
    version="1.0.0"
)

app.include_router(recommendation_feedback.router)
app.include_router(saving_accounts.router) 

Base.metadata.create_all(bind=engine)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


static_dir = "static"
if not os.path.exists(static_dir):
    os.makedirs(static_dir)

app.mount("/static", StaticFiles(directory=static_dir), name="static")



app.include_router(users.router)
app.include_router(transactions.router)
app.include_router(chatbot.router)          
app.include_router(recommendations.router)


@app.get("/")
def read_root():
    return FileResponse("static/auth.html")


@app.get("/api")
def api_info():
    return {
        "message": "SmartFinBot API",
        "version": "1.0.0",
        "endpoints": {
            "auth_ui": "/",
            "register": "/users/register",
            "login": "/users/login",
            "profile": "/users/me",
            "transactions": "/transactions",
            "summary": "/transactions/summary",
            "docs": "/docs",
        }
    }


@app.get("/health")
def health_check():
    return {"status": "healthy", "database": "connected"}
