from fastapi import APIRouter
from fastapi import UploadFile
from fastapi import File
from fastapi import Form

from fastapi import Depends

from sqlalchemy.orm import Session

from datetime import datetime

from app.database.dependencies import get_db

from app.database.models import (
    Document
)

router = APIRouter()

# Uplaod Document API

@router.post("/upload")
async def upload_document(
    title: str = Form(...),
    company_name: str = Form(...),
    document_type: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    file_path = (
        f"uploads/{file.filename}"
    )

    with open(
        file_path,
        "wb"
    ) as buffer:

        buffer.write(
            await file.read()
        )

    document = Document(
        title=title,
        company_name=company_name,
        document_type=document_type,
        file_path=file_path,
        created_at=datetime.utcnow()
    )

    db.add(document)

    db.commit()

    return {
        "message":"Uploaded"
    }

#get all Documents 

@router.get("/")
def get_documents(
    db: Session = Depends(get_db)
):

    return db.query(
        Document
    ).all()

# get single Documents

@router.get("/{id}")
def get_document(
    id: int,
    db: Session = Depends(get_db)
):

    return (
        db.query(Document)
        .filter(
            Document.id == id
        )
        .first()
    )

# Delete Document Admin only

from app.services.permissions import (
    require_role
)

@router.delete("/{id}")
def delete_document(
    id: int,
    db: Session = Depends(get_db),
    user=Depends(
        require_role("Admin")
    )
):

    document = (
        db.query(Document)
        .filter(
            Document.id == id
        )
        .first()
    )

    db.delete(document)

    db.commit()

    return {
        "message":"Deleted"
    }