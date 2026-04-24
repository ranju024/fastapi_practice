from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from psycopg_pool import ConnectionPool
from .config import settings


# SQLALCHEMY_DATABASE_URL = 'postgresql://<username>:<password>@<ip-address/hostname>/<db_name>'
SQLALCHEMY_DATABASE_URL = f'postgresql://{settings.database_username}:{settings.database_password}@{settings.database_hostname}:{settings.database_port}/{settings.database_name}'   # URL Encoding for @ => %40

engine = create_engine(SQLALCHEMY_DATABASE_URL, echo=True)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

pool = ConnectionPool(
    conninfo=f"host={settings.database_hostname} port={settings.database_port} dbname={settings.database_name} user={settings.database_username} password={settings.database_password}"
)
def get_db():
    with pool.connection() as conn:
        yield conn

#Dependency
def get_dbsession():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()