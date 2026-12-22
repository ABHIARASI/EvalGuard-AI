"""Opt-in quality-aware ask endpoint; legacy routes remain unchanged."""
from uuid import UUID
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from app.api.query_execution import execute_graph_query
from app.api.schemas.query_requests import QueryRequest, QueryResponse
from app.core.config import get_settings
from app.core.quality_cache import QualityCache, eligible, scope_key
from app.evaluation.standard_metrics import evaluate_answer
from app.ingestion.indexing.embedder import EmbeddingService
from app.storage.cache.redis_client import get_redis_client
from app.storage.db.models import DocumentRecord, ChunkRecord
from app.storage.db.session import get_session_factory
import hashlib

router = APIRouter()

class QualityRequest(BaseModel):
    query: str = Field(min_length=1, max_length=4000)
    document_ids: list[UUID] = Field(min_length=1, max_length=20)

async def snapshot(ids, settings):
    async with get_session_factory()() as session:
        docs = (await session.execute(select(DocumentRecord).where(DocumentRecord.id.in_(ids)))).scalars().all()
        if len(docs) != len(set(ids)):
            raise HTTPException(404, 'Document not found')
        chunks = (await session.execute(select(ChunkRecord).where(ChunkRecord.document_id.in_(ids)))).scalars().all()
        content = {str(c.id): c.content for c in chunks}
        records = [(str(d.id), d.checksum, str(d.updated_at), d.status) for d in docs]
        records += [(str(c.id), hashlib.sha256(c.content.encode()).hexdigest()) for c in chunks]
        return scope_key(records, [settings.embedding_model, settings.generation_model, settings.eval_judge_model]), content

@router.post('/ask')
async def quality_ask(request: QualityRequest):
    settings = get_settings()
    if not request.query.strip():
        raise HTTPException(422, 'Blank query')
    if not settings.openai_api_key:
        raise HTTPException(503, 'Quality evaluation requires OPENAI_API_KEY')
    scope, content = await snapshot(request.document_ids, settings)
    cache = QualityCache(get_redis_client())
    vector = await EmbeddingService(settings).embed_text(request.query)
    async def assess(response):
        chunks = response.retrieval.top_chunks
        if not chunks or any(content.get(c.chunk_id) != c.content for c in chunks):
            return {}
        return await evaluate_answer(request.query, str(response.result.get('answer', '')), [c.content for c in chunks], settings)
    try:
        candidate, similarity = await cache.find(scope, vector)
    except Exception:
        candidate, similarity = None, None
    if candidate:
        response = QueryResponse.model_validate(candidate['response'])
        scores = await assess(response)
        if eligible(scores) and (await snapshot(request.document_ids, settings))[0] == scope:
            return {'cache_hit': True, 'similarity': similarity, 'scores': scores, 'answer': response.result.get('answer'), 'retrieval': response.retrieval.model_copy(update={'query': request.query})}
    response = await execute_graph_query(QueryRequest(operation='ask', query=request.query, document_ids=[str(i) for i in request.document_ids]), bypass_cache=True)
    scores = await assess(response)
    if not eligible(scores) or (await snapshot(request.document_ids, settings))[0] != scope:
        return {'cache_hit': False, 'scores': {k:v for k,v in scores.items() if 0 <= v <= 1}, 'answer': None, 'status': 'abstained'}
    try:
        await cache.put(scope, vector, response.model_dump(mode='json'), scores)
    except Exception:
        pass
    return {'cache_hit': False, 'scores': scores, 'answer': response.result.get('answer'), 'retrieval': response.retrieval}
