from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import uuid4

from app.database.dependencies import get_db
from app.database.models import Document

from app.services.pdf_extractor import extract_text
from app.rag.chunking import create_chunks
from app.rag.embedding import generate_embeddings
from app.rag.vector_store import client, create_collection
from app.rag.reranker import rerank

from app.schemas.search import SearchRequest

from qdrant_client.models import (
    PointStruct,
    Filter,
    FieldCondition,
    MatchValue
)

router = APIRouter()


# ======================================
# INDEX DOCUMENT
# ======================================

@router.post("/index-document/{document_id}")
def index_document(
    document_id: int,
    db: Session = Depends(get_db)
):

    document = (
        db.query(Document)
        .filter(Document.id == document_id)
        .first()
    )

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document Not Found"
        )

    text = extract_text(document.file_path)

    chunks = create_chunks(text)

    vectors = generate_embeddings(chunks)

    points = []

    for chunk, vector in zip(chunks, vectors):

     points.append(
        PointStruct(
            id=str(uuid4()),
            vector=vector.tolist(),
            payload={
                "document_id": document.id,
                "title": document.title,
                "company_name": document.company_name,
                "document_type": document.document_type,
                "text": chunk
            }
        )
    )

    client.upsert(
    collection_name="financial_docs",
    points=points
    )

    return {
    "message": "Indexed Successfully",
    "chunks": len(chunks)
}
# ======================================
# SEARCH
# ======================================

@router.post("/search")
def semantic_search(
    request: SearchRequest
):
    try:

        print("STEP 1 : GENERATE QUERY EMBEDDING")

        query_vector = generate_embeddings(
            [request.query]
        )[0]

        print("STEP 2 : QUERY QDRANT")

        search_result = client.query_points(
            collection_name="financial_docs",
            query=query_vector.tolist(),
            limit=20
        )

        print("STEP 3 : EXTRACT POINTS")

        results = search_result.points

        print(f"TOTAL RESULTS = {len(results)}")

        if len(results) == 0:
            return {
                "message": "No matching documents found"
            }

        print("STEP 4 : RERANK RESULTS")

        reranked_results = rerank(
            request.query,
            results
        )

        print("STEP 5 : BUILD RESPONSE")

        response = []

        for item, score in reranked_results:

            response.append(
                {
                    "score": float(score),
                    "document_id":
                    item.payload.get(
                        "document_id"
                    ),
                    "title":
                    item.payload.get(
                        "title"
                    ),
                    "company_name":
                    item.payload.get(
                        "company_name"
                    ),
                    "document_type":
                    item.payload.get(
                        "document_type"
                    ),
                    "text":
                    item.payload.get(
                        "text"
                    )
                }
            )

        print("STEP 6 : COMPLETED")

        return response

    except Exception as e:

        print("SEARCH ERROR:")
        print(str(e))

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

# ======================================
# CONTEXT
# ======================================

@router.get("/context/{document_id}")
def get_context(
    document_id: int
):
    try:

        results, _ = client.scroll(
            collection_name="financial_docs",
            scroll_filter=Filter(
                must=[
                    FieldCondition(
                        key="document_id",
                        match=MatchValue(
                            value=document_id
                        )
                    )
                ]
            ),
            limit=50
        )

        context = []

        for item in results:

            context.append(
                {
                    "document_id":
                    item.payload["document_id"],
                    "text":
                    item.payload["text"]
                }
            )

        return context

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# ======================================
# REMOVE DOCUMENT
# ======================================

@router.delete("/remove-document/{document_id}")
def remove_document(
    document_id: int
):
    try:

        client.delete(
            collection_name="financial_docs",
            points_selector=Filter(
                must=[
                    FieldCondition(
                        key="document_id",
                        match=MatchValue(
                            value=document_id
                        )
                    )
                ]
            )
        )

        return {
            "message":
            "Document embeddings removed"
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
    