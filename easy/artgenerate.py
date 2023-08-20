import random
import discord
from pymongo import MongoClient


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
        self.client = MongoClient("mongodb://localhost:27017")
        self.artdb = self.client.paikitty.artifacts
        self.artifactdb = self.client.paikitty.artifact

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
            dmg = random.uniform(0.02, 0.1)
        if "atk" in stat:
            atk = random.uniform(0.02, 0.1)
        if "def" in stat:
            defi = random.randint(40, 90)
        if " hp" in stat:
            hp = random.randint(150, 240)
        if "element" in stat:
            element = random.choice(self.elements)
            bonus = random.uniform(0.02, 0.1)

        artifact_insert = {
            "uid": member.id,
            "artifact": artifact,
            "type": atype,
            "id": latest + 1,
            "favorite": False,
            "crit rate": rate,
            "crit dmg": dmg,
            "atk": atk,
            "def": defi,
            "hp": hp,
            "element": element,
            "bonus": bonus,
            "equip": None,
            "level": 1,
            "exp": 0,
        }

        return artifact_insert

    def lister(self, name: str, user: int, character: str):
        query = self.artifactdb.find_one(
            {"uid": user, "artifact": name, "equip": character}
        )
        atype = query["type"]
        query2 = self.artdb.find_one({f"{atype}.name": name})
        vals = [
            query2[atype]["emoji"],
            query["id"],
            int(query["crit rate"] * 100),
            int(query["crit dmg"] * 100),
            int(query["atk"] * 100),
            query["def"],
            query["hp"],
            query["element"],
            int(query["bonus"] * 100),
        ]

        return vals
