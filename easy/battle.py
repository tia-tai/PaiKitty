import random


class Battle:
    def rejuv(
        self, round: int, hp: int, oghp: int, cons: int, player: str, statement: str
    ):
        if round % 3 == 0:
            statement += f"\n**{player}** activates **Rejuvenation**, healing __{int(oghp*(0.14+(cons*0.07)))} HP__"
            if oghp - hp <= oghp * (0.14 + (cons * 0.07)):
                hp = oghp
            else:
                hp += int(oghp * (0.2 + (cons * 0.05)))

        return hp, statement

    def endeavor(
        self,
        round: int,
        atk: int,
        ogatk: int,
        hp: int,
        oghp: int,
        cons: int,
        multiplier: float,
        p2_def: int,
        player: str,
        statement: str,
    ):
        if round % 4 == 0:
            statement += f"\n**{player}** activates **Endeavor**, gaining __{int(ogatk*(0.2+(cons*0.1)))} ATK__ and losing __{int(oghp*(0.2-(cons*0.02)))}__ HP"
            ogatk += int(ogatk * (0.2 + (cons * 0.1)))
            atk = int(ogatk * multiplier) - p2_def
            hp -= int(oghp * (0.2 - (cons * 0.02)))
            if atk < ogatk * 0.2:
                atk = int(ogatk * multiplier * 0.2)

        return atk, ogatk, hp, statement

    def firework(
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
            statement += f"\n**{player}** activates **Firework**, setting up 4 projectiles, doing __{int((ogatk*(0.14+(cons*0.06))))} DMG__ each"
            turns = 4
        elif turns > 0:
            statement += f"\n**{player}** activates **Firework**, dealing __{int((ogatk*(0.14+(cons*0.06))))} DMG__ to **{player2}**"
            turns -= 1
            if p2_shield >= int((ogatk * (0.14 + (cons * 0.06)))):
                p2_shield -= int((ogatk * (0.14 + (cons * 0.06))))
            else:
                p2_hp -= int((ogatk * (0.14 + (cons * 0.06)))) - p2_shield
                p2_shield = 0

        return p2_shield, p2_hp, turns, statement

    def svalinn(
        self, round: int, oghp: int, shield: int, cons: int, player: str, statement: str
    ):
        if round == 1:
            statement += f"\n**{player}** activates **Svalinn**, gaining a __{int(oghp*(0.14+(cons*0.06)))} DMG__ shield"
            shield = int(oghp * (0.14 + (cons * 0.06)))
        elif round % 4 == 0:
            statement += f"\n**{player}** activates **Elemental Shield**, increasing shield strength by __{int(oghp*(0.14+(cons*0.06)))} DMG__ "
            shield += int(oghp * (0.14 + (cons * 0.06)))

        return shield, statement

    # def frostbite(
    #     self,
    #     round: int,
    #     cons: int,
    #     p2_ogatk: int,
    #     player: str,
    #     player2: str,
    #     statement: str,
    # ):
    #     if round % 3 == 0:
    #         statement += f"\n**{player}** activates **Crippling Chill**, decreasing __{int(p2_ogatk*(0.1+(cons*0.05)))} ATK__ from **{player2}**"
    #         p2_ogatk -= int(p2_ogatk * (0.1 + (cons * 0.05)))

    #     return p2_ogatk, statement

    def nuke(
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
            statement += f"\n**{player}** activates **Nuke**, dealing __{int(oghp*(0.4+(cons*0.1)))} DMG__ to **{player2}**"
            if p2_shield >= int(oghp * (0.4 + (cons * 0.1))):
                p2_shield -= int(oghp * (0.4 + (cons * 0.1)))
            else:
                p2_hp -= int(oghp * (0.4 + (cons * 0.1))) - p2_shield
                p2_shield = 0

        return p2_shield, p2_hp, statement

    # def eclipse(
    #     self, round: int, cons: int, evade: float, player: str, statement: str
    # ):
    #     if round % 4 == 0:
    #         statement += f"\n**{player}** activates **Eclipse**, increasing evasion by __{int(5+(cons*5))}%__"
    #         evade += float(0.05 + (cons * 0.05))

    #     return evade, statement

    def supercharge(
        self, round: int, atk: int, ogatk: int, cons: int, player: str, statement: str
    ):
        if round % 5 == 0:
            statement += f"\n**{player}** activates **Supercharge**, gaining __{int(ogatk*(1+(cons*0.25)))} ATK__ for this round"
            atk += int(ogatk * (1 + (cons * 0.25)))

        return atk, statement

    def afterburner(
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
            statement += f"\n**{player}** activates **Afterburner**, gaining __{int(ogatk*(0.75+(cons*0.16)))} ATK__"
            ogatk = ogatk + int(ogatk * (0.75 + (cons * 0.16)))
            atk = int(ogatk * multiplier) - p2_def
            if atk < ogatk * 0.2:
                atk = int(ogatk * multiplier * 0.2)
        else:
            ogatk = ogatk - int(ogatk * (0.05 - (cons * 0.065)))

        return ogatk, atk, statement
