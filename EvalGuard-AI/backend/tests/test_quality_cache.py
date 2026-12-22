from app.core.quality_cache import cosine, eligible, scope_key, QualityCache
import asyncio
import json

class FakeRedis:
    async def lrange(self, *args):
        return [json.dumps({'vector':[1,0], 'response':{'answer':'x'}, 'scores':{'faithfulness':.9,'answer_relevancy':.9}})]

def test_cosine():
    assert cosine([1,0],[1,0]) == 1
    assert cosine([1,0],[0,1]) == 0
    assert cosine([0,0],[1,0]) == -1

def test_quality():
    assert eligible({'faithfulness':.9,'answer_relevancy':.9})
    assert not eligible({'faithfulness':.9})
    assert not eligible({'faithfulness':float('nan'),'answer_relevancy':1})
    assert not eligible({'faithfulness':.8,'answer_relevancy':1})

def test_scope():
    assert scope_key([('a','1')],[]) != scope_key([('a','2')],[])

def test_hit():
    row, score = asyncio.run(QualityCache(FakeRedis()).find('scope',[1,0]))
    assert row and score == 1

def test_miss():
    assert asyncio.run(QualityCache(FakeRedis()).find('scope',[0,1])) == (None,None)
