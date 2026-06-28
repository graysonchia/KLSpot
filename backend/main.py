from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from database import engine
from routers import reviews,spots,upload,users
@asynccontextmanager
async def lifespan(app:FastAPI):
    async with engine.begin() as conn: await conn.execute(text("CREATE EXTENSION IF NOT EXISTS postgis"))
    yield
app=FastAPI(title="KLSpot API",version="1.0.0",lifespan=lifespan)
app.add_middleware(CORSMiddleware,allow_origins=["http://localhost:3000"],allow_credentials=True,allow_methods=["*"],allow_headers=["*"])
app.include_router(spots.router,prefix="/api");app.include_router(reviews.router,prefix="/api");app.include_router(users.router,prefix="/api");app.include_router(upload.router,prefix="/api")
@app.get("/api/health")
async def health():return {"status":"ok"}
