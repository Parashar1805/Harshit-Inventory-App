from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker,declarative_base

db_url="postgresql://postgres:harsh123it@localhost:5432/inventoryDB"
engine=create_engine(db_url)
session=sessionmaker(autocommit=False,autoflush=False,bind=engine)
Base=declarative_base()

