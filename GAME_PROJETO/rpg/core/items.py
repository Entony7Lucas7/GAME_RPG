from dataclasses import dataclass, field
from typing import Dict, Any

@dataclass
class Item:
    id: str
    name: str
    description: str = ""
    weight: float = 0.0
    value: int = 0
    properties: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self):
        return {
            "type": self.__class__.__name__,
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "weight": self.weight,
            "value": self.value,
            "properties": self.properties,
        }

@dataclass
class Weapon(Item):
    damage_die: str = "1d6"
    damage_type: str = "Corte"
    rarity: str = "Comum"

    def __post_init__(self):
        self.damage_die = str(self.damage_die)

    def to_dict(self):
        d = super().to_dict()
        d.update({"damage_die": self.damage_die, "damage_type": self.damage_type, "rarity": self.rarity})
        return d

@dataclass
class Armor(Item):
    ac_bonus: int = 0
    rarity: str = "Comum"

    def to_dict(self):
        d = super().to_dict()
        d.update({"ac_bonus": self.ac_bonus, "rarity": self.rarity})
        return d

@dataclass
class Consumable(Item):
    hp_restore: int = 0
    mp_restore: int = 0

    def to_dict(self):
        d = super().to_dict()
        d.update({"hp_restore": self.hp_restore, "mp_restore": self.mp_restore})
        return d
