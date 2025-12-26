import asyncio
import aiohttp
from config import API_URL, CONCURRENT_REQUESTS
from db import get_pool


async def fetch_person(session: aiohttp.ClientSession, person_id: int):
    url = API_URL.format(person_id)
    async with session.get(url) as response:
        if response.status == 404:
            return None
        response.raise_for_status()
        data = await response.json()
        return data["result"]["properties"]


async def save_person(conn, person_id: int, person: dict):
    await conn.execute(
        """
        INSERT INTO people (
            id,
            birth_year,
            eye_color,
            gender,
            hair_color,
            homeworld,
            mass,
            name,
            skin_color
        )
        VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
        ON CONFLICT (id) DO NOTHING
        """,
        person_id,
        person["birth_year"],
        person["eye_color"],
        person["gender"],
        person["hair_color"],
        person["homeworld"],
        person["mass"],
        person["name"],
        person["skin_color"],
    )


async def worker(semaphore, session, pool, person_id):
    async with semaphore:
        person = await fetch_person(session, person_id)
        if person is None:
            return False

        async with pool.acquire() as conn:
            await save_person(conn, person_id, person)

        return True


async def main():
    semaphore = asyncio.Semaphore(CONCURRENT_REQUESTS)

    pool = await get_pool()
    async with aiohttp.ClientSession() as session:
        tasks = []
        person_id = 1

        while True:
            tasks.append(
                asyncio.create_task(
                    worker(semaphore, session, pool, person_id)
                )
            )
            person_id += 1

            if len(tasks) >= CONCURRENT_REQUESTS:
                results = await asyncio.gather(*tasks)
                tasks.clear()

                # если все вернули False → персонажи закончились
                if not any(results):
                    break

    await pool.close()


if __name__ == "__main__":
    asyncio.run(main())