from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.catalog import router as catalog_router
from app.api.routes.concept_graph import router as concept_graph_router
from app.api.routes.profiles import router as profiles_router
from app.api.routes.question_bank import router as question_bank_router
from app.db.session import check_database

app = FastAPI(
    title="JEE OS API",
    description="Local-first academic intelligence platform",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5175",
        "http://127.0.0.1:5175",
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Content-Type"],
)


app.include_router(question_bank_router, prefix="/api/v1")
app.include_router(catalog_router, prefix="/api/v1")
app.include_router(concept_graph_router, prefix="/api/v1")
app.include_router(profiles_router, prefix="/api/v1")


@app.get("/")
def root():
    return {
        "name": "JEE OS API",
        "status": "running",
        "version": "0.1.0",
    }


@app.get("/api/v1/health")
def health():
    database_ok = check_database()

    return {
        "status": "healthy" if database_ok else "degraded",
        "database": "connected" if database_ok else "unavailable",
    }
