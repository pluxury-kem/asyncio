import asyncpg
from config import DB_DSN


async def get_pool():
    return await asyncpg.create_pool(
        dsn=DB_DSN,
        min_size=1,
        max_size=10,
    )