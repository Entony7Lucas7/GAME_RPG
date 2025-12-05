import random, re

def roll_d20():
    return random.randint(1, 20)

def roll_damage(dice: str) -> int:
    """
    Rola um dado no formato 'NdM', ex: '1d6', '2d10'.
    Retorna 0 se o formato for inválido.
    """
    match = re.match(r"^\s*(\d+)d(\d+)\s*$", str(dice))
    if not match:
        return 0
    num, die = map(int, match.groups())
    return sum(random.randint(1, die) for _ in range(num))
