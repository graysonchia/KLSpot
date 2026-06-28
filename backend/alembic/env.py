import asyncio,os,sys
from logging.config import fileConfig
from alembic import context
from dotenv import load_dotenv
from sqlalchemy import pool
from sqlalchemy.ext.asyncio import async_engine_from_config
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)));load_dotenv()
from database import Base
import models
config=context.config
if config.config_file_name:fileConfig(config.config_file_name)
config.set_main_option("sqlalchemy.url",os.getenv("DATABASE_URL",config.get_main_option("sqlalchemy.url")))
target_metadata=Base.metadata
def run_migrations_offline():
    context.configure(url=config.get_main_option("sqlalchemy.url"),target_metadata=target_metadata,literal_binds=True,dialect_opts={"paramstyle":"named"});
    with context.begin_transaction():context.run_migrations()
def do_run_migrations(connection):
    context.configure(connection=connection,target_metadata=target_metadata,compare_type=True)
    with context.begin_transaction():context.run_migrations()
async def run_async_migrations():
    engine=async_engine_from_config(config.get_section(config.config_ini_section),prefix="sqlalchemy.",poolclass=pool.NullPool)
    async with engine.connect() as connection:await connection.run_sync(do_run_migrations)
    await engine.dispose()
if context.is_offline_mode():run_migrations_offline()
else:asyncio.run(run_async_migrations())
