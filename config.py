import os
from dotenv import load_dotenv

load_dotenv()  # charge .env en local

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev_secret")
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///todo.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
      





"""  

import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = "dev"  # clé pour sécuriser les formulaires (CSRF)
    SQLALCHEMY_DATABASE_URI = "sqlite:///" + os.path.join(BASE_DIR, "todo.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
 """   
    
   
