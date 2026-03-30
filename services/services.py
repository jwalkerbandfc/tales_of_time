"""
services.py — Service layer for Tales of Time.

Services orchestrate one or more repositories and construct ViewModels.
They contain application-level business logic (e.g. inventory stacking,
quest assignment rules) — distinct from both HTTP routing and raw DB access.
"""

from repositories.repositories import (
    CharacterRepository, ItemRepository, QuestRepository,
    InventoryRepository, CharacterQuestRepository, LookupRepository,
)
from viewmodels.viewmodels import (
    CharacterListViewModel, CharacterFormViewModel, CharacterViewModel,
    ItemListViewModel, ItemFormViewModel, ItemViewModel,
    QuestListViewModel, QuestFormViewModel, QuestViewModel,
    InventoryEntryViewModel, CharacterQuestViewModel,
    DashboardViewModel,
)


class CharacterService:
    def __init__(self):
        self._repo   = CharacterRepository()
        self._lookup = LookupRepository()

    def list_characters(self) -> CharacterListViewModel:
        return CharacterListViewModel.from_models(self._repo.get_all())

    def get_character(self, character_id: int) -> CharacterViewModel:
        return CharacterViewModel.from_model(self._repo.get_by_id(character_id))

    def get_form_data(self, character_id: int = None) -> CharacterFormViewModel:
        return CharacterFormViewModel(
            classes    = self._lookup.get_classes(),
            species    = self._lookup.get_species(),
            alignments = self._lookup.get_alignments(),
            character  = self._repo.get_by_id(character_id) if character_id else None,
        )

    def create_character(self, form_data: dict) -> CharacterViewModel:
        character = self._repo.create(form_data)
        return CharacterViewModel.from_model(character)

    def update_character(self, character_id: int, form_data: dict) -> CharacterViewModel:
        character = self._repo.get_by_id(character_id)
        updated   = self._repo.update(character, form_data)
        return CharacterViewModel.from_model(updated)

    def delete_character(self, character_id: int) -> None:
        character = self._repo.get_by_id(character_id)
        self._repo.delete(character)


class ItemService:
    def __init__(self):
        self._repo   = ItemRepository()
        self._lookup = LookupRepository()

    def list_items(self) -> ItemListViewModel:
        return ItemListViewModel.from_models(self._repo.get_all())

    def get_form_data(self) -> ItemFormViewModel:
        return ItemFormViewModel(
            item_types = self._lookup.get_item_types(),
            rarities   = self._lookup.get_rarities(),
        )

    def create_item(self, form_data: dict) -> ItemViewModel:
        item = self._repo.create(form_data)
        return ItemViewModel.from_model(item)

    def delete_item(self, item_id: int) -> None:
        item = self._repo.get_by_id(item_id)
        self._repo.delete(item)


class QuestService:
    def __init__(self):
        self._repo   = QuestRepository()
        self._lookup = LookupRepository()

    def list_quests(self) -> QuestListViewModel:
        return QuestListViewModel.from_models(self._repo.get_all())

    def get_form_data(self) -> QuestFormViewModel:
        return QuestFormViewModel(
            regions      = self._lookup.get_regions(),
            difficulties = self._lookup.get_difficulties(),
        )

    def create_quest(self, form_data: dict) -> QuestViewModel:
        quest = self._repo.create(form_data)
        return QuestViewModel.from_model(quest)

    def delete_quest(self, quest_id: int) -> None:
        quest = self._repo.get_by_id(quest_id)
        self._repo.delete(quest)


class InventoryService:
    def __init__(self):
        self._inv_repo  = InventoryRepository()
        self._item_repo = ItemRepository()
        self._lookup    = LookupRepository()

    def get_inventory(self, character_id: int) -> list:
        entries = self._inv_repo.get_for_character(character_id)
        return [InventoryEntryViewModel.from_model(e) for e in entries]

    def available_items(self):
        return self._item_repo.get_all()

    def add_item(self, character_id: int, item_id: int, quantity: int = 1):
        return self._inv_repo.add_item(character_id, item_id, quantity)

    def remove_item(self, inventory_id: int) -> None:
        self._inv_repo.remove_item(inventory_id)


class QuestProgressService:
    def __init__(self):
        self._cq_repo    = CharacterQuestRepository()
        self._quest_repo = QuestRepository()

    def get_character_quests(self, character_id: int) -> list:
        entries = self._cq_repo.get_for_character(character_id)
        return [CharacterQuestViewModel.from_model(e) for e in entries]

    def available_quests(self):
        return self._quest_repo.get_all()

    def assign_quest(self, character_id: int, quest_id: int):
        return self._cq_repo.assign(character_id, quest_id)

    def complete_quest(self, cq_id: int):
        return self._cq_repo.complete(cq_id)


class DashboardService:
    def __init__(self):
        self._char_repo  = CharacterRepository()
        self._item_repo  = ItemRepository()
        self._quest_repo = QuestRepository()

    def get_dashboard(self) -> DashboardViewModel:
        return DashboardViewModel(
            total_characters = len(self._char_repo.get_all()),
            total_items      = len(self._item_repo.get_all()),
            total_quests     = len(self._quest_repo.get_all()),
        )
