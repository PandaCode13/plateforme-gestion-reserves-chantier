import datetime as dt 
from uuid import UUID , uuid4 
import dotenv
from pydantic import BaseModel , Field
from sqlalchemy import Column , Date , String
from dotenv import load_dotenv
    
# Créer la base des données 

class Database :
    def __init__ (self , db_url: str) :
        self.db_url = dotenv.get_key('.env', 'DATABASE_URL')
        self.engine = None

class User (BaseModel):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    name: str
    email: str
    password_hash : str
    boolean: bool = Field(default=True)

