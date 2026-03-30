"""
extensions.py — Shared Flask extension instances.
Created here to avoid circular imports between app and models.
"""

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
