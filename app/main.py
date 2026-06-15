from fastapi import FastAPI

from app.database.database import engine
from app.database.models import Base

Base.metadata.create_all(bind=engine)

app = FastAPI()

@app.get("/")
def home():
    return {
        "message":"Financial Document API"
    }

# Include routes 

from app.auth.auth_routes import router as auth_router

app.include_router(
    auth_router,
    prefix="/auth",
    tags=["Auth"]
)

# role play code 

from app.roles.role_routes import (
    router as role_router
)

app.include_router(
    role_router,
    prefix="/roles",
    tags=["Roles"]
)

#Register Documents

from app.documents.document_routes import (
    router as document_router
)

app.include_router(
    document_router,
    prefix="/documents",
    tags=["Documents"]
)

# Register Router

from app.rag.rag_routes import (
    router as rag_router
)

app.include_router(
    rag_router,
    prefix="/rag",
    tags=["RAG"]
)