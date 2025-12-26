import asyncio
from db import get_pool


CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS people (
    id INTEGER PRIMARY KEY,
    birth_year TEXT,
    eye_color TEXT,
    gender TEXT,
    hair_color TEXT,
    homeworld TEXT,
    mass TEXT,
    name TEXT,
    skin_color TEXT
);
"""


async def migrate():
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute(CREATE_TABLE_SQL)
    await pool.close()


if __name__ == "__main__":
    asyncio.run(migrate())