import os
from sqlalchemy import create_engine

DB_URL=os.getenv("DB_URL","postgresql+psycopg2://postgres:a89s65b61@localhost:5432/apple")
engine=create_engine(DB_URL)