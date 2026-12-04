
from fastapi import FastAPI

from app.database import engine, Base
from app import models

from app.routes import (
    candidates,
    resumes,
    jobs,
    recommendations,
    assistant
)


app = FastAPI(
    title="CareerPilot API",
    description="AI Career Intelligence Agent",
    version="1.0.0"
)


# -----------------------------------------
# DATABASE STARTUP
# -----------------------------------------

@app.on_event("startup")
def create_tables():
    Base.metadata.create_all(bind=engine)


# -----------------------------------------
# API ROUTERS
# -----------------------------------------

app.include_router(candidates.router)
app.include_router(resumes.router)
app.include_router(jobs.router)
app.include_router(recommendations.router)
app.include_router(assistant.router)


# -----------------------------------------
# ROOT
# -----------------------------------------

@app.get("/")
def home():

    return {
        "message": "Welcome to CareerPilot!"
    }


# -----------------------------------------
# HEALTH CHECKS
# -----------------------------------------

@app.get("/health")
def health():

    return {
        "status": "healthy"
    }


@app.get("/health/db")
def database_health():

    try:

        with engine.connect() as connection:
            connection.exec_driver_sql("SELECT 1")

        return {
            "database": "connected"
        }

    except Exception:

        return {
            "database": "unavailable"
        }
