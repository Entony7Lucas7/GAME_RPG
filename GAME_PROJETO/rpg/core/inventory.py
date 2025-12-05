from typing import List, Optional
from rpg.core.items import Item, Weapon, Armor, Consumable

class Inventory:
    def __init__(self, capacity: int = 50):
        self.items: List[Item] = []
        self.capacity = capacity
        self.equipped_weapon: Optional[Weapon] = None
        self.equipped_armor: Optional[Armor] = None
        self.arrows: int = 0
        self.gold: int = 50

    def add_item(self, item: Item) -> bool:
        if len(self.items) >= self.capacity:
            return False
        self.items.append(item)
        return True

    def remove_item(self, item_id: str) -> bool:
        for i, it in enumerate(self.items):
            if it.id == item_id:
                self.items.pop(i)
                return True
        return False

    def find_item(self, item_id: str):
        for it in self.items:
            if it.id == item_id:
                return it
        return None

    def list_items(self):
        return list(self.items)

    def equip_weapon(self, weapon_id: str) -> bool:
        it = self.find_item(weapon_id)
        if isinstance(it, Weapon):
            self.equipped_weapon = it
            return True
        return False

    def equip_armor(self, armor_id: str) -> bool:
        it = self.find_item(armor_id)
        if isinstance(it, Armor):
            self.equipped_armor = it
            return True
        return False

    def use_consumable(self, consumable_id: str):
        it = self.find_item(consumable_id)
        if isinstance(it, Consumable):
            self.remove_item(consumable_id)
            return it
        return None
