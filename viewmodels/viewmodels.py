"""
viewmodels.py — ViewModel layer for Tales of Time.

ViewModels transform raw ORM objects into plain dicts / structures
that templates consume. They also hold form-population data (lookups).

This keeps business-display logic out of both the model and the template
(Separation of Concerns, Single Responsibility).
"""

from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime


# ── Character ─────────────────────────────────────────────────────────────────

@dataclass
class CharacterViewModel:
    character_id:   int
    name:           str
    level:          int
    character_class: str
    species:        str
    alignment:      str

    @classmethod
    def from_model(cls, character) -> "CharacterViewModel":
        return cls(
            character_id    = character.CharacterID,
            name            = character.CharacterName,
            level           = character.Level,
            character_class = character.character_class.ClassName,
            species         = character.species.SpeciesName,
            alignment       = character.alignment.AlignmentName,
        )


@dataclass
class CharacterListViewModel:
    characters: List[CharacterViewModel] = field(default_factory=list)
    total:      int = 0

    @classmethod
    def from_models(cls, characters) -> "CharacterListViewModel":
        vms = [CharacterViewModel.from_model(c) for c in characters]
        return cls(characters=vms, total=len(vms))


@dataclass
class CharacterFormViewModel:
    """Carries the dropdown options needed to render the create / edit form."""
    classes:    list = field(default_factory=list)
    species:    list = field(default_factory=list)
    alignments: list = field(default_factory=list)
    character:  Optional[object] = None   # None = create, ORM obj = edit


# ── Item ──────────────────────────────────────────────────────────────────────

@dataclass
class ItemViewModel:
    item_id:   int
    name:      str
    item_type: str
    rarity:    str

    @classmethod
    def from_model(cls, item) -> "ItemViewModel":
        return cls(
            item_id   = item.ItemID,
            name      = item.ItemName,
            item_type = item.item_type.TypeName,
            rarity    = item.rarity.RarityName,
        )


@dataclass
class ItemListViewModel:
    items: List[ItemViewModel] = field(default_factory=list)
    total: int = 0

    @classmethod
    def from_models(cls, items) -> "ItemListViewModel":
        vms = [ItemViewModel.from_model(i) for i in items]
        return cls(items=vms, total=len(vms))


@dataclass
class ItemFormViewModel:
    item_types: list = field(default_factory=list)
    rarities:   list = field(default_factory=list)


# ── Quest ─────────────────────────────────────────────────────────────────────

@dataclass
class QuestViewModel:
    quest_id:   int
    name:       str
    region:     str
    difficulty: str

    @classmethod
    def from_model(cls, quest) -> "QuestViewModel":
        return cls(
            quest_id   = quest.QuestID,
            name       = quest.QuestName,
            region     = quest.region.RegionName,
            difficulty = quest.difficulty.DifficultyName,
        )


@dataclass
class QuestListViewModel:
    quests: List[QuestViewModel] = field(default_factory=list)
    total:  int = 0

    @classmethod
    def from_models(cls, quests) -> "QuestListViewModel":
        vms = [QuestViewModel.from_model(q) for q in quests]
        return cls(quests=vms, total=len(vms))


@dataclass
class QuestFormViewModel:
    regions:     list = field(default_factory=list)
    difficulties: list = field(default_factory=list)


# ── Inventory ─────────────────────────────────────────────────────────────────

@dataclass
class InventoryEntryViewModel:
    inventory_id: int
    item_name:    str
    item_type:    str
    rarity:       str
    quantity:     int

    @classmethod
    def from_model(cls, inv) -> "InventoryEntryViewModel":
        return cls(
            inventory_id = inv.InventoryID,
            item_name    = inv.item.ItemName,
            item_type    = inv.item.item_type.TypeName,
            rarity       = inv.item.rarity.RarityName,
            quantity     = inv.Quantity,
        )


# ── CharacterQuest ────────────────────────────────────────────────────────────

@dataclass
class CharacterQuestViewModel:
    cq_id:           int
    quest_name:      str
    region:          str
    difficulty:      str
    completion_date: Optional[str]

    @property
    def is_complete(self) -> bool:
        return self.completion_date is not None

    @classmethod
    def from_model(cls, cq) -> "CharacterQuestViewModel":
        return cls(
            cq_id           = cq.CharacterQuestID,
            quest_name      = cq.quest.QuestName,
            region          = cq.quest.region.RegionName,
            difficulty      = cq.quest.difficulty.DifficultyName,
            completion_date = (
                cq.CompletionDate.strftime("%d %b %Y %H:%M")
                if cq.CompletionDate else None
            ),
        )


# ── Dashboard ─────────────────────────────────────────────────────────────────

@dataclass
class DashboardViewModel:
    total_characters: int = 0
    total_items:      int = 0
    total_quests:     int = 0
