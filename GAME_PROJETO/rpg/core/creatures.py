from dataclasses import dataclass, field
from typing import List
from rpg.core.items import Item, Weapon, Consumable
import random
from rpg.systems.dice import roll_damage

@dataclass
class Creature:
    name: str
    hp: int
    ac: int
    attack_bonus: int
    damage_die: str
    damage_count: int = 1
    xp: int = 10
    description: str = ""
    drops: List[Item] = field(default_factory=list)

    def is_alive(self) -> bool:
        return self.hp > 0

    def attack_roll(self) -> int:
        from rpg.systems.dice import roll_d20
        return roll_d20() + self.attack_bonus

    def deal_damage(self) -> int:
        return roll_damage(self.damage_die)

# exemplo de itens para drops
GOBLIN_DAGGER = Weapon(id="gob_dg", name="Adaga Goblin", description="Uma adaga rudimentar.", damage_die="1d6", damage_type="Perfuração", value=5)
HEAL_POTION = Consumable(id="poc_heal", name="Poção de Cura", description="Recupera vida.", hp_restore=10, value=15)

CREATURE_TEMPLATES = [
    Creature(name="Goblin", hp=8, ac=12, attack_bonus=2, damage_die="1d6", xp=20, description="Pequeno e ágil.", drops=[GOBLIN_DAGGER, HEAL_POTION]),
    Creature(name="Orc Guerreiro", hp=16, ac=13, attack_bonus=3, damage_die="1d8", xp=50, description="Brutal e direto.", drops=[HEAL_POTION]),
    Creature(name="1/2 Ogro", hp=24, ac=11, attack_bonus=4, damage_die="1d10", xp=120, description="Grande e forte.", drops=[]),
    Creature(name="Lobo Selvagem", hp=10, ac=13, attack_bonus=3, damage_die="1d6", xp=25, description="Feroz e rápido.", drops=[HEAL_POTION]),
]

def spawn_random_creature(danger_level: int = 1) -> Creature:
    template = random.choice(CREATURE_TEMPLATES)
    return Creature(
        name=template.name,
        hp=template.hp + (danger_level - 1) * 3,
        ac=template.ac,
        attack_bonus=template.attack_bonus,
        damage_die=template.damage_die,
        damage_count=template.damage_count,
        xp=template.xp,
        description=template.description,
        drops=list(template.drops)
    )
