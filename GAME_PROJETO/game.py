from rpg.core.classes import CLASS_PROFILES
from rpg.core.character import Character
from rpg.core.combat import combat_loop
from rpg.world.encounters import choose_location, encounter
from rpg.world.npcs import create_villager
from rpg.systems.persistence import save_player, load_player
from rpg.core.items import Weapon, Consumable

def build_character_interactive():
    print("=== Criação de Personagem ===")
    name = input("Nome do personagem: ").strip() or "Ronin"

    print("\nEscolha uma classe:")
    profiles = list(CLASS_PROFILES.values())
    for i, p in enumerate(profiles, start=1):
        print(f"{i}. {p.name} - {p.description}")
    try:
        cidx = int(input("Número da classe: ").strip()) - 1
        profile = profiles[cidx]
    except Exception:
        profile = CLASS_PROFILES["Guerreiro"]

    stats = {"STR": 14, "DEX": 12, "CON": 13, "INT": 11, "WIS": 10, "CHA": 10}
    if profile.name == "Mago":
        stats["INT"] = 16
        stats["CON"] = 10
    elif profile.name == "Guerreiro":
        stats["STR"] = 16
        stats["CON"] = 14
    elif profile.name in ("Hunter", "Arqueiro"):
        stats["DEX"] = 16

    player = Character(name=name, class_profile=profile, stats=stats)
    # garantir magias iniciais para mago
    if profile.name == "Mago":
        player.learn_spell("firebolt")
        player.learn_spell("minor_heal")
    # Corrigido: exibir hp_current e hp_max (atributos corretos)
    print(f"\nPersonagem criado: {player.name} ({player.class_profile.name}) HP: {player.hp_current}/{player.hp_max}, AC: {player.ac}")

    return player

def open_shop(player):
    sword = Weapon(id="sw_basic", name="Espada Curta", description="Espada inicial.", damage_die="1d6", damage_type="Corte", value=30)
    potion = Consumable(id="poc_heal", name="Poção de Cura", description="Cura 10 HP", hp_restore=10, value=15)
    shop_items = [sword, potion]
    print("\nLoja — Itens disponíveis:")
    for i, it in enumerate(shop_items, start=1):
        print(f"{i}. {it.name} - Preço: {it.value}g - {it.description}")
    choice = input("Digite o número para comprar ou Enter para sair: ").strip()
    try:
        if not choice:
            print("Saindo da loja.")
            return
        idx = int(choice) - 1
        item = shop_items[idx]
        if player.inventory.gold >= item.value:
            player.inventory.gold -= item.value
            success = player.add_item_to_inventory(item)
            if success:
                print(f"Você comprou: {item.name}. Saldo: {player.inventory.gold}g")
            else:
                print("Inventário cheio. Compra cancelada.")
        else:
            print("Ouro insuficiente.")
    except Exception:
        print("Saindo da loja.")

def show_inventory(player):
    print("\n--- Inventário ---")
    print(f"Ouro: {player.inventory.gold}g")
    items = player.inventory.list_items()
    if not items:
        print("Vazio.")
        return
    for i, it in enumerate(items, start=1):
        print(f"{i}. {it.name} ({it.id}) - {it.description} - Valor: {it.value}g")

def main_loop():
    print("Bem-vindo ao RPG — Sistema finalizado (versão A)")
    choice = input("Carregar jogo? (s/n): ").strip().lower()
    if choice == "s":
        try:
            player = load_player(CLASS_PROFILES, filename="player.json")
            print(f"Bem-vindo de volta, {player.name}!")
        except Exception as e:
            print("Falha ao carregar:", e)
            player = build_character_interactive()
    else:
        player = build_character_interactive()

    villager = create_villager()

    while player.is_alive():
        print("\nMenu:")
        print("1. Explorar (mapa)")
        print("2. Inventário")
        print("3. Loja")
        print("4. Falar com NPC")
        print("5. Salvar jogo")
        print("6. Sair")
        sel = input("Escolha: ").strip()
        if sel == "1":
            loc = choose_location()
            print(f"\nVocê vai para {loc}...")
            enemy = encounter()
            if enemy:
                survived = combat_loop(player, enemy)
                if not survived:
                    print("Você morreu. Fim de jogo.")
                    break
            else:
                print("Exploração tranquila — nenhum inimigo encontrado aqui.")
        elif sel == "2":
            show_inventory(player)
        elif sel == "3":
            open_shop(player)
        elif sel == "4":
            villager.talk(player)
        elif sel == "5":
            save_player(player, filename="player.json")
        elif sel == "6":
            print("Encerrando jogo.")
            break
        else:
            print("Opção inválida.")

if __name__ == "__main__":
    try:
        main_loop()
    except KeyboardInterrupt:
        print("\nJogo interrompido.")
