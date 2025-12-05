from rpg.systems.dice import roll_d20, roll_damage
from rpg.core.items import Consumable
from typing import Any

def perform_attack(attacker_name: str, attack_roll: int, target_ac: int) -> bool:
    return attack_roll >= target_ac

def combat_loop(player, enemy) -> bool:
    print(f"\nEncontro! Você encontrou um {enemy.name} — {enemy.description}")
    turn = 0
    while player.is_alive() and enemy.is_alive():
        turn += 1
        print(f"\n--- Turno {turn} ---")
        print(f"Vida: {player.hp_current}/{player.hp_max} | MP: {player.mp_current}/{player.mp_max}")
        # enemy may use hp attribute (not hp_current)
        enemy_hp_display = getattr(enemy, "hp", getattr(enemy, "hp_current", 0))
        print(f"Inimigo: {enemy.name} HP: {enemy_hp_display}")

        action = input("Ações: [a]ttacar, [m]agia, [u]sar item, [f]ugir, [d]efender: ").strip().lower()

        if action in ("a", "attacar", "atacar"):
            attack_roll = player.basic_attack_roll()
            print(f"Você rolou ataque: {attack_roll} (d20 + mod)")
            if perform_attack(player.name, attack_roll, enemy.ac):
                damage_die = player.get_weapon_damage()
                damage = max(1, roll_damage(damage_die) + ((player.stats.get(player.class_profile.primary_stat,10)-10)//2))
                print(f"Acertou! Você causa {damage} de dano.")
                # suporta criaturas que usam .hp
                if hasattr(enemy, "receive_damage"):
                    enemy.receive_damage(damage)
                elif hasattr(enemy, "hp"):
                    enemy.hp = max(0, enemy.hp - damage)
            else:
                print("Errou o ataque.")

        elif action in ("m", "magia"):
            if not player.known_spells:
                print("Você não conhece magias.")
            else:
                print("\nMagias conhecidas:")
                for i, s_id in enumerate(player.known_spells, start=1):
                    s = player.known_spells and __import__('rpg.core.spells', fromlist=[None]).SPELLBOOK.get(s_id)
                    # safe access via SPELLBOOK import
                    from rpg.core.spells import SPELLBOOK
                    s = SPELLBOOK.get(s_id)
                    if s:
                        print(f"{i}. {s.name} - Custo MP: {s.cost} - {s.description}")
                choice = input("Número da magia para lançar (ou Enter para cancelar): ").strip()
                if not choice:
                    print("Cancelado.")
                else:
                    try:
                        si = int(choice) - 1
                        spell_id = player.known_spells[si]
                        try:
                            result = player.cast_spell(spell_id, enemy)
                            if result["type"] == "damage":
                                print(f"Magia causou {result['amount']} de dano.")
                            elif result["type"] == "heal":
                                print(f"Magia curou {result['amount']} de HP.")
                        except ValueError as e:
                            print("Falha ao lançar magia:", e)
                    except Exception:
                        print("Escolha inválida.")

        elif action in ("u", "usar"):
            items = player.inventory.list_items()
            consumables = [it for it in items if isinstance(it, Consumable)]
            if not consumables:
                print("Sem consumíveis.")
            else:
                for i, it in enumerate(consumables, start=1):
                    print(f"{i}. {it.name} — HP +{getattr(it,'hp_restore',0)} MP +{getattr(it,'mp_restore',0)}")
                sel = input("Número do item para usar (ou Enter): ").strip()
                if not sel:
                    print("Cancelado.")
                else:
                    try:
                        idx = int(sel) - 1
                        it = consumables[idx]
                        success = player.use_consumable(it.id)
                        if success:
                            print(f"Você usou {it.name}.")
                        else:
                            print("Falha ao usar item.")
                    except Exception:
                        print("Seleção inválida.")

        elif action in ("f", "fugir"):
            flee_roll = roll_d20()
            print(f"Tentativa de fuga: d20 = {flee_roll}")
            if flee_roll >= 11:
                print("Fuga bem-sucedida! Voltando ao mapa.")
                return False
            else:
                print("Fuga falhou! O inimigo tem uma ação de oportunidade.")

        elif action in ("d", "defender"):
            print("Você assume postura defensiva: +2 AC temporário.")
            player.temp_ac_bonus = 2

        else:
            print("Ação inválida, você perde a vez.")

        # Checa se inimigo morreu
        enemy_is_dead = False
        if hasattr(enemy, "hp"):
            if enemy.hp <= 0:
                enemy_is_dead = True
        elif hasattr(enemy, "is_alive"):
            if not enemy.is_alive():
                enemy_is_dead = True

        if enemy_is_dead:
            xp_awarded = getattr(enemy, "xp", 0)
            print(f"Inimigo {enemy.name} derrotado! Você ganha {xp_awarded} XP.")
            leveled = player.gain_xp(xp_awarded)
            if leveled:
                print(f"Parabéns! Você agora é nível {player.level}.")
            if getattr(enemy, "drops", None):
                for drop in enemy.drops:
                    ok = player.add_item_to_inventory(drop)
                    if ok:
                        print(f"Você coletou: {drop.name}")
                    else:
                        print(f"Inventário cheio! {drop.name} ficou no chão.")
            return True

        # Ação inimiga
        if (hasattr(enemy, "is_alive") and enemy.is_alive()) or getattr(enemy, "hp", 1) > 0:
            enemy_roll = enemy.attack_roll()
            target_ac = player.ac + player.temp_ac_bonus
            print(f"{enemy.name} tenta atacar: roll {enemy_roll} vs sua AC {target_ac}")
            if enemy_roll >= target_ac:
                dmg = enemy.deal_damage()
                print(f"O {enemy.name} acerta e causa {dmg} de dano!")
                player.receive_damage(dmg)
                if not player.is_alive():
                    print("Você foi derrotado.")
                    return False
            else:
                print(f"O {enemy.name} errou seu ataque.")

        # reset temporários
        player.temp_ac_bonus = 0

    return player.is_alive()
