import json
from pathlib import Path
from rpg.core.items import Item, Weapon, Armor, Consumable
from rpg.core.character import Character
from rpg.core.classes import CLASS_PROFILES

# save path inside project folder (rpg/saves)
SAVE_PATH = Path(__file__).resolve().parent.parent / "saves"
SAVE_PATH.mkdir(exist_ok=True)

def save_player(player: Character, filename: str = "player.json"):
    data = {
        "name": player.name,
        "class_profile": player.class_profile.name,
        "level": player.level,
        "stats": player.stats,
        "hp_current": player.hp_current,
        "hp_max": player.hp_max,
        "mp_current": player.mp_current,
        "mp_max": player.mp_max,
        "xp": player.xp,
        "karma": player.karma,
        "gold": player.inventory.gold,
        "inventory": [it.to_dict() for it in player.inventory.list_items()],
        "known_spells": player.known_spells,
    }
    with open(SAVE_PATH / filename, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"Jogo salvo em {SAVE_PATH/filename}")

def load_player(class_profiles: dict = CLASS_PROFILES, filename: str = "player.json") -> Character:
    path = SAVE_PATH / filename
    if not path.exists():
        raise FileNotFoundError("Arquivo de save não encontrado.")
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    profile = class_profiles.get(data["class_profile"], list(class_profiles.values())[0])
    player = Character(name=data["name"], class_profile=profile, stats=data.get("stats", {}))
    player.level = data.get("level", 1)
    # set hp/mp after creating character so hp_max is computed
    player.hp_max = data.get("hp_max", player.hp_max)
    player.hp_current = data.get("hp_current", player.hp_max)
    player.mp_max = data.get("mp_max", player.mp_max)
    player.mp_current = data.get("mp_current", player.mp_max)
    player.xp = data.get("xp", 0)
    player.karma = data.get("karma", 0)
    player.inventory.gold = data.get("gold", player.inventory.gold)
    # reconstruct items by type
    inv_items = []
    for it in data.get("inventory", []):
        itype = it.get("type", "Item")
        if itype == "Weapon":
            inv_items.append(Weapon(id=it.get("id",""), name=it.get("name",""), description=it.get("description",""),
                                    damage_die=it.get("damage_die","1d6"), damage_type=it.get("damage_type","Corte"),
                                    value=it.get("value",0)))
        elif itype == "Armor":
            inv_items.append(Armor(id=it.get("id",""), name=it.get("name",""), description=it.get("description",""),
                                   ac_bonus=it.get("ac_bonus",0), value=it.get("value",0)))
        elif itype == "Consumable":
            inv_items.append(Consumable(id=it.get("id",""), name=it.get("name",""), description=it.get("description",""),
                                        hp_restore=it.get("hp_restore",0), mp_restore=it.get("mp_restore",0), value=it.get("value",0)))
        else:
            inv_items.append(Item(id=it.get("id",""), name=it.get("name",""), description=it.get("description",""), value=it.get("value",0)))
    player.inventory.items = inv_items
    player.known_spells = data.get("known_spells", [])
    return player
