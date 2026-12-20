from src.schemas import close_clients
from src.storefat import create_collection
import asyncio
from qdrant_client import AsyncQdrantClient, models

q1 = AsyncQdrantClient(url='http://localhost:6333')
q2 = AsyncQdrantClient(path='src/qdrant_local')

async def func1(collection_name:str):
    await create_collection(collection_name,client=q2)
    next_offset = 0
    offset = None
    while next_offset!=None:
        record,next_offset = await q1.scroll(
            collection_name=collection_name,
            limit=100,
            offset=offset,
            with_vectors=True,
            with_payload=True,
        )
        offset=next_offset
        points = [models.PointStruct(
            id=i.id,
            vector=i.vector,
            payload=i.payload,
        ) for i in record]
        res = await q2.upsert(collection_name=collection_name,points=points)
        print(res.status)

async def make_sure(collection_name:str):
    c1 = await q1.count(collection_name,exact=True)
    c2 = await q2.count(collection_name,exact=True)
    if c1==c2:
        print('Equal Chunks')
    else:
        print('Retry')

if __name__=='__main__':
    asyncio.run(func1('KnowledgeBase800'))
    asyncio.run(make_sure('KnowledgeBase800'))
    asyncio.run(close_clients())
