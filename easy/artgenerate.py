import random
import discord


class Artgenerate:
    def __init__(self):
        self.elements = [
            "pyro",
            "cryo",
            "dendro",
            "geo",
            "electro",
            "anemo",
            "photo",
            "shado",
            "hydro",
        ]

    def generate(
        self, stat: list, artifact: str, member: discord.Member, atype: str, latest: int
    ):
        rate = 0
        dmg = 0
        atk = 0
        defi = 0
        hp = 0
        element = None
        bonus = 0

        if "crit rate" in stat:
            rate = random.uniform(0.02, 0.15)
        if "crit dmg" in stat:
            dmg = random.uniform(0.02, 0.2)
        if "atk" in stat:
            atk = random.uniform(0.02, 0.2)
        if "def" in stat:
            defi = random.randint(40, 90)
        if " hp" in stat:
            hp = random.randint(150, 240)
        if "element" in stat:
            element = random.choice(self.elements)
            bonus = random.uniform(0.02, 0.2)

        artifact_insert = {
            "uid": member.id,
            "artifact": artifact,
            "type": atype,
            "id": latest + 1,
            "crit rate": rate,
            "crit dmg": dmg,
            "atk": atk,
            "def": defi,
            "hp": hp,
            "element": element,
            "bonus": bonus,
            "equip": None,
            "level": 1,
        }

        return artifact_insert
