from pymongo import MongoClient


class Filter:
    def __init__(self):
        # Establish all filter categories
        self.client = MongoClient("mongodb://localhost:27017")
        self.chardb = self.client.paikitty.characters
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
        self.abilities = [
            "Asclepius\u2019s Blessing",
            "Morax\u2019s Blessing",
            "Fervor",
            "Analytical Eyes",
            "Weapon Mastery",
            "Arrow Rain",
            "Elemental Shield",
            "Ocean\u2019s Pulse",
            "Split Shot",
            "Crippling Chill",
            "Archon\u2019s Might",
            "Dvalin\u2019s Wings",
            "Eternity Seeker",
            "Yaksha\u2019s Madness",
            "Adaptive Armor",
            "Elemental Strike",
        ]
        self.weapon_types = ["sword", "claymore", "catalyst", "polearm", "bow"]
        self.dif = {
            1: "easy",
            2: "hard",
            3: "impossible",
            "e": "easy",
            "h": "hard",
            "i": "impossible",
        }

    def cfilter(self, requirements: str):
        filter = requirements.lower().replace(",", "").split()
        fil_ele = []
        fil_ability = []
        fil_wtype = []

        # Filtering out what element is wanted
        if "-e" in filter:
            for x in filter:
                if x in self.elements:
                    fil_ele.append(x)

        # Filtering out what ability is wanted
        if "-a" in filter:
            for x in filter:
                if x.title() in self.abilities:
                    fil_ability.append(x.title())
                else:
                    index = filter.index(x)
                    if index + 1 < len(filter):
                        ability = (
                            str(x + " " + filter[index + 1])
                            .title()
                            .replace("'S", "\u2019s")
                        )
                        if ability in self.abilities:
                            fil_ability.append(ability)

        # Filtering out what weapon type the character uses
        if "-w" in filter:
            for x in filter:
                if x in self.weapon_types:
                    fil_wtype.append(x)

        # If any of the filters are not full, set them to default, equal to everything
        if not bool(fil_ele):
            fil_ele = self.elements
        if not bool(fil_ability):
            fil_ability = self.abilities
        if not bool(fil_wtype):
            fil_wtype = self.weapon_types

        return fil_ele, fil_ability, fil_wtype

    def raid_filter(self, requirements: str):
        filter = requirements.lower().replace(",", "").split()
        fil_characters = []
        fil_ability = []
        fil_element = []
        fil_difficulty = []

        if "-e" in filter:
            for x in filter:
                if x in self.elements:
                    fil_element.append(x)

        if "-a" in filter:
            for x in filter:
                if x.title() in self.abilities:
                    fil_ability.append(x.title())
                else:
                    index = filter.index(x)
                    if index + 1 < len(filter):
                        ability = (
                            str(x + " " + filter[index + 1])
                            .title()
                            .replace("'S", "\u2019s")
                        )
                        if ability in self.abilities:
                            fil_ability.append(ability)

        if "-c" in filter:
            for x in filter:
                lookup = self.chardb.find_one({"character": x.title()})
                if bool(lookup):
                    fil_characters.append(x.title())
                else:
                    index = filter.index(x)
                    if index + 1 < len(filter):
                        character = str(x + " " + filter[index + 1]).title()
                        lookup = self.chardb.find_one({"character": character})
                        if bool(lookup):
                            fil_characters.append(character)

        if "-d" in filter:
            for x in filter:
                if x == "i":
                    fil_difficulty.append(self.dif[x])
                elif x == "h":
                    fil_difficulty.append(self.dif[x])
                elif x == "e":
                    fil_difficulty.append(self.dif[x])
                else:
                    if x in list(self.dif.values()):
                        fil_difficulty.append(x)

        if not bool(fil_characters):
            fil_characters = []
            for x in self.chardb.find():
                fil_characters.append(x["character"])
        if not bool(fil_element):
            fil_element = self.elements
        if not bool(fil_ability):
            fil_ability = self.abilities
        if not bool(fil_difficulty):
            fil_difficulty = list(self.dif.values())

        return fil_characters, fil_element, fil_ability, fil_difficulty
