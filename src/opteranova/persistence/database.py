from sqlalchemy import create_engine as _create_engine
from sqlalchemy.orm import sessionmaker

def create_engine(database_url: str):
    return _create_engine(database_url, pool_pre_ping=True, future=True)

def create_session_factory(engine):
    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
