"""Bounded, quality-gated semantic answer cache; isolated from legacy retrieval cache."""
import hashlib
import json
import math


def cosine(a, b):
    if not a or len(a) != len(b):
        return -1.0
    norm = math.sqrt(sum(x*x for x in a)) * math.sqrt(sum(x*x for x in b))
    return sum(x*y for x, y in zip(a, b)) / norm if norm else -1.0


def eligible(scores, threshold=0.85):
    return all(isinstance(scores.get(k), (int, float)) and not isinstance(scores[k], bool)
               and threshold <= scores[k] <= 1 for k in ('faithfulness', 'answer_relevancy'))


class QualityCache:
    def __init__(self, redis, ttl=300, similarity=0.97, limit=32):
        self.redis, self.ttl, self.similarity, self.limit = redis, ttl, similarity, limit

    async def find(self, scope, vector):
        best, score = None, self.similarity
        for raw in await self.redis.lrange('quality:v1:' + scope, 0, self.limit-1):
            try:
                row = json.loads(raw)
                if not eligible(row['scores']):
                    continue
                sim = cosine(vector, row['vector'])
                if sim >= score:
                    best, score = row, sim
            except (ValueError, TypeError, KeyError):
                continue
        return best, score if best else None

    async def put(self, scope, vector, response, scores):
        if not eligible(scores):
            return False
        key = 'quality:v1:' + scope
        raw = json.dumps(dict(vector=vector, response=response, scores=scores), allow_nan=False)
        async with self.redis.pipeline(transaction=True) as pipe:
            pipe.lpush(key, raw).ltrim(key, 0, self.limit-1).expire(key, self.ttl)
            await pipe.execute()
        return True


def scope_key(records, configuration):
    return hashlib.sha256(json.dumps([sorted(records), configuration], sort_keys=True).encode()).hexdigest()
