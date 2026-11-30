import os
from pathlib import Path

import psycopg2
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

BASE = Path(__file__).resolve().parent.parent

load_dotenv(BASE / ".env")


def parametri():
    return {
        "host": os.getenv("DB_HOST", "localhost"),
        "port": os.getenv("DB_PORT", "5432"),
        "dbname": os.getenv("DB_NAME", "academy"),
        "user": os.getenv("DB_USER", "postgres"),
        "password": os.getenv("DB_PASSWORD", "")
    }


def connetti():
    return psycopg2.connect(**parametri())


def crea_engine():
    p = parametri()
    url = URL.create(
        "postgresql+psycopg2",
        username=p["user"],
        password=p["password"],
        host=p["host"],
        port=int(p["port"]),
        database=p["dbname"]
    )
    return create_engine(url)
