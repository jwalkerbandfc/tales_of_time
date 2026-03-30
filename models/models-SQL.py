"""
models.py — SQL-based replacement for models-ORM.py
Uses sqlite3 + dataclasses instead of SQLAlchemy ORM.
"""

from dataclasses import dataclass
from typing import Optional
import sqlite3
import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_NAME = os.path.abspath(os.path.join(BASE_DIR, "..", "tales_of_time.db"))


# ── Connection helpers ─────────────────────────────────────────────────────────
def init_database(app=None):
    init_db()


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_connection()
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS CharacterClass (
        ClassID INTEGER PRIMARY KEY AUTOINCREMENT,
        ClassName TEXT NOT NULL UNIQUE,
        Description TEXT
    );

    CREATE TABLE IF NOT EXISTS Species (
        SpeciesID INTEGER PRIMARY KEY AUTOINCREMENT,
        SpeciesName TEXT NOT NULL UNIQUE
    );

    CREATE TABLE IF NOT EXISTS Alignment (
        AlignmentID INTEGER PRIMARY KEY AUTOINCREMENT,
        AlignmentName TEXT NOT NULL UNIQUE
    );

    CREATE TABLE IF NOT EXISTS ItemType (
        ItemTypeID INTEGER PRIMARY KEY AUTOINCREMENT,
        TypeName TEXT NOT NULL UNIQUE
    );

    CREATE TABLE IF NOT EXISTS Rarity (
        RarityID INTEGER PRIMARY KEY AUTOINCREMENT,
        RarityName TEXT NOT NULL UNIQUE
    );

    CREATE TABLE IF NOT EXISTS Region (
        RegionID INTEGER PRIMARY KEY AUTOINCREMENT,
        RegionName TEXT NOT NULL UNIQUE
    );

    CREATE TABLE IF NOT EXISTS Difficulty (
        DifficultyID INTEGER PRIMARY KEY AUTOINCREMENT,
        DifficultyName TEXT NOT NULL UNIQUE
    );

    CREATE TABLE IF NOT EXISTS Character (
        CharacterID INTEGER PRIMARY KEY AUTOINCREMENT,
        CharacterName TEXT NOT NULL,
        ClassID INTEGER NOT NULL,
        SpeciesID INTEGER NOT NULL,
        AlignmentID INTEGER NOT NULL,
        Level INTEGER NOT NULL DEFAULT 1 CHECK (Level >= 1),
        FOREIGN KEY (ClassID) REFERENCES CharacterClass(ClassID),
        FOREIGN KEY (SpeciesID) REFERENCES Species(SpeciesID),
        FOREIGN KEY (AlignmentID) REFERENCES Alignment(AlignmentID)
    );

    CREATE TABLE IF NOT EXISTS Item (
        ItemID INTEGER PRIMARY KEY AUTOINCREMENT,
        ItemName TEXT NOT NULL,
        ItemTypeID INTEGER NOT NULL,
        RarityID INTEGER NOT NULL,
        FOREIGN KEY (ItemTypeID) REFERENCES ItemType(ItemTypeID),
        FOREIGN KEY (RarityID) REFERENCES Rarity(RarityID)
    );

    CREATE TABLE IF NOT EXISTS Quest (
        QuestID INTEGER PRIMARY KEY AUTOINCREMENT,
        QuestName TEXT NOT NULL,
        RegionID INTEGER NOT NULL,
        DifficultyID INTEGER NOT NULL,
        FOREIGN KEY (RegionID) REFERENCES Region(RegionID),
        FOREIGN KEY (DifficultyID) REFERENCES Difficulty(DifficultyID)
    );

    CREATE TABLE IF NOT EXISTS Inventory (
        InventoryID INTEGER PRIMARY KEY AUTOINCREMENT,
        CharacterID INTEGER NOT NULL,
        ItemID INTEGER NOT NULL,
        Quantity INTEGER NOT NULL DEFAULT 1 CHECK (Quantity >= 1),
        FOREIGN KEY (CharacterID) REFERENCES Character(CharacterID) ON DELETE CASCADE,
        FOREIGN KEY (ItemID) REFERENCES Item(ItemID) ON DELETE CASCADE,
        UNIQUE (CharacterID, ItemID)
    );

    CREATE TABLE IF NOT EXISTS CharacterQuest (
        CharacterQuestID INTEGER PRIMARY KEY AUTOINCREMENT,
        CharacterID INTEGER NOT NULL,
        QuestID INTEGER NOT NULL,
        CompletionDate TEXT NULL,
        FOREIGN KEY (CharacterID) REFERENCES Character(CharacterID) ON DELETE CASCADE,
        FOREIGN KEY (QuestID) REFERENCES Quest(QuestID) ON DELETE CASCADE,
        UNIQUE (CharacterID, QuestID)
    );
    """)
    conn.commit()
    conn.close()


# ── Data models ────────────────────────────────────────────────────────────────

@dataclass
class CharacterClass:
    ClassID: Optional[int] = None
    ClassName: str = ""
    Description: Optional[str] = None

    def __repr__(self):
        return f"<CharacterClass {self.ClassName}>"


@dataclass
class Species:
    SpeciesID: Optional[int] = None
    SpeciesName: str = ""

    def __repr__(self):
        return f"<Species {self.SpeciesName}>"


@dataclass
class Alignment:
    AlignmentID: Optional[int] = None
    AlignmentName: str = ""

    def __repr__(self):
        return f"<Alignment {self.AlignmentName}>"


@dataclass
class ItemType:
    ItemTypeID: Optional[int] = None
    TypeName: str = ""

    def __repr__(self):
        return f"<ItemType {self.TypeName}>"


@dataclass
class Rarity:
    RarityID: Optional[int] = None
    RarityName: str = ""

    def __repr__(self):
        return f"<Rarity {self.RarityName}>"


@dataclass
class Region:
    RegionID: Optional[int] = None
    RegionName: str = ""

    def __repr__(self):
        return f"<Region {self.RegionName}>"


@dataclass
class Difficulty:
    DifficultyID: Optional[int] = None
    DifficultyName: str = ""

    def __repr__(self):
        return f"<Difficulty {self.DifficultyName}>"


@dataclass
class Character:
    CharacterID: Optional[int] = None
    CharacterName: str = ""
    ClassID: int = 0
    SpeciesID: int = 0
    AlignmentID: int = 0
    Level: int = 1

    def __repr__(self):
        return f"<Character {self.CharacterName}>"


@dataclass
class Item:
    ItemID: Optional[int] = None
    ItemName: str = ""
    ItemTypeID: int = 0
    RarityID: int = 0

    def __repr__(self):
        return f"<Item {self.ItemName}>"


@dataclass
class Quest:
    QuestID: Optional[int] = None
    QuestName: str = ""
    RegionID: int = 0
    DifficultyID: int = 0

    def __repr__(self):
        return f"<Quest {self.QuestName}>"


@dataclass
class Inventory:
    InventoryID: Optional[int] = None
    CharacterID: int = 0
    ItemID: int = 0
    Quantity: int = 1

    def __repr__(self):
        return f"<Inventory CharacterID={self.CharacterID} ItemID={self.ItemID}>"


@dataclass
class CharacterQuest:
    CharacterQuestID: Optional[int] = None
    CharacterID: int = 0
    QuestID: int = 0
    CompletionDate: Optional[str] = None

    def __repr__(self):
        return f"<CharacterQuest CharacterID={self.CharacterID} QuestID={self.QuestID}>"


# ── Row conversion helpers ─────────────────────────────────────────────────────

def row_to_character_class(row):
    return CharacterClass(row["ClassID"], row["ClassName"], row["Description"])


def row_to_species(row):
    return Species(row["SpeciesID"], row["SpeciesName"])


def row_to_alignment(row):
    return Alignment(row["AlignmentID"], row["AlignmentName"])


def row_to_item_type(row):
    return ItemType(row["ItemTypeID"], row["TypeName"])


def row_to_rarity(row):
    return Rarity(row["RarityID"], row["RarityName"])


def row_to_region(row):
    return Region(row["RegionID"], row["RegionName"])


def row_to_difficulty(row):
    return Difficulty(row["DifficultyID"], row["DifficultyName"])


def row_to_character(row):
    return Character(
        row["CharacterID"],
        row["CharacterName"],
        row["ClassID"],
        row["SpeciesID"],
        row["AlignmentID"],
        row["Level"],
    )


def row_to_item(row):
    return Item(
        row["ItemID"],
        row["ItemName"],
        row["ItemTypeID"],
        row["RarityID"],
    )


def row_to_quest(row):
    return Quest(
        row["QuestID"],
        row["QuestName"],
        row["RegionID"],
        row["DifficultyID"],
    )


def row_to_inventory(row):
    return Inventory(
        row["InventoryID"],
        row["CharacterID"],
        row["ItemID"],
        row["Quantity"],
    )


def row_to_character_quest(row):
    return CharacterQuest(
        row["CharacterQuestID"],
        row["CharacterID"],
        row["QuestID"],
        row["CompletionDate"],
    )