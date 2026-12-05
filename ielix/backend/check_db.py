import asyncio
from sqlalchemy import text
from app.database import engine, init_db

async def main():
    try:
        async with engine.connect() as connection:
            result = await connection.execute(text("SELECT version()"))
            print("POSTGRESQL ULANDI!")
            print(result.scalar().splitlines()[0])

        await init_db()
        print("IELIX TABLES CREATED!")

    finally:
        await engine.dispose()

asyncio.run(main())