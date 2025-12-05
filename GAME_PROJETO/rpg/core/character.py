from dataclasses import dataclass, field
from typing import Dict, List
from rpg.core.classes import ClassProfile
from rpg.systems.dice import roll_d20, roll_damage
from rpg.core.inventory import Inventory
from rpg.core.spells import SPELLBOOK

def stat_modifier(score: int) -> int:
    return (score - 10) // 2

@dataclass
class Character:
    name: str
    class_profile: ClassProfile
    level: int = 1
    stats: Dict[str, int] = field(default_factory=dict)  # STR, DEX, CON, INT, WIS, CHA
    hp_current: int = 0
    hp_max: int = 0
    mp_current: int = 0
    mp_max: int = 0
    ac: int = 10
    xp: int = 0
    xp_to_next: int = 100
    inventory: Inventory = field(default_factory=Inventory)
    karma: int = 0
    known_spells: List[str] = field(default_factory=list)
    temp_ac_bonus: int = 0  # buff temporário

    def __post_init__(self):
        default = {"STR": 12, "DEX": 12, "CON": 12, "INT": 10, "WIS": 10, "CHA": 10}
        for k, v in default.items():
            self.stats.setdefault(k, v)

        con_mod = stat_modifier(self.stats["CON"])
        # base_hp já vem do class_profile
        self.hp_max = max(1, self.class_profile.base_hp + con_mod)
        self.hp_current = self.hp_max

        self.mp_max = getattr(self.class_profile, "starting_mp", 0)
        self.mp_current = self.mp_max

        self.ac = 10 + stat_modifier(self.stats["DEX"]) + getattr(self.class_profile, "ac_bonus", 0)

    def basic_attack_roll(self, advantage: bool = False) -> int:
        rolls = [roll_d20(), roll_d20()] if advantage else [roll_d20()]
        r = max(rolls) if advantage else rolls[0]
        primary = self.stats.get(self.class_profile.primary_stat, 10)
        return r + stat_modifier(primary)

    def is_alive(self) -> bool:
        return self.hp_current > 0

    def receive_damage(self, amount: int):
        self.hp_current = max(0, self.hp_current - amount)

    def gain_xp(self, amount: int):
        self.xp += amount
        leveled = False
        while self.xp >= self.xp_to_next:
            self.xp -= self.xp_to_next
            self.level_up()
            leveled = True
        return leveled

    def level_up(self):
        self.level += 1
        self.class_profile.base_hp += 1
        self.hp_max = max(1, self.class_profile.base_hp + stat_modifier(self.stats["CON"]))
        self.hp_current = self.hp_max
        self.mp_max += 1
        self.mp_current = self.mp_max
        self.xp_to_next = int(self.xp_to_next * 1.25)

    def learn_spell(self, spell_id: str):
        if spell_id in SPELLBOOK and spell_id not in self.known_spells:
            self.known_spells.append(spell_id)
            return True
        return False

    def cast_spell(self, spell_id: str, target):
        if spell_id not in self.known_spells:
            raise ValueError("Spell unknown")
        spell = SPELLBOOK.get(spell_id)
        if not spell:
            raise ValueError("Spell not found")
        if self.mp_current < spell.cost:
            raise ValueError("MP insuficiente")
        self.mp_current -= spell.cost

        # tratamento especial para cura
        if spell_id == "minor_heal":
            heal_amount = max(1, 6 + stat_modifier(self.stats.get("WIS", 10)))
            if hasattr(target, "hp_current") and hasattr(target, "hp_max"):
                target.hp_current = min(target.hp_max, target.hp_current + heal_amount)
            return {"type": "heal", "amount": heal_amount}

        dmg = spell.damage(self)
        if hasattr(target, "receive_damage"):
            target.receive_damage(dmg)
        elif hasattr(target, "hp_current"):
            target.hp_current = max(0, target.hp_current - dmg)
        return {"type": "damage", "amount": dmg}

    # Inventory proxy
    def add_item_to_inventory(self, item):
        return self.inventory.add_item(item)

    def use_consumable(self, item_id: str):
        item = self.inventory.use_consumable(item_id)
        if item:
            if hasattr(item, "hp_restore") and item.hp_restore:
                self.hp_current = min(self.hp_max, self.hp_current + item.hp_restore)
            if hasattr(item, "mp_restore") and item.mp_restore:
                self.mp_current = min(self.mp_max, self.mp_current + item.mp_restore)
            return True
        return False

    def get_weapon_damage(self) -> str:
        w = self.inventory.equipped_weapon
        return w.damage_die if w else "1d6"

    def get_attack_bonus(self) -> int:
        return (self.stats.get(self.class_profile.primary_stat, 10) - 10) // 2
