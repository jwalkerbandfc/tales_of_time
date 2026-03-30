"""
models.py — SQLAlchemy ORM models for Tales of Time TTRPG database.
Each class maps to exactly one table (Single Responsibility Principle).
"""

from datetime import datetime
from extensions import db

# Helper Functions
def init_database(app=None):
    if app is not None:
        db.init_app(app)
        with app.app_context():
            db.create_all()

# ── Lookup / Reference tables ─────────────────────────────────────────────────

class CharacterClass(db.Model):
    """Stores character classes (e.g. Warrior, Mage)."""
    __tablename__ = "CharacterClass"

    ClassID      = db.Column(db.Integer, primary_key=True, autoincrement=True)
    ClassName    = db.Column(db.String(50), unique=True, nullable=False)
    Description  = db.Column(db.Text, nullable=True)

    characters   = db.relationship("Character", back_populates="character_class")

    def __repr__(self):
        return f"<CharacterClass {self.ClassName}>"


class Species(db.Model):
    """Defines biological origin / race of characters."""
    __tablename__ = "Species"

    SpeciesID   = db.Column(db.Integer, primary_key=True, autoincrement=True)
    SpeciesName = db.Column(db.String(50), unique=True, nullable=False)

    characters  = db.relationship("Character", back_populates="species")

    def __repr__(self):
        return f"<Species {self.SpeciesName}>"


class Alignment(db.Model):
    """Moral / ethical classifications (e.g. Lawful Good, Chaotic Evil)."""
    __tablename__ = "Alignment"

    AlignmentID   = db.Column(db.Integer, primary_key=True, autoincrement=True)
    AlignmentName = db.Column(db.String(50), unique=True, nullable=False)

    characters    = db.relationship("Character", back_populates="alignment")

    def __repr__(self):
        return f"<Alignment {self.AlignmentName}>"


class ItemType(db.Model):
    """Categorises items (e.g. Weapon, Potion, Armor)."""
    __tablename__ = "ItemType"

    ItemTypeID = db.Column(db.Integer, primary_key=True, autoincrement=True)
    TypeName   = db.Column(db.String(50), unique=True, nullable=False)

    items      = db.relationship("Item", back_populates="item_type")

    def __repr__(self):
        return f"<ItemType {self.TypeName}>"


class Rarity(db.Model):
    """Scarcity level of items (e.g. Common, Legendary)."""
    __tablename__ = "Rarity"

    RarityID   = db.Column(db.Integer, primary_key=True, autoincrement=True)
    RarityName = db.Column(db.String(50), unique=True, nullable=False)

    items      = db.relationship("Item", back_populates="rarity")

    def __repr__(self):
        return f"<Rarity {self.RarityName}>"


class Region(db.Model):
    """Geographic locations within the game world."""
    __tablename__ = "Region"

    RegionID   = db.Column(db.Integer, primary_key=True, autoincrement=True)
    RegionName = db.Column(db.String(100), unique=True, nullable=False)

    quests     = db.relationship("Quest", back_populates="region")

    def __repr__(self):
        return f"<Region {self.RegionName}>"


class Difficulty(db.Model):
    """Standardises challenge levels for quests."""
    __tablename__ = "Difficulty"

    DifficultyID   = db.Column(db.Integer, primary_key=True, autoincrement=True)
    DifficultyName = db.Column(db.String(50), unique=True, nullable=False)

    quests         = db.relationship("Quest", back_populates="difficulty")

    def __repr__(self):
        return f"<Difficulty {self.DifficultyName}>"


# ── Core entities ──────────────────────────────────────────────────────────────

class Character(db.Model):
    """Central entity — represents a player character."""
    __tablename__ = "Character"

    CharacterID  = db.Column(db.Integer, primary_key=True, autoincrement=True)
    CharacterName = db.Column(db.String(100), nullable=False)
    ClassID      = db.Column(db.Integer, db.ForeignKey("CharacterClass.ClassID"), nullable=False)
    SpeciesID    = db.Column(db.Integer, db.ForeignKey("Species.SpeciesID"), nullable=False)
    AlignmentID  = db.Column(db.Integer, db.ForeignKey("Alignment.AlignmentID"), nullable=False)
    Level        = db.Column(db.Integer, nullable=False, default=1)

    character_class = db.relationship("CharacterClass", back_populates="characters")
    species         = db.relationship("Species", back_populates="characters")
    alignment       = db.relationship("Alignment", back_populates="characters")
    inventory       = db.relationship("Inventory", back_populates="character", cascade="all, delete-orphan")
    quests          = db.relationship("CharacterQuest", back_populates="character", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Character {self.CharacterName}>"


class Item(db.Model):
    """Defines objects that can be owned or found."""
    __tablename__ = "Item"

    ItemID      = db.Column(db.Integer, primary_key=True, autoincrement=True)
    ItemName    = db.Column(db.String(100), nullable=False)
    ItemTypeID  = db.Column(db.Integer, db.ForeignKey("ItemType.ItemTypeID"), nullable=False)
    RarityID    = db.Column(db.Integer, db.ForeignKey("Rarity.RarityID"), nullable=False)

    item_type   = db.relationship("ItemType", back_populates="items")
    rarity      = db.relationship("Rarity", back_populates="items")
    inventories = db.relationship("Inventory", back_populates="item")

    def __repr__(self):
        return f"<Item {self.ItemName}>"


class Quest(db.Model):
    """Defines missions available in the game world."""
    __tablename__ = "Quest"

    QuestID      = db.Column(db.Integer, primary_key=True, autoincrement=True)
    QuestName    = db.Column(db.String(100), nullable=False)
    RegionID     = db.Column(db.Integer, db.ForeignKey("Region.RegionID"), nullable=False)
    DifficultyID = db.Column(db.Integer, db.ForeignKey("Difficulty.DifficultyID"), nullable=False)

    region       = db.relationship("Region", back_populates="quests")
    difficulty   = db.relationship("Difficulty", back_populates="quests")
    characters   = db.relationship("CharacterQuest", back_populates="quest", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Quest {self.QuestName}>"


# ── Join tables ────────────────────────────────────────────────────────────────

class Inventory(db.Model):
    """Maps items to characters and tracks quantity."""
    __tablename__ = "Inventory"

    InventoryID  = db.Column(db.Integer, primary_key=True, autoincrement=True)
    CharacterID  = db.Column(db.Integer, db.ForeignKey("Character.CharacterID"), nullable=False)
    ItemID       = db.Column(db.Integer, db.ForeignKey("Item.ItemID"), nullable=False)
    Quantity     = db.Column(db.Integer, nullable=False, default=1)

    character    = db.relationship("Character", back_populates="inventory")
    item         = db.relationship("Item", back_populates="inventories")

    def __repr__(self):
        return f"<Inventory CharacterID={self.CharacterID} ItemID={self.ItemID}>"


class CharacterQuest(db.Model):
    """Tracks character progress on specific quests."""
    __tablename__ = "CharacterQuest"

    CharacterQuestID = db.Column(db.Integer, primary_key=True, autoincrement=True)
    CharacterID      = db.Column(db.Integer, db.ForeignKey("Character.CharacterID"), nullable=False)
    QuestID          = db.Column(db.Integer, db.ForeignKey("Quest.QuestID"), nullable=False)
    CompletionDate   = db.Column(db.DateTime, nullable=True)

    character        = db.relationship("Character", back_populates="quests")
    quest            = db.relationship("Quest", back_populates="characters")

    def __repr__(self):
        return f"<CharacterQuest CharacterID={self.CharacterID} QuestID={self.QuestID}>"



