import os
from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

load_dotenv()
DATABASE_URL=os.getenv("DATABASE_URL","postgresql+asyncpg://postgres:rodolfo@localhost/klspot_db")
engine=create_async_engine(DATABASE_URL,pool_pre_ping=True)
SessionLocal=async_sessionmaker(engine,class_=AsyncSession,expire_on_commit=False)
class Base(DeclarativeBase): pass
async def get_db():
    async with SessionLocal() as session: yield session
