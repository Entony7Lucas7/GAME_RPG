import random
from rpg.world.map import MAP_LOCATIONS
from rpg.core.creatures import spawn_random_creature

def choose_location():
    print("\nMapa — escolha um local:")
    for i, loc in enumerate(MAP_LOCATIONS.keys(), start=1):
        print(f"{i}. {loc}")

    choice = input("Escolha: ").strip()
    try:
        idx = int(choice) - 1
        loc = list(MAP_LOCATIONS.keys())[idx]
        return loc
    except Exception:
        print("Escolha inválida.")
        return choose_location()

def encounter(danger_level=1):
    if random.random() < 0.75:
        return spawn_random_creature(danger_level)
    return None
