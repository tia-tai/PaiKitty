import random


class Battle:
    def __init__(self):
        self.elements = {
            "pyro": ["dendro", "cryo"],
            "electro": ["hydro", "anemo"],
            "hydro": ["pyro"],
            "cryo": ["dendro", "geo"],
            "anemo": ["geo"],
            "geo": ["pyro", "electro"],
            "dendro": ["geo", "hydro"],
            "photo": ["shado"],
            "shado": ["photo"],
        }

    def asclepius_blessing(
        self, round: int, hp: int, oghp: int, cons: int, player: str, statement: str
    ):
        if round % 2 == 0:
            statement += f"\n**{player}** activates **Asclepius\u2019s Blessing**, healing __{int(oghp*(0.2+(cons*0.05)))} HP__"
            if hp / oghp >= 0.2 + (cons * 0.05):
                hp = oghp
            else:
                hp += int(oghp * (0.2 + (cons * 0.05)))

        return hp, statement

    def fervor(
        self,
        round: int,
        atk: int,
        ogatk: int,
        cons: int,
        multiplier: float,
        p2_def: int,
        hp: int,
        oghp: int,
        player: str,
        statement: str,
    ):
        if round == 1:
            ogatk += int(ogatk * (0.1 + (cons * 0.05)))
            atk = int(ogatk * multiplier) - p2_def
            if atk < ogatk * 0.2:
                atk = int(ogatk * multiplier * 0.2)
        elif round % 3 == 0:
            statement += (
                f"\n**{player}** activates **Fervor**, healing __{int(oghp*0.05)} HP__"
            )
            if hp / oghp >= 0.95:
                hp = oghp
            else:
                hp += int(oghp * 0.05)

        return atk, ogatk, hp, statement

    def analytical_eyes(
        self, crit: int, atk: int, cons: int, player: str, statement: str
    ):
        if crit == 1:
            statement += f"\n**{player}** activates **Analytical Eyes**, gaining __{int(atk*(0.5+(cons*0.05)))} ATK__ until the end of the round"
            atk += int(atk * (0.5 + (cons * 0.05)))

        return atk, statement

    def weapon_mastery(
        self,
        round: int,
        atk: int,
        ogatk: int,
        cons: int,
        multiplier: float,
        p2_def: int,
        player: str,
        statement: str,
    ):
        if round % 3 == 0:
            statement += f"\n**{player}** activates **Weapon Mastery**, gaining __{int(ogatk*(1+(cons*0.05)))} ATK__"
            ogatk += int(ogatk * (1 + (cons * 0.05)))
            atk = int(ogatk * multiplier) - p2_def
            if atk < ogatk * 0.2:
                atk = int(ogatk * multiplier * 0.2)

        return atk, ogatk, statement

    def arrow_rain(
        self,
        round: int,
        ogatk: int,
        cons: int,
        turns: int,
        p2_shield: int,
        p2_hp: int,
        player: str,
        player2: str,
        statement: str,
    ):
        if round % 6 == 0:
            statement += f"\n**{player}** activates **Arrow Rain**, charging up 4 shots, doing __{int((ogatk*(2+(cons*0.05)))/4)} DMG__ each"
            turns = 4
        elif turns > 0:
            statement += f"\n**{player}** activates **Arrow Rain**, dealing __{int((ogatk*(2+(cons*0.05)))/4)} DMG__ to **{player2}**"
            turns -= 1
            if p2_shield >= int((ogatk * (2 + (cons * 0.05))) / 4):
                p2_shield -= int((ogatk * (2 + (cons * 0.05))) / 4)
            else:
                p2_hp -= int((ogatk * (2 + (cons * 0.05))) / 4) - p2_shield
                p2_shield = 0

        return p2_shield, p2_hp, turns, statement

    def elemental_shield(
        self, round: int, oghp: int, shield: int, cons: int, player: str, statement: str
    ):
        if round == 1:
            statement += f"\n**{player}** activates **Elemental Shield**, gaining a __{int(oghp*(0.2+(cons*0.05)))} DMG__ shield"
            shield = int(oghp * (0.2 + (cons * 0.05)))
        elif round % 4 == 0:
            statement += f"\n**{player}** activates **Elemental Shield**, increasing shield strength by __{int(oghp*(0.2+(cons*0.05)))} DMG__ "
            shield += int(oghp * (0.2 + (cons * 0.05)))

        return shield, statement

    def split_shot(
        self, round: int, atk: int, player: str, player2: str, statement: str
    ):
        if round % 3 == 0:
            statement += f"\n**{player}** activates **Split Shot**, attacking **{player2}** twice"
            atk = atk * 2

        return atk, statement

    def crippling_chill(
        self,
        round: int,
        cons: int,
        p2_ogatk: int,
        player: str,
        player2: str,
        statement: str,
    ):
        if round % 3 == 0:
            statement += f"\n**{player}** activates **Crippling Chill**, decreasing __{int(p2_ogatk*(0.1+(cons*0.05)))} ATK__ from **{player2}**"
            p2_ogatk -= int(p2_ogatk * (0.1 + (cons * 0.05)))

        return p2_ogatk, statement

    def archon_might(
        self,
        round: int,
        oghp: int,
        cons: int,
        p2_shield: int,
        p2_hp: int,
        player: str,
        player2: str,
        statement: str,
    ):
        if round % 3 == 0:
            statement += f"\n**{player}** activates **Archon\u2019s Might**, dealing __{int(oghp*(0.4+(cons*0.05)))} DMG__ to **{player2}**"
            if p2_shield >= int(oghp * (0.4 + (cons * 0.05))):
                p2_shield -= int(oghp * (0.4 + (cons * 0.05)))
            else:
                p2_hp -= int(oghp * (0.4 + (cons * 0.05))) - p2_shield
                p2_shield = 0

        return p2_shield, p2_hp, statement

    def dvalin_wings(
        self, round: int, cons: int, evade: float, player: str, statement: str
    ):
        if round % 4 == 0:
            statement += f"\n**{player}** activates **Dvalin\u2019s Wings**, increasing evasion by __{int(5+(cons*5))}%__"
            evade += float(0.05 + (cons * 0.05))

        return evade, statement

    def eternity_seeker(
        self, round: int, atk: int, ogatk: int, cons: int, player: str, statement: str
    ):
        if round % 3 == 0:
            statement += f"\n**{player}** activates **Eternity Seeker**, gaining __{int(ogatk*(1.5+(cons*0.2)))} ATK__ for this round"
            atk += int(ogatk * (1.5 + (cons * 0.2)))

        return atk, statement

    def yaksha_madness(
        self,
        round: int,
        atk: int,
        ogatk: int,
        cons: int,
        multiplier: float,
        p2_def: int,
        player: str,
        statement: str,
    ):
        if round == 1:
            statement += f"\n**{player}** activates **Yaksha\u2019s Madness**, gaining __{int(ogatk*(1+(cons*0.15)))} ATK__"
            ogatk = ogatk + int(ogatk * (1 + (cons * 0.15)))
            atk = int(ogatk * multiplier) - p2_def
            if atk < ogatk * 0.2:
                atk = int(ogatk * multiplier * 0.2)
        else:
            ogatk = ogatk - int(ogatk * 0.05)

        return ogatk, atk, statement

    def adaptive_armor(
        self,
        round: int,
        element: str,
        p2_element: str,
        multiplier: float,
        p2_multiplier: float,
        atk: int,
        ogatk: int,
        p2_def: int,
        player: str,
        statement: str,
    ):
        if round == 2:
            statement += f"\n**{player}** activates **Adaptive Armor**, transforming to __{p2_element}__"
            element = p2_element
            multiplier = 1
            p2_multiplier = 1
            atk = int(ogatk * multiplier) - p2_def
            if atk < ogatk * 0.2:
                atk = int(ogatk * multiplier * 0.2)

        return element, p2_element, multiplier, p2_multiplier, atk, statement

    def team_adaptive_armor(
        self,
        round: int,
        element: list,
        p2_element: list,
        multiplier: float,
        p2_multiplier: float,
        atk: int,
        ogatk: int,
        p2_def: int,
        player: str,
        statement: str,
    ):
        if round == 2:
            selected = random.choice(p2_element)
            statement += f"\n**{player}** activates **Adaptive Armor**, transforming to __{selected}__"
            for x in range(len(element)):
                element.pop()
                element.append(selected)
            multiplier = 1
            p2_multiplier = 1
            for ele2 in p2_element:
                for ele in element:
                    if ele in self.elements[ele2]:
                        if ele2 not in self.elements[ele]:
                            multiplier -= 0.075
                            p2_multiplier += 0.125
                        else:
                            multiplier += 0.125
                            p2_multiplier += 0.125
                    elif ele2 in self.elements[ele]:
                        if ele not in self.elements[ele2]:
                            multiplier += 0.125
                            p2_multiplier -= 0.075
                        else:
                            multiplier += 0.125
                            p2_multiplier += 0.125
                    else:
                        p1_multiplier += 0
                        p2_multiplier += 0
            atk = int(ogatk * multiplier) - p2_def
            if atk < ogatk * 0.2:
                atk = int(ogatk * multiplier * 0.2)

        return element, p2_element, multiplier, p2_multiplier, atk, statement

    def elemental_strike(
        self,
        round: int,
        ogatk: int,
        cons: int,
        p2_shield: int,
        p2_hp: int,
        player: str,
        player2: str,
        statement: str,
    ):
        if round % 3 == 0:
            statement += f"\n**{player}** activates **Elemental Strike**, dealing __{int(ogatk*(0.1+(cons*0.05)))} DMG__ to **{player2}**"
            if p2_shield >= int(ogatk * (0.1 + (cons * 0.05))):
                p2_shield -= int(ogatk * (0.1 + (cons * 0.05)))
            else:
                p2_hp -= int(ogatk * (0.1 + (cons * 0.05))) - p2_shield
                p2_shield = 0

        return p2_shield, p2_hp, statement

    def ocean_pulse_crit(
        self,
        round: int,
        hp: int,
        oghp: int,
        cons: int,
        atk: int,
        p2_shield: int,
        player: str,
        statement: str,
    ):
        if round > 1:
            if p2_shield == 0:
                statement += f"\n**{player}** activates **Ocean\u2019s Pulse**, healing __{int(atk*1.25*(0.5+(cons*0.05)))} HP__"
                if hp + int(atk * 1.25 * (0.5 + (cons * 0.05))) >= oghp:
                    hp = oghp
                else:
                    hp += int(atk * 1.25 * (0.5 + (cons * 0.05)))

        return hp, statement

    def ocean_pulse(
        self,
        round: int,
        hp: int,
        oghp: int,
        cons: int,
        atk: int,
        p2_shield: int,
        player: str,
        statement: str,
    ):
        if round > 1:
            if p2_shield == 0:
                statement += f"\n**{player}** activates **Ocean\u2019s Pulse**, healing __{int(atk*(0.5+(cons*0.05)))} HP__"
                if hp + int(atk * (0.5 + (cons * 0.05))) >= oghp:
                    hp = oghp
                else:
                    hp += int(atk * (0.5 + (cons * 0.05)))

        return hp, statement
