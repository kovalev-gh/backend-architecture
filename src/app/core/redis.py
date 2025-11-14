import redis.asyncio as redis


async def get_redis():
    return await redis.Redis(
        host="",
        port=0,
        db=0,
        decode_responses=True,
    )
