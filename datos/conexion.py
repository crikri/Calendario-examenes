import os
from dotenv import load_dotenv
from peewee import MySQLDatabase

load_dotenv()

ssl_config = {"ssl": {}} if os.getenv(
    "DB_SSL", "false").lower() == "true" else None

db = MySQLDatabase(
    os.getenv("DB_NAME", "calendario_examenes"),
    host=os.getenv("DB_HOST", "localhost"),
    port=int(os.getenv("DB_PORT", 3306)),
    user=os.getenv("DB_USER", "root"),
    password=os.getenv("DB_PASSWORD", ""),
    ssl=ssl_config
)
