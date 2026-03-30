"""
repositories.py — Data-access layer for Tales of Time.

Rewritten to use raw SQL via sqlite3 rather than the SQLAlchemy ORM.
The public interface of every repository class is unchanged — services,
viewmodels, and views require no modification.

Each repository class is responsible for a single entity's persistence
operations (Single Responsibility). New query types can be added without
touching the service or view layer (Open/Closed).
"""

import sqlite3
from datetime import datetime

DB_PATH = "instance/tales_of_time.db"


def _connect() -> sqlite3.Connection:
    """
    Open a connection to the SQLite database.
    row_factory = sqlite3.Row gives dict-style column access on every
    result row (e.g. row["CharacterName"]).
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")   # enforce FK constraints
    return conn


# ── Character ─────────────────────────────────────────────────────────────────

class CharacterRepository:
    @staticmethod
    def _character_id_from_ref(character_ref) -> int:
        if isinstance(character_ref, int):
            return character_ref
        if hasattr(character_ref, "CharacterID"):
            return int(character_ref.CharacterID)
        raise TypeError("character_ref must be an int or object with CharacterID")
    

    def get_all(self) -> list:
        """Return all characters joined to their class, species and alignment."""
        sql = """
            SELECT
                c.CharacterID,
                c.CharacterName,
                c.Level,
                c.ClassID,
                c.SpeciesID,
                c.AlignmentID,
                cc.ClassName,
                s.SpeciesName,
                a.AlignmentName
            FROM Character c
            JOIN CharacterClass cc ON c.ClassID     = cc.ClassID
            JOIN Species        s  ON c.SpeciesID   = s.SpeciesID
            JOIN Alignment      a  ON c.AlignmentID = a.AlignmentID
            ORDER BY c.CharacterName
        """
        with _connect() as conn:
            return conn.execute(sql).fetchall()

    def get_by_id(self, character_id: int) -> sqlite3.Row:
        """Return a single character row (with joined lookup names)."""
        sql = """
            SELECT
                c.CharacterID,
                c.CharacterName,
                c.Level,
                c.ClassID,
                c.SpeciesID,
                c.AlignmentID,
                cc.ClassName,
                s.SpeciesName,
                a.AlignmentName
            FROM Character c
            JOIN CharacterClass cc ON c.ClassID     = cc.ClassID
            JOIN Species        s  ON c.SpeciesID   = s.SpeciesID
            JOIN Alignment      a  ON c.AlignmentID = a.AlignmentID
            WHERE c.CharacterID = ?
        """
        with _connect() as conn:
            row = conn.execute(sql, (character_id,)).fetchone()
        if row is None:
            raise ValueError(f"Character {character_id} not found")
        return row

    def create(self, data: dict) -> sqlite3.Row:
        """Insert a new character and return the created row."""
        sql = """
            INSERT INTO Character (CharacterName, ClassID, SpeciesID, AlignmentID, Level)
            VALUES (?, ?, ?, ?, ?)
        """
        with _connect() as conn:
            cursor = conn.execute(sql, (
                data["CharacterName"],
                data["ClassID"],
                data["SpeciesID"],
                data["AlignmentID"],
                data.get("Level", 1),
            ))
            conn.commit()
            new_id = cursor.lastrowid
        return self.get_by_id(new_id)

    def update(self, character_ref: int, data: dict) -> sqlite3.Row:
        character_id = self._character_id_from_ref(character_ref)
        """Update an existing character's fields."""
        sql = """
            UPDATE Character
            SET CharacterName = ?,
                ClassID       = ?,
                SpeciesID     = ?,
                AlignmentID   = ?,
                Level         = ?
            WHERE CharacterID = ?
        """
        with _connect() as conn:
            conn.execute(sql, (
                data["CharacterName"],
                data["ClassID"],
                data["SpeciesID"],
                data["AlignmentID"],
                data.get("Level", 1),
                character_id,
            ))
            conn.commit()
        return self.get_by_id(character_id)

    def delete(self, character_ref: int) -> None:
        character_id = self._character_id_from_ref(character_ref)
        """Delete a character by ID."""
        with _connect() as conn:
            conn.execute("DELETE FROM Character WHERE CharacterID = ?", (character_id,))
            conn.commit()


# ── Item ──────────────────────────────────────────────────────────────────────

class ItemRepository:
    @staticmethod
    def _item_id_from_ref(item_ref) -> int:
        if isinstance(item_ref, int):
            return item_ref
        if hasattr(item_ref, "ItemID"):
            return int(item_ref.ItemID)
        raise TypeError("item_ref must be an int or object with ItemID")
    

    def get_all(self) -> list:
        sql = """
            SELECT
                i.ItemID,
                i.ItemName,
                i.ItemTypeID,
                i.RarityID,
                it.TypeName,
                r.RarityName
            FROM Item i
            JOIN ItemType it ON i.ItemTypeID = it.ItemTypeID
            JOIN Rarity   r  ON i.RarityID   = r.RarityID
            ORDER BY i.ItemName
        """
        with _connect() as conn:
            return conn.execute(sql).fetchall()

    def get_by_id(self, item_id: int) -> sqlite3.Row:
        sql = """
            SELECT
                i.ItemID,
                i.ItemName,
                i.ItemTypeID,
                i.RarityID,
                it.TypeName,
                r.RarityName
            FROM Item i
            JOIN ItemType it ON i.ItemTypeID = it.ItemTypeID
            JOIN Rarity   r  ON i.RarityID   = r.RarityID
            WHERE i.ItemID = ?
        """
        with _connect() as conn:
            row = conn.execute(sql, (item_id,)).fetchone()
        if row is None:
            raise ValueError(f"Item {item_id} not found")
        return row

    def create(self, data: dict) -> sqlite3.Row:
        sql = """
            INSERT INTO Item (ItemName, ItemTypeID, RarityID)
            VALUES (?, ?, ?)
        """
        with _connect() as conn:
            cursor = conn.execute(sql, (
                data["ItemName"],
                data["ItemTypeID"],
                data["RarityID"],
            ))
            conn.commit()
            new_id = cursor.lastrowid
        return self.get_by_id(new_id)

    def delete(self, item_ref: int) -> None:
        item_id = self._item_id_from_ref(item_ref)
        with _connect() as conn:
            conn.execute("DELETE FROM Item WHERE ItemID = ?", (item_id,))
            conn.commit()


# ── Quest ─────────────────────────────────────────────────────────────────────

class QuestRepository:
    @staticmethod
    def _quest_id_from_ref(quest_ref) -> int:
        if isinstance(quest_ref, int):
            return quest_ref
        if hasattr(quest_ref, "QuestID"):
            return int(quest_ref.QuestID)
        raise TypeError("quest_ref must be an int or object with QuestID")
    

    def get_all(self) -> list:
        sql = """
            SELECT
                q.QuestID,
                q.QuestName,
                q.RegionID,
                q.DifficultyID,
                r.RegionName,
                d.DifficultyName
            FROM Quest q
            JOIN Region     r ON q.RegionID     = r.RegionID
            JOIN Difficulty d ON q.DifficultyID = d.DifficultyID
            ORDER BY q.QuestName
        """
        with _connect() as conn:
            return conn.execute(sql).fetchall()

    def get_by_id(self, quest_id: int) -> sqlite3.Row:
        sql = """
            SELECT
                q.QuestID,
                q.QuestName,
                q.RegionID,
                q.DifficultyID,
                r.RegionName,
                d.DifficultyName
            FROM Quest q
            JOIN Region     r ON q.RegionID     = r.RegionID
            JOIN Difficulty d ON q.DifficultyID = d.DifficultyID
            WHERE q.QuestID = ?
        """
        with _connect() as conn:
            row = conn.execute(sql, (quest_id,)).fetchone()
        if row is None:
            raise ValueError(f"Quest {quest_id} not found")
        return row

    def create(self, data: dict) -> sqlite3.Row:
        sql = """
            INSERT INTO Quest (QuestName, RegionID, DifficultyID)
            VALUES (?, ?, ?)
        """
        with _connect() as conn:
            cursor = conn.execute(sql, (
                data["QuestName"],
                data["RegionID"],
                data["DifficultyID"],
            ))
            conn.commit()
            new_id = cursor.lastrowid
        return self.get_by_id(new_id)

    def delete(self, quest_ref: int) -> None:
        quest_id = self._quest_id_from_ref(quest_ref)
        with _connect() as conn:
            conn.execute("DELETE FROM Quest WHERE QuestID = ?", (quest_id,))
            conn.commit()


# ── Inventory ─────────────────────────────────────────────────────────────────

class InventoryRepository:

    def get_for_character(self, character_id: int) -> list:
        sql = """
            SELECT
                inv.InventoryID,
                inv.CharacterID,
                inv.ItemID,
                inv.Quantity,
                i.ItemName,
                it.TypeName,
                r.RarityName
            FROM Inventory inv
            JOIN Item     i  ON inv.ItemID   = i.ItemID
            JOIN ItemType it ON i.ItemTypeID = it.ItemTypeID
            JOIN Rarity   r  ON i.RarityID   = r.RarityID
            WHERE inv.CharacterID = ?
            ORDER BY i.ItemName
        """
        with _connect() as conn:
            return conn.execute(sql, (character_id,)).fetchall()

    def add_item(self, character_id: int, item_id: int, quantity: int = 1) -> None:
        """
        Add an item to a character's inventory.
        If the item already exists, increment the quantity instead.
        """
        check_sql = """
            SELECT InventoryID, Quantity
            FROM Inventory
            WHERE CharacterID = ? AND ItemID = ?
        """
        with _connect() as conn:
            existing = conn.execute(check_sql, (character_id, item_id)).fetchone()
            if existing:
                conn.execute(
                    "UPDATE Inventory SET Quantity = ? WHERE InventoryID = ?",
                    (existing["Quantity"] + quantity, existing["InventoryID"]),
                )
            else:
                conn.execute(
                    "INSERT INTO Inventory (CharacterID, ItemID, Quantity) VALUES (?, ?, ?)",
                    (character_id, item_id, quantity),
                )
            conn.commit()

    def remove_item(self, inventory_id: int) -> None:
        with _connect() as conn:
            conn.execute("DELETE FROM Inventory WHERE InventoryID = ?", (inventory_id,))
            conn.commit()


# ── CharacterQuest ────────────────────────────────────────────────────────────

class CharacterQuestRepository:

    def get_for_character(self, character_id: int) -> list:
        sql = """
            SELECT
                cq.CharacterQuestID,
                cq.CharacterID,
                cq.QuestID,
                cq.CompletionDate,
                q.QuestName,
                r.RegionName,
                d.DifficultyName
            FROM CharacterQuest cq
            JOIN Quest      q ON cq.QuestID     = q.QuestID
            JOIN Region     r ON q.RegionID     = r.RegionID
            JOIN Difficulty d ON q.DifficultyID = d.DifficultyID
            WHERE cq.CharacterID = ?
            ORDER BY cq.CharacterQuestID
        """
        with _connect() as conn:
            return conn.execute(sql, (character_id,)).fetchall()

    def assign(self, character_id: int, quest_id: int) -> None:
        with _connect() as conn:
            conn.execute(
                "INSERT INTO CharacterQuest (CharacterID, QuestID) VALUES (?, ?)",
                (character_id, quest_id),
            )
            conn.commit()

    def complete(self, cq_id: int) -> None:
        sql = """
            UPDATE CharacterQuest
            SET CompletionDate = ?
            WHERE CharacterQuestID = ?
        """
        with _connect() as conn:
            conn.execute(sql, (datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"), cq_id))
            conn.commit()


# ── Lookup repositories (read-only) ───────────────────────────────────────────

class LookupRepository:
    """Provides read access to all reference / lookup tables."""

    def _fetch(self, sql: str) -> list:
        with _connect() as conn:
            return conn.execute(sql).fetchall()

    def get_classes(self) -> list:
        return self._fetch("SELECT * FROM CharacterClass ORDER BY ClassName")

    def get_species(self) -> list:
        return self._fetch("SELECT * FROM Species ORDER BY SpeciesName")

    def get_alignments(self) -> list:
        return self._fetch("SELECT * FROM Alignment ORDER BY AlignmentName")

    def get_item_types(self) -> list:
        return self._fetch("SELECT * FROM ItemType ORDER BY TypeName")

    def get_rarities(self) -> list:
        return self._fetch("SELECT * FROM Rarity ORDER BY RarityName")

    def get_regions(self) -> list:
        return self._fetch("SELECT * FROM Region ORDER BY RegionName")

    def get_difficulties(self) -> list:
        return self._fetch("SELECT * FROM Difficulty ORDER BY DifficultyName")