from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

from database import get_db
from auth import router as auth_router, get_available_skills
from career import router as career_router
from cv import router as cv_router

app = FastAPI(
    title="CareerPath API",
    description="Backend API for CareerPath",
    version="1.0.0",
    swagger_ui_parameters={"persistAuthorization": True}
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(auth_router)
app.include_router(career_router)
app.include_router(cv_router)


@app.get("/")
def root():
    return {"message": "Welcome to CareerPath API!", "status": "running"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/db-health")
def database_health(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "connected"}


@app.get("/skills")
def skills(db: Session = Depends(get_db)):
    return get_available_skills(db)
