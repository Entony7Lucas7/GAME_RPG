from typing import List, Dict, Callable
from rpg.core.items import Consumable

class DialogueOption:
    def __init__(self, text: str, consequence: Callable = None, next_node: str = None):
        self.text = text
        self.consequence = consequence
        self.next_node = next_node

class DialogueNode:
    def __init__(self, text: str, options: List[DialogueOption]):
        self.text = text
        self.options = options

class NPC:
    def __init__(self, id: str, name: str, dialogue_tree: Dict[str, DialogueNode], shop=None):
        self.id = id
        self.name = name
        self.dialogue_tree = dialogue_tree
        self.shop = shop

    def talk(self, player):
        node_key = "start"
        while node_key:
            node = self.dialogue_tree.get(node_key)
            if node is None:
                break
            print(f"\n{self.name} diz: {node.text}")
            for i, opt in enumerate(node.options, start=1):
                print(f"{i}. {opt.text}")
            choice = input("Escolha: ").strip()
            try:
                idx = int(choice) - 1
                opt = node.options[idx]
            except Exception:
                print("Escolha inválida. Encerrando diálogo.")
                break
            if opt.consequence:
                opt.consequence(player)
            node_key = opt.next_node

# exemplos de consequência
def give_small_reward(player):
    potion = Consumable(id="poc_small", name="Poção Pequena", description="Cura pequena", hp_restore=8, value=8)
    if player.add_item_to_inventory(potion):
        print("NPC entregou uma Poção Pequena.")
    else:
        print("Inventário cheio - NPC não pode te dar o item.")

def punish_player(player):
    player.karma -= 5
    print("A sua honra diminuiu (-5).")

def praise_player(player):
    player.karma += 5
    print("Sua honra aumentou (+5).")

def create_villager():
    dt = {
        "start": DialogueNode(
            text="Obrigado por ajudar nossa aldeia. O que deseja?",
            options=[
                DialogueOption("Peça uma recompensa humilde.", consequence=give_small_reward, next_node=None),
                DialogueOption("Fale sobre o mundo.", consequence=None, next_node="talk_world"),
                DialogueOption("Ameaçe o aldeão.", consequence=punish_player, next_node=None)
            ]
        ),
        "talk_world": DialogueNode(
            text="O mundo mudou muito. Cuide da floresta.",
            options=[
                DialogueOption("Prometa proteger a floresta.", consequence=praise_player, next_node=None),
                DialogueOption("Parta em silêncio.", consequence=None, next_node=None)
            ]
        )
    }
    return NPC(id="villager_01", name="Aldeão", dialogue_tree=dt)
