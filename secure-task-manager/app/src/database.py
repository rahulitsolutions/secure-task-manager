import os

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def get_database_url():
    return os.getenv(
        "DATABASE_URL",
        "postgresql://taskuser:taskpassword@localhost:5432/taskdb"
    )
