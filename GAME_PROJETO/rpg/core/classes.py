from dataclasses import dataclass

@dataclass
class ClassProfile:
    name: str
    base_hp: int
    primary_stat: str
    ac_bonus: int = 0
    description: str = ""
    starting_mp: int = 0

CLASS_PROFILES = {
    "Guerreiro": ClassProfile("Guerreiro", 18, "STR", 2, "Forte no combate corpo-a-corpo.", 4),
    "Mago": ClassProfile("Mago", 10, "INT", 0, "Especialista em magia.", 12),
    "Hunter": ClassProfile("Hunter", 14, "DEX", 1, "Caçador versátil.", 6),
    "Arqueiro": ClassProfile("Arqueiro", 13, "DEX", 1, "Especialista em ataques à distância.", 6),
}
