import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
clean_url = DATABASE_URL.split("?")[0] if DATABASE_URL else ""

connect_args = {}
if clean_url and "localhost" not in clean_url and "127.0.0.1" not in clean_url:
    connect_args = {"ssl": {"check_hostname": False}}

engine = create_engine(clean_url, pool_pre_ping=True, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()