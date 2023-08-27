import random


class Battle:
    def rejuv(
        self, round: int, hp: int, oghp: int, cons: int, player: str, statement: str
    ):
        if round % 3 == 0:
            statement += f"\n**{player}** activates **Rejuvenation**, healing __{int(oghp*(0.14+(cons*0.07)))} HP__"
            if oghp <= hp + oghp * (0.14 + (cons * 0.07)):
                hp = oghp
            else:
                hp += int(oghp * (0.14 + (cons * 0.07)))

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
            statement += f"\n**{player}** activates **Svalinn**, increasing shield durability by __{int(oghp*(0.14+(cons*0.06)))} DMG__ "
            shield += int(oghp * (0.14 + (cons * 0.06)))

        return shield, statement

    def frostbite(
        self,
        round: int,
        player1: dict,
        player2: dict,
        statement: str,
    ):
        player = player1["player"]
        tplayer = player2["player"]

        if round % 3 == 0:
            if random.random() < 0.18 + (0.09 * player1["cons"]):
                statement += f"\n**{player}** activates **Frostbite**, applying **Freeze** to **{tplayer}**"
                if not bool(player2["freeze"]):
                    player2["freeze"] += 2
                    player2["speed"] = int(player2["speed"] / 2)
                    player2["def"] = int(player2["def"] / 2)
                    if player1["speed"] > player2["speed"]:
                        return player2, player1, statement
                    else:
                        return player1, player2, statement
                else:
                    player2["freeze"] += 2
                    return player1, player2, statement
            else:
                statement += (
                    f"\n**{player}** activates **Frostbite**, but it failed to freeze"
                )
                return player1, player2, statement
        elif bool(player2["freeze"]):
            player2["freeze"] -= 1
            if player2["freeze"] == 0:
                player2["speed"] = player2["speed"] * 2
                player2["def"] = player2["def"] * 2

        return player1, player2, statement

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

    def eclipse(
        self,
        round: int,
        cons: int,
        evade: float,
        player: str,
        player2: str,
        blindness: int,
        statement: str,
    ):
        if round % 5 == 0:
            statement += f"\n**{player}** activates **Eclipse**, inflicting {player2} with **Blindness**"
            evade += float(0.28 + (cons * 0.04))
            blindness += 2
        elif bool(blindness):
            blindness -= 1
            if not bool(blindness):
                evade -= float(0.28 + (cons * 0.04))

        return evade, blindness, statement

    def ignition(
        self,
        round: int,
        cons: int,
        player: str,
        player2: str,
        p2_oghp: int,
        p2_hp: int,
        p2_shield: int,
        p2_ogatk: int,
        burn: int,
        statement: str,
    ):
        if round % 3 == 0:
            if random.random() < 0.18 + (0.09 * cons):
                statement += f"\n**{player}** activates **Ignition**, applying **Burn** to **{player2}**"
                if not bool(burn):
                    burn += 2
                    p2_ogatk = p2_ogatk / 2
                else:
                    burn += 2
            else:
                statement += (
                    f"\n**{player}** activates **Ignition**, but it failed to burn"
                )
        elif bool(burn):
            burn -= 1
            dmg = int(0.06 * p2_oghp)
            if p2_shield >= dmg:
                p2_shield -= dmg
            else:
                p2_hp -= dmg - p2_shield
                p2_shield = 0
            if not bool(burn):
                p2_ogatk = p2_ogatk * 2

        return burn, p2_ogatk, p2_shield, p2_hp, statement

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

    def purification(
        self,
        round: int,
        player: list,
        player2: list,
        statement: str,
    ):
        if round % 6 == 0:
            player1 = player["player"]
            statement += f"\n**{player1}** activates **Purification**, removing all status effects"
            if bool(player["burn"]):
                player["burn"] = 0
                player["ogatk"] = player["ogatk"] * 2
            if bool(player["blindness"]):
                player["blindness"] = 0
                player2["evade"] = 0.05
            if bool(player["freeze"]):
                player["freeze"] = 0
                player["speed"] = player["speed"] * 2
                player["def"] = player["def"] * 2
                if player["speed"] > player2["speed"]:
                    return player2, player, statement

        return player, player2, statement
