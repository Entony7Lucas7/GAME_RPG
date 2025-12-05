from dataclasses import dataclass
from typing import Dict
from rpg.systems.dice import roll_damage

@dataclass
class Spell:
    id: str
    name: str
    cost: int     # MP cost
    description: str
    damage_die: str  # ex: "1d10", "2d10"

    def damage(self, caster) -> int:
        int_score = caster.stats.get("INT", 10)
        int_mod = (int_score - 10) // 2
        base = roll_damage(self.damage_die)
        return max(1, base + int_mod)

SPELLBOOK: Dict[str, Spell] = {
    "firebolt": Spell(id="firebolt", name="Firebolt", cost=3, description="Dardo ígneo rápido.", damage_die="1d10"),
    "fireball": Spell(id="fireball", name="Bola de Fogo", cost=7, description="Explosão de chamas.", damage_die="2d10"),
    "ice_shard": Spell(id="ice_shard", name="Fragmento de Gelo", cost=5, description="Projétil gelado.", damage_die="1d8"),
    "minor_heal": Spell(id="minor_heal", name="Cura Menor", cost=4, description="Restaura HP do aliado.", damage_die="0d0"),
}
