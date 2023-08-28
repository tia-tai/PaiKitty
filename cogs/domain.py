import discord
from discord.ext import commands, tasks
from pymongo import MongoClient
from easy.misc import Misc
from easy.element import Element
from easy.comma import Comma
import random
import datetime
from bson.timestamp import Timestamp
import pytz
import time
from easy.interaction import TwoPage_Buttons
from PIL import Image
import requests
import os
import asyncio
from easy.battle import Battle
from easy.artgenerate import Artgenerate


class DomainCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        self.client = MongoClient("mongodb://localhost:27017")
        self.playerdb = self.client.paikitty.player
        self.chardb = self.client.paikitty.characters
        self.characterdb = self.client.paikitty.character
        self.weapondb = self.client.paikitty.weapons
        self.artifactdb = self.client.paikitty.artifact
        self.abildb = self.client.paikitty.ability
        self.domaindb = self.client.paikitty.domain
        self.dbossdb = self.client.paikitty.domboss
        self.artdb = self.client.paikitty.artifacts
        self.timg = self.client.paikitty.teamimg
        self.tribedb = self.client.paikitty.tribe
        self.loot = ["flower", "feather", "hourglass", "goblet", "circlet"]
        self.stat = ["crit rate", "crit dmg", "atk", "def", "hp" "element"]
        self.misc = Misc()
        self.element = Element()
        self.coma = Comma()
        self.bat = Battle()
        self.art = Artgenerate()

    @tasks.loop(minutes=5)
    async def domain_manager(self):
        await self.bot.wait_until_ready()
        timestamp = Timestamp(
            int(datetime.datetime.now(tz=pytz.timezone("US/Eastern")).timestamp())
            - 21600,
            1,
        )
        cboss = self.domaindb.find_one({"role": "boss"})
        if bool(cboss):
            if cboss["summoned"].time <= timestamp.time:
                boss = cboss["boss"]
                level = cboss["level"]
                query = self.dbossdb.find_one({"boss": boss})
                image = query["image"]
                embed = discord.Embed(
                    title="Domain Expired",
                    color=discord.Color.red(),
                    description=f"**Level __{level}__ {boss}** was not defeated in time and disappeared",
                )
                embed.set_thumbnail(url=image)
                cmember = self.domaindb.find({"role": "player"})
                for x in cmember:
                    user = await self.bot.fetch_user(x["uid"])
                    await user.send(embed=embed)
                self.domaindb.delete_one({"role": "boss"})
                self.domaindb.delete_many({"role": "player"})

        cboss = self.domaindb.find_one({"role": "boss"})
        if not bool(cboss):
            bosses = []
            for x in self.dbossdb.find():
                bosses.append(x["boss"])
            cquery = self.dbossdb.find_one({"boss": random.choice(bosses)})
            boss = cquery["boss"]
            level = random.randint(2500, 4500)
            maxhp = int((cquery["hp"] + (cquery["hp"] * 0.1 * level)) * 1000)
            img = cquery["image"]
            ele = cquery["ele"]
            current_Timestamp = Timestamp(
                int(datetime.datetime.now(tz=pytz.timezone("US/Eastern")).timestamp()),
                1,
            )
            insert_domain = {
                "boss": boss,
                "level": level,
                "maxhp": maxhp,
                "summoned": current_Timestamp,
                "role": "boss",
            }
            self.domaindb.insert_one(insert_domain)
            channel = self.bot.get_channel(1134644520798146630)

            ability = cquery["ability"]

            query2 = self.abildb.find_one({"ability": ability})
            ability_des = query2["description"]
            hp = int(cquery["hp"] + (cquery["hp"] * 0.1 * level))
            atk = int(cquery["atk"] + (cquery["atk"] * 0.1 * level))
            defi = int(cquery["def"] + (cquery["def"] * 0.1 * level))
            spe = int(cquery["spe"] + (cquery["spe"] * 0.1 * level))
            drop = cquery["drop"]

            query3 = self.artdb.find_one({"set": drop})
            emoji = query3["flower"]["emoji"]
            gold = 10 * level

            embed = discord.Embed(
                title="New Domain Boss Spawned",
                color=self.element.ele_color(ele),
                description=f"**__Boss:__ Level {level} {boss} {self.element.ele_emo(ele)}**\n**__HP:__ {maxhp} / {maxhp}**",
            )
            embed.add_field(
                name="__Stats:__",
                value=f"**Drops:** \n{drop} {emoji}\nUp to __{gold}__ Painoms 🪙\n**HP:** {hp}\n**ATK:** {atk}\n**DEF:** {defi}\n**SPEED:** {spe}\n**TOTAL:** {hp+atk+defi+spe}\n\n**__Ability:__**\n**{ability}:** {ability_des}",
            )
            embed.set_image(url=img)
            await channel.send(embed=embed)

    @commands.Cog.listener()
    async def on_ready(self):
        self.domain_manager.start()

    @commands.hybrid_group(name="domain", with_app_command=True, aliases=["dm"])
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def domain(self, ctx):
        user = ctx.author.id
        query = self.playerdb.find_one({"uid": user})

        if not bool(query):
            embed = discord.Embed(
                title="Greetings Traveler!",
                color=discord.Color.gold(),
                description="It seems that you are new to the PaiVerse. Use `/start` to begin your adventure",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            bossquery = self.domaindb.find_one({"role": "boss"})
            if not bool(bossquery):
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="There is no avaliable domain currently, please wait for one to spawn",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            else:
                boss = bossquery["boss"]
                cquery = self.dbossdb.find_one({"boss": boss})
                summoned = bossquery["summoned"].time + 21600
                timestamp = Timestamp(
                    int(
                        datetime.datetime.now(
                            tz=pytz.timezone("US/Eastern")
                        ).timestamp()
                    ),
                    1,
                ).time
                leftover = summoned - timestamp
                if leftover < 0:
                    leftover = 0
                timer = ""
                if time.strftime("%H", time.gmtime(leftover)) != "00":
                    timer += time.strftime("%Hh ", time.gmtime(leftover))
                if time.strftime("%M", time.gmtime(leftover)) != "00":
                    timer += time.strftime("%Mm ", time.gmtime(leftover))
                if time.strftime("%S", time.gmtime(leftover)) != "00":
                    timer += time.strftime("%Ss", time.gmtime(leftover))
                level = bossquery["level"]
                realmax = int((cquery["hp"] + (cquery["hp"] * 0.1 * level)) * 1000)
                hp = bossquery["maxhp"]
                img = cquery["image"]
                ele = cquery["ele"]
                query2 = self.domaindb.find_one({"uid": user})
                if not bool(query2):
                    battles = 0
                    dmg = 0
                else:
                    battles = query2["battles"]
                    dmg = query2["dmg"]

                embed = discord.Embed(
                    title="Domain Boss",
                    color=self.element.ele_color(ele),
                    description=f"**__Boss:__ Level {level} {boss} {self.element.ele_emo(ele)}**\n**[{timer} Left]**\n**__HP:__ {hp} / {realmax}**",
                )
                embed.add_field(
                    name="Battle Data:",
                    value=f"**Battles Attempted:** {battles}\n**Damage Dealt:** {dmg}",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                embed.set_image(url=img)
                await ctx.send(embed=embed)

    @domain.command(name="battle", with_app_command=True, aliases=["bt"])
    @commands.cooldown(1, 5, commands.BucketType.user)
    async def battle(self, ctx):
        user = ctx.author.id
        query = self.playerdb.find_one({"uid": user})
        boss = self.domaindb.find_one({"role": "boss"})

        if not bool(query):
            embed = discord.Embed(
                title="Greetings Traveler!",
                color=discord.Color.gold(),
                description="It seems that you are new to the PaiVerse. Use `/start` to begin your adventure",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        elif not bool(boss):
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="There is no avaliable domain currently, please wait for one to spawn",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        elif bool(query["in_wbbt"]):
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="Only **__1__** domain battle allowed at one instance",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            query3 = self.domaindb.find_one({"uid": user})
            if not bool(query3):
                insert_player = {
                    "uid": user,
                    "battles": 0,
                    "dmg": 0,
                    "role": "player",
                }
                self.domaindb.insert_one(insert_player)
            round = 0
            tribe_name = query["tribe"]
            if not bool(tribe_name):
                thp = 1
                tatk = 1
                tdef = 1
                tspe = 1
            else:
                tquery = self.tribedb.find_one({"tribe": tribe_name})
                thp = 1 + (tquery["hp"] * 0.02)
                tatk = 1 + (tquery["atk"] * 0.02)
                tdef = 1 + (tquery["def"] * 0.02)
                tspe = 1 + (tquery["spe"] * 0.02)

            selected = query["seteam"]
            team_name = list(query["team"].keys())[selected - 1]
            team = query["team"][team_name]
            if team == ["Empty", "Empty", "Empty", "Empty"]:
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="Empty teams aren't usable in domain battles. Please set up your team.",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            else:
                self.playerdb.update_one({"uid": user}, {"$set": {"in_wbbt": True}})
                bossquery = self.dbossdb.find_one({"boss": boss["boss"]})
                elements = []
                cons = []
                abilities = []
                hp = 0
                atk = 0
                defe = 0
                speed = 0
                rate = 0
                dmg = 1.0
                lvl = 0
                evos = 0
                div = 0
                real_team = []

                for y in team:
                    cquery = self.chardb.find_one({"character": y})
                    if bool(cquery):
                        query3 = self.characterdb.find_one(
                            {"uid": user, "character": y}
                        )
                        level = query3["level"]
                        con = query3["cons"]
                        weapon = query3["weapon"]
                        evo = query3["evo"]
                        if weapon == "No Weapon":
                            watk = 0
                        else:
                            wquery = self.weapondb.find_one({"weapon": weapon})
                            watk = (
                                wquery["atk"]
                                + (wquery["atk"] * 0.1 * level)
                                + (wquery["atk"] * 0.1 * 150 * (evo - 1))
                            )

                        hp_bonus = 0
                        atk_percent = 1.0
                        def_bonus = 0
                        ele_bonus = 1.0
                        for artifact in query3["artifact"]:
                            if artifact == "Empty":
                                pass
                            else:
                                query4 = self.artifactdb.find_one(
                                    {
                                        "uid": user,
                                        "artifact": artifact,
                                        "equip": y,
                                    }
                                )

                                hp_bonus += query4["hp"]
                                atk_percent += query4["atk"]
                                def_bonus += query4["def"]
                                rate += query4["crit rate"]
                                dmg += query4["crit dmg"]

                                if query4["element"] == cquery["element"]:
                                    ele_bonus += float(query3["bonus"] / 100)

                        hp += (
                            int(
                                (
                                    cquery["hp"]
                                    + (cquery["hp"] * 0.1 * level)
                                    + ((cquery["hp"]) * 0.1 * 150 * (evo - 1))
                                    + hp_bonus
                                )
                                * thp
                            )
                            * 10
                        )
                        atk += int(
                            (
                                (
                                    cquery["atk"]
                                    + (cquery["atk"] * 0.1 * level)
                                    + ((cquery["atk"]) * 0.1 * 150 * (evo - 1))
                                    + watk
                                )
                                * tatk
                            )
                            * ele_bonus
                            * atk_percent
                        )
                        defe += int(
                            (
                                cquery["def"]
                                + (cquery["def"] * 0.1 * level)
                                + ((cquery["def"]) * 0.1 * 150 * (evo - 1))
                                + def_bonus
                            )
                            * tdef
                        )
                        speed += int(
                            (
                                cquery["spe"]
                                + (cquery["spe"] * 0.1 * level)
                                + ((cquery["spe"]) * 0.1 * 150 * (evo - 1))
                            )
                            * tspe
                        )
                        elements.append(cquery["element"])
                        cons.append(con)
                        abilities.append(cquery["ability"])
                        lvl += level
                        div += 1
                        real_team.append(y)
                        evos += evo

                iquery = self.timg.find_one({"top": team, "bottom": [boss["boss"]]})
                if bool(iquery):
                    url = iquery["image"]
                else:
                    image = Image.open(
                        requests.get(
                            self.element.ele_background(bossquery["ele"]),
                            stream=True,
                        ).raw
                    )
                    image = image.resize((1000, 700), Image.LANCZOS)
                    width = 0
                    height = 0
                    teampos = 0
                    for y in team:
                        teampos += 1
                        if y == "Empty":
                            width += 250
                        else:
                            cquery = self.chardb.find_one({"character": y})
                            img = Image.open(
                                requests.get(cquery["image"], stream=True).raw
                            )
                            img = img.resize((250, 350), Image.LANCZOS)
                            image.paste(img, (width, height))
                            width += 250

                        if teampos == 4:
                            width = 375
                            height = 350
                            teampos += 1

                    if teampos == 5:
                        img = Image.open(
                            requests.get(bossquery["image"], stream=True).raw
                        )
                        img = img.resize((250, 350), Image.LANCZOS)
                        image.paste(img, (width, height))

                    image.save(f"./raidmg/{user}.jpg")
                    file = discord.File(fp=f"raidmg/{user}.jpg", filename="image.jpg")
                    channel = self.bot.get_channel(1130292278745890818)
                    theOne = await channel.send(file=file)
                    url = theOne.attachments[0].url
                    os.remove(f"raidmg/{user}.jpg")

                    insert_team = {"top": team, "bottom": [boss["boss"]], "image": url}
                    self.timg.insert_one(insert_team)

                lvl = int(lvl / div)
                evos = int(evos / div)

                boss_name = boss["boss"]
                boss_level = boss["level"]
                boss_element = bossquery["ele"]
                boss_speed = bossquery["spe"] + (bossquery["spe"] * 0.1 * boss_level)
                boss_hp = boss["maxhp"]

                multiplier, boss_multiplier = self.element.team_ele_multiplier(
                    elements, boss_element
                )

                if speed >= boss_speed:
                    # You will be Player 1, Enemy will be player 2
                    p1 = team_name
                    p1_team = real_team
                    p1_oghp = hp
                    p1_hp = p1_oghp
                    p1_ogatk = atk
                    p1_multiplier = multiplier
                    p1_atk = int(p1_ogatk * multiplier)
                    p1_def = int(defe / 6)
                    p1_element = elements
                    p1_evade = 0.05
                    p1_crit = 0.05 + rate
                    p1_shield = 0
                    p1_turns = 0
                    p1_con = cons
                    p1_level = lvl
                    p1_evo = evos
                    p1_abilities = abilities
                    p1_critdmg = dmg

                    player1 = {
                        "player": p1,
                        "team": p1_team,
                        "realhp": p1_oghp,
                        "oghp": p1_oghp,
                        "hp": p1_oghp,
                        "ogatk": p1_ogatk,
                        "multiplier": p1_multiplier,
                        "atk": p1_atk,
                        "def": p1_def,
                        "element": p1_element,
                        "evade": p1_evade,
                        "crit": p1_crit,
                        "shield": p1_shield,
                        "turns": 0,
                        "cons": p1_con,
                        "ability": p1_abilities,
                        "level": p1_level,
                        "evo": p1_evo,
                        "critdmg": p1_critdmg,
                        "speed": speed,
                        "burn": 0,
                        "blindness": 0,
                        "freeze": 0,
                    }

                    p2 = boss_name
                    p2_team = [p2]
                    p2_oghp = boss["maxhp"]
                    p2_hp = boss["maxhp"]
                    p2_realhp = int(
                        (bossquery["hp"] + (bossquery["hp"] * 0.1 * boss_level)) * 10
                    )
                    p2_ogatk = int(
                        bossquery["atk"] + (bossquery["atk"] * 0.1 * boss_level)
                    )
                    p2_multiplier = boss_multiplier
                    p2_atk = int(p2_ogatk * boss_multiplier)
                    p2_def = int(
                        (bossquery["def"] + (bossquery["def"] * 0.1 * boss_level)) / 2
                    )
                    p2_element = [boss_element]
                    p2_evade = 0.05
                    p2_crit = 0.05
                    p2_shield = int(p2_oghp * 0.0005)
                    p2_turns = 0
                    p2_con = [0]
                    p2_level = boss_level
                    p2_evo = 1
                    p2_abilities = [bossquery["ability"]]
                    p2_critdmg = 1

                    player2 = {
                        "player": p2,
                        "team": p2_team,
                        "realhp": p2_realhp,
                        "oghp": p2_oghp,
                        "hp": p2_oghp,
                        "ogatk": p2_ogatk,
                        "multiplier": p2_multiplier,
                        "atk": p2_atk,
                        "def": p2_def,
                        "element": p2_element,
                        "evade": p2_evade,
                        "crit": p2_crit,
                        "shield": p2_shield,
                        "turns": 0,
                        "cons": p2_con,
                        "ability": p2_abilities,
                        "level": p2_level,
                        "evo": p2_evo,
                        "critdmg": p2_critdmg,
                        "speed": boss_speed,
                        "burn": 0,
                        "blindness": 0,
                        "freeze": 0,
                    }
                else:
                    # You will be Player 2, Enemy will be player 1
                    p2 = team_name
                    p2_team = real_team
                    p2_oghp = hp
                    p2_hp = p2_oghp
                    p2_ogatk = atk
                    p2_multiplier = multiplier
                    p2_atk = int(p2_ogatk * multiplier)
                    p2_def = int(defe / 6)
                    p2_element = elements
                    p2_evade = 0.05
                    p2_crit = 0.05 + rate
                    p2_shield = 0
                    p2_turns = 0
                    p2_con = cons
                    p2_level = lvl
                    p2_evo = evos
                    p2_abilities = abilities
                    p2_critdmg = dmg

                    player2 = {
                        "player": p2,
                        "team": p2_team,
                        "realhp": p2_oghp,
                        "oghp": p2_oghp,
                        "hp": p2_oghp,
                        "ogatk": p2_ogatk,
                        "multiplier": p2_multiplier,
                        "atk": p2_atk,
                        "def": p2_def,
                        "element": p2_element,
                        "evade": p2_evade,
                        "crit": p2_crit,
                        "shield": p2_shield,
                        "turns": 0,
                        "cons": p2_con,
                        "ability": p2_abilities,
                        "level": p2_level,
                        "evo": p2_evo,
                        "critdmg": p2_critdmg,
                        "speed": boss_speed,
                        "burn": 0,
                        "blindness": 0,
                        "freeze": 0,
                    }

                    p1 = boss_name
                    p1_team = [p1]
                    p1_oghp = boss["maxhp"]
                    p1_hp = boss["maxhp"]
                    p1_ogatk = int(
                        bossquery["atk"] + (bossquery["atk"] * 0.1 * boss_level)
                    )
                    p1_multiplier = boss_multiplier
                    p1_atk = int(p1_ogatk * boss_multiplier)
                    p1_def = int(
                        (bossquery["def"] + (bossquery["def"] * 0.1 * boss_level)) / 2
                    )
                    p1_element = [boss_element]
                    p1_evade = 0.05
                    p1_crit = 0.1
                    p1_shield = int(p1_oghp * 0.0005)
                    p1_turns = 0
                    p1_con = [0]
                    p1_level = boss_level
                    p1_evo = 1
                    p1_abilities = [bossquery["ability"]]
                    p1_critdmg = 2
                    p1_realhp = int(
                        (bossquery["hp"] + (bossquery["hp"] * 0.1 * boss_level)) * 10
                    )

                    player1 = {
                        "player": p1,
                        "team": p1_team,
                        "realhp": p1_realhp,
                        "oghp": p1_oghp,
                        "hp": p1_oghp,
                        "ogatk": p1_ogatk,
                        "multiplier": p1_multiplier,
                        "atk": p1_atk,
                        "def": p1_def,
                        "element": p1_element,
                        "evade": p1_evade,
                        "crit": p1_crit,
                        "shield": p1_shield,
                        "turns": 0,
                        "cons": p1_con,
                        "ability": p1_abilities,
                        "level": p1_level,
                        "evo": p1_evo,
                        "critdmg": p1_critdmg,
                        "speed": speed,
                        "burn": 0,
                        "blindness": 0,
                        "freeze": 0,
                    }

                embed = discord.Embed(
                    title="The battle has begun!", color=discord.Color.gold()
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                message = await ctx.send(embed=embed)

                # If player's hp reaches <= 0, the battle is over
                while player1["hp"] > 0:
                    round += 1
                    statement = ""

                    player1["atk"] = (
                        int(player1["ogatk"] * player1["multiplier"]) - player2["def"]
                    )
                    if player1["atk"] < player1["ogatk"] * 0.2:
                        player1["atk"] = int(
                            player1["ogatk"] * player1["multiplier"] * 0.2
                        )
                    if random.random() < player1["crit"]:
                        crit = 1
                    else:
                        crit = 0

                    if random.random() < player2["evade"]:
                        evade = 1
                    else:
                        evade = 0

                    for character in player1["team"]:
                        index = player1["team"].index(character)
                        p1_ability = player1["ability"][index]
                        p1_cons = player1["cons"][index]
                        if p1_ability == "Rejuvenation":
                            player1["hp"], statement = self.bat.rejuv(
                                round,
                                player1["hp"],
                                player1["oghp"],
                                p1_cons,
                                player1["player"],
                                statement,
                            )

                        elif p1_ability == "Endeavor":
                            (
                                player1["atk"],
                                player1["ogatk"],
                                player1["hp"],
                                statement,
                            ) = self.bat.endeavor(
                                round,
                                player1["atk"],
                                player1["ogatk"],
                                player1["hp"],
                                player1["realhp"],
                                p1_cons,
                                player1["multiplier"],
                                player2["def"],
                                player1["player"],
                                statement,
                            )

                        elif p1_ability == "Firework":
                            (
                                player2["shield"],
                                player2["hp"],
                                player1["turns"],
                                statement,
                            ) = self.bat.firework(
                                round,
                                player1["ogatk"],
                                p1_cons,
                                player1["turns"],
                                player2["shield"],
                                player2["hp"],
                                player1["player"],
                                player2["player"],
                                statement,
                            )

                        elif p1_ability == "Svalinn":
                            player1["shield"], statement = self.bat.svalinn(
                                round,
                                player1["oghp"],
                                player1["shield"],
                                p1_cons,
                                player1["player"],
                                statement,
                            )

                        elif p1_ability == "Frostbite":
                            player1, player2, statement = self.bat.frostbite(
                                round, player1, player2, statement
                            )

                        elif p1_ability == "Nuke":
                            (
                                player2["shield"],
                                player2["hp"],
                                statement,
                            ) = self.bat.nuke(
                                round,
                                player1["realhp"],
                                p1_cons,
                                player2["shield"],
                                player2["hp"],
                                player1["player"],
                                player2["player"],
                                statement,
                            )

                        elif p1_ability == "Eclipse":
                            (
                                player1["evade"],
                                player2["blindness"],
                                statement,
                            ) = self.bat.eclipse(
                                round,
                                p1_cons,
                                player1["evade"],
                                player1["player"],
                                player2["player"],
                                player2["blindness"],
                                statement,
                            )

                        elif p1_ability == "Ignition":
                            (
                                player2["burn"],
                                player2["ogatk"],
                                player2["shield"],
                                player2["hp"],
                                statement,
                            ) = self.bat.ignition(
                                round,
                                p1_cons,
                                player1["player"],
                                player2["player"],
                                player2["oghp"],
                                player2["hp"],
                                player2["shield"],
                                player2["ogatk"],
                                player2["burn"],
                                statement,
                            )

                        elif p1_ability == "Supercharge":
                            player1["atk"], statement = self.bat.supercharge(
                                round,
                                player1["atk"],
                                player1["ogatk"],
                                p1_cons,
                                player1["player"],
                                statement,
                            )

                        elif p1_ability == "Afterburner":
                            (
                                player1["ogatk"],
                                player1["atk"],
                                statement,
                            ) = self.bat.afterburner(
                                round,
                                player1["atk"],
                                player1["ogatk"],
                                p1_cons,
                                player1["multiplier"],
                                player2["def"],
                                player1["player"],
                                statement,
                            )

                        elif p1_ability == "Purification":
                            player1, player2, statement = self.bat.purification(
                                round, player1, player2, statement
                            )

                    p1 = player1["player"]
                    p2 = player2["player"]
                    atk = player1["atk"]
                    critdmg = player1["critdmg"]

                    if bool(evade):
                        statement = statement + f"\n**{p2}** evaded **{p1}'s** attack"
                    elif bool(crit):
                        if player2["shield"] >= int(player1["atk"] * 1.25 * p1_critdmg):
                            player2["shield"] -= int(player1["atk"] * 1.25 * p1_critdmg)
                        else:
                            player2["hp"] -= (
                                int(player1["atk"] * 1.25 * p1_critdmg)
                                - player2["shield"]
                            )
                            player2["shield"] = 0

                        statement = (
                            statement
                            + f"\n**{p1}** deals __{int(atk *1.25 * critdmg)} DMG__ to **{p2}**. **CRITICAL HIT**"
                        )
                    else:
                        if player2["shield"] >= player1["atk"]:
                            player2["shield"] -= player1["atk"]
                        else:
                            player2["hp"] -= player1["atk"] - player2["shield"]
                            player2["shield"] = 0

                        statement = (
                            statement + f"\n**{p1}** deals __{atk} DMG__ to **{p2}**"
                        )

                    p1_shield = player1["shield"]
                    p2_shield = player2["shield"]
                    p1_evo = player1["evo"]
                    p2_evo = player2["evo"]
                    p1_element = player1["element"]
                    p2_element = player2["element"]
                    p1_level = player1["level"]
                    p2_level = player2["level"]
                    p1_hp = player1["hp"]
                    p2_hp = player2["hp"]
                    p1_oghp = player1["oghp"]
                    p2_oghp = player2["oghp"]

                    p1_emoji = ""
                    p2_emoji = ""
                    for x in p1_element:
                        p1_emoji += self.element.ele_emo(x)
                    for x in p2_element:
                        p2_emoji += self.element.ele_emo(x)

                    embed = discord.Embed(
                        title=f"Round {round}",
                        color=discord.Color.gold(),
                        description=statement,
                    )
                    embed.add_field(
                        name=f"Level {p1_level} __{self.misc.promo_rank(p1_evo)}__ {p1} {p1_emoji}",
                        value=f"**HP:** {p1_hp} / {p1_oghp}\n**Shield:** {p1_shield}",
                    )
                    embed.add_field(
                        name=f"Level {p2_level} __{self.misc.promo_rank(p2_evo)}__ {p2} {p2_emoji}",
                        value=f"**HP:** {p2_hp} / {p2_oghp}\n**Shield:** {p2_shield}",
                    )
                    embed.set_image(url=url)
                    embed.set_author(
                        name=ctx.author.display_name,
                        icon_url=ctx.author.display_avatar,
                    )
                    await message.edit(embed=embed)
                    await asyncio.sleep(2)
                    if round == 11:
                        if p1 == boss["boss"]:
                            player2["hp"] = 0
                        else:
                            player1["hp"] = 0

                    if player2["hp"] > 0:
                        statement = ""
                        player2["atk"] = (
                            int(player2["ogatk"] * player2["multiplier"])
                            - player1["def"]
                        )
                        if player2["atk"] < player2["ogatk"] * 0.2:
                            player2["atk"] = int(
                                player2["ogatk"] * player2["multiplier"] * 0.2
                            )
                        if random.random() < player2["crit"]:
                            crit = 1
                        else:
                            crit = 0

                        if random.random() < player1["evade"]:
                            evade = 1
                        else:
                            evade = 0

                        for character in player2["team"]:
                            index = player2["team"].index(character)
                            p2_ability = player2["ability"][index]
                            p2_cons = player2["cons"][index]

                            if p2_ability == "Rejuvenation":
                                player2["hp"], statement = self.bat.rejuv(
                                    round,
                                    player2["hp"],
                                    player2["oghp"],
                                    p2_cons,
                                    player2["player"],
                                    statement,
                                )

                            elif p2_ability == "Endeavor":
                                (
                                    player2["atk"],
                                    player2["ogatk"],
                                    player2["hp"],
                                    statement,
                                ) = self.bat.endeavor(
                                    round,
                                    player2["atk"],
                                    player2["ogatk"],
                                    player2["hp"],
                                    player2["realhp"],
                                    p2_cons,
                                    player2["multiplier"],
                                    player1["def"],
                                    player2["player"],
                                    statement,
                                )

                            elif p2_ability == "Firework":
                                (
                                    player1["shield"],
                                    player1["hp"],
                                    player2["turns"],
                                    statement,
                                ) = self.bat.firework(
                                    round,
                                    player2["ogatk"],
                                    p2_cons,
                                    player2["turns"],
                                    player1["shield"],
                                    player1["hp"],
                                    player2["player"],
                                    player1["player"],
                                    statement,
                                )

                            elif p2_ability == "Svalinn":
                                player2["shield"], statement = self.bat.svalinn(
                                    round,
                                    player2["oghp"],
                                    player2["shield"],
                                    p2_cons,
                                    player2["player"],
                                    statement,
                                )

                            elif p2_ability == "Frostbite":
                                player2, player1, statement = self.bat.frostbite(
                                    round, player2, player1, statement
                                )

                            elif p2_ability == "Nuke":
                                (
                                    player1["shield"],
                                    player1["hp"],
                                    statement,
                                ) = self.bat.nuke(
                                    round,
                                    player2["realhp"],
                                    p2_cons,
                                    player1["shield"],
                                    player1["hp"],
                                    player2["player"],
                                    player1["player"],
                                    statement,
                                )

                            elif p2_ability == "Eclipse":
                                (
                                    player2["evade"],
                                    player1["blindness"],
                                    statement,
                                ) = self.bat.eclipse(
                                    round,
                                    p2_cons,
                                    player2["evade"],
                                    player2["player"],
                                    player1["player"],
                                    player1["blindness"],
                                    statement,
                                )

                            elif p2_ability == "Ignition":
                                (
                                    player1["burn"],
                                    player1["ogatk"],
                                    player1["shield"],
                                    player1["hp"],
                                    statement,
                                ) = self.bat.ignition(
                                    round,
                                    p2_cons,
                                    player2["player"],
                                    player1["player"],
                                    player1["oghp"],
                                    player1["hp"],
                                    player1["shield"],
                                    player1["ogatk"],
                                    player1["burn"],
                                    statement,
                                )

                            elif p2_ability == "Supercharge":
                                player2["atk"], statement = self.bat.supercharge(
                                    round,
                                    player2["atk"],
                                    player2["ogatk"],
                                    p2_cons,
                                    player2["player"],
                                    statement,
                                )

                            elif p2_ability == "Afterburner":
                                (
                                    player2["ogatk"],
                                    player2["atk"],
                                    statement,
                                ) = self.bat.afterburner(
                                    round,
                                    player2["atk"],
                                    player2["ogatk"],
                                    p2_cons,
                                    player2["multiplier"],
                                    player1["def"],
                                    player2["player"],
                                    statement,
                                )

                            elif p2_ability == "Purification":
                                player2, player1, statement = self.bat.purification(
                                    round, player2, player1, statement
                                )

                        p1 = player1["player"]
                        p2 = player2["player"]
                        atk = player2["atk"]
                        critdmg = player2["critdmg"]

                        if bool(evade):
                            statement = (
                                statement + f"\n**{p1}** evaded **{p2}'s** attack"
                            )
                        elif bool(crit):
                            if player1["shield"] >= int(atk * 1.25 * critdmg):
                                player1["shield"] -= int(atk * 1.25 * critdmg)
                            else:
                                player1["hp"] -= (
                                    int(player2["atk"] * 1.25 * critdmg)
                                    - player1["shield"]
                                )
                                player1["shield"] = 0

                            statement = (
                                statement
                                + f"\n**{p2}** deals __{int(atk *1.25 * critdmg)} DMG__ to **{p1}**. **CRITICAL HIT**"
                            )
                        else:
                            if player1["shield"] >= player2["atk"]:
                                player1["shield"] -= player2["atk"]
                            else:
                                player1["hp"] -= player2["atk"] - player1["shield"]
                                player1["shield"] = 0

                            statement = (
                                statement
                                + f"\n**{p2}** deals __{atk} DMG__ to **{p1}**"
                            )

                        p1_shield = player1["shield"]
                        p2_shield = player2["shield"]
                        p1_evo = player1["evo"]
                        p2_evo = player2["evo"]
                        p1_element = player1["element"]
                        p2_element = player2["element"]
                        p1_level = player1["level"]
                        p2_level = player2["level"]
                        p1_hp = player1["hp"]
                        p2_hp = player2["hp"]
                        p1_oghp = player1["oghp"]
                        p2_oghp = player2["oghp"]

                        p1_emoji = ""
                        p2_emoji = ""
                        for x in p1_element:
                            p1_emoji += self.element.ele_emo(x)
                        for x in p2_element:
                            p2_emoji += self.element.ele_emo(x)

                        embed = discord.Embed(
                            title=f"Round {round}",
                            color=discord.Color.gold(),
                            description=statement,
                        )
                        embed.add_field(
                            name=f"Level {p1_level} __{self.misc.promo_rank(p1_evo)}__ {p1} {p1_emoji}",
                            value=f"**HP:** {p1_hp} / {p1_oghp}\n**Shield:** {p1_shield}",
                        )
                        embed.add_field(
                            name=f"Level {p2_level} __{self.misc.promo_rank(p2_evo)}__ {p2} {p2_emoji}",
                            value=f"**HP:** {p2_hp} / {p2_oghp}\n**Shield:** {p2_shield}",
                        )
                        embed.set_image(url=url)
                        embed.set_author(
                            name=ctx.author.display_name,
                            icon_url=ctx.author.display_avatar,
                        )
                        await message.edit(embed=embed)
                        await asyncio.sleep(2)

                        if round == 11:
                            if p1 == boss["boss"]:
                                player2["hp"] = 0
                            else:
                                player1["hp"] = 0
                    else:
                        gold = random.randint(70, 300)
                        dmg = 0
                        hp = 0
                        query3 = self.domaindb.find_one({"uid": user})
                        cquery = self.dbossdb.find_one({"boss": boss_name})
                        max_hp = int(
                            cquery["hp"] + (cquery["hp"] * 0.1 * boss_level) * 1000
                        )
                        self.playerdb.update_one(
                            {"uid": user},
                            {
                                "$set": {
                                    "in_wbbt": False,
                                    "painom": query["painom"] + gold,
                                }
                            },
                        )
                        if p1 == boss_name:
                            hp = p1_hp
                            dmg = int(boss["maxhp"] - p1_hp)
                            self.domaindb.update_one(
                                {"role": "boss"}, {"$set": {"maxhp": int(p1_hp)}}
                            )
                            battles = query3["battles"]
                            dmgs = query3["dmg"]
                            self.domaindb.update_one(
                                {"uid": user},
                                {"$set": {"battles": battles + 1, "dmg": dmgs + dmg}},
                            )
                        else:
                            hp = p2_hp
                            dmg = int(boss["maxhp"] - p2_hp)
                            self.domaindb.update_one(
                                {"role": "boss"}, {"$set": {"maxhp": int(p2_hp)}}
                            )
                            battles = query3["battles"]
                            dmgs = query3["dmg"]
                            self.domaindb.update_one(
                                {"uid": user},
                                {"$set": {"battles": battles + 1, "dmg": dmgs + dmg}},
                            )

                        embed = discord.Embed(
                            title="Battle Completed!",
                            color=self.element.ele_color(boss_element),
                            description=f"**Boss HP: {hp} / {max_hp} HP**\n\n**Damage Dealt:** {dmg}",
                        )
                        embed.set_thumbnail(url=cquery["image"])
                        embed.set_author(
                            name=ctx.author.display_name,
                            icon_url=ctx.author.display_avatar,
                        )
                        embed.set_footer(text=f"You earned {gold} Painom")
                        await message.edit(embed=embed)
                        break
                else:
                    gold = random.randint(70, 300)
                    dmg = 0
                    hp = 0
                    query3 = self.domaindb.find_one({"uid": user})
                    cquery = self.dbossdb.find_one({"boss": boss_name})
                    max_hp = int(
                        cquery["hp"] + (cquery["hp"] * 0.1 * boss_level) * 1000
                    )
                    self.playerdb.update_one(
                        {"uid": user},
                        {"$set": {"in_wbbt": False, "painom": query["painom"] + gold}},
                    )
                    if p1 == boss_name:
                        hp = p1_hp
                        dmg = int(boss["maxhp"] - p1_hp)
                        self.domaindb.update_one(
                            {"role": "boss"}, {"$set": {"maxhp": int(p1_hp)}}
                        )
                        battles = query3["battles"]
                        dmgs = query3["dmg"]
                        self.domaindb.update_one(
                            {"uid": user},
                            {"$set": {"battles": battles + 1, "dmg": dmgs + dmg}},
                        )
                    else:
                        hp = p2_hp
                        dmg = int(boss["maxhp"] - p2_hp)
                        self.domaindb.update_one(
                            {"role": "boss"}, {"$set": {"maxhp": int(p2_hp)}}
                        )
                        battles = query3["battles"]
                        dmgs = query3["dmg"]
                        self.domaindb.update_one(
                            {"uid": user},
                            {"$set": {"battles": battles + 1, "dmg": dmgs + dmg}},
                        )

                    embed = discord.Embed(
                        title="Battle Completed!",
                        color=self.element.ele_color(boss_element),
                        description=f"**Boss HP: {hp} / {max_hp} HP**\n\n**Damage Dealt:** {dmg}",
                    )
                    embed.set_thumbnail(url=cquery["image"])
                    embed.set_author(
                        name=ctx.author.display_name,
                        icon_url=ctx.author.display_avatar,
                    )
                    embed.set_footer(text=f"You earned {gold} Painom")
                    await message.edit(embed=embed)

                query4 = self.domaindb.find_one({"role": "boss"})
                query5 = self.dbossdb.find_one({"boss": query4["boss"]})
                query6 = self.artdb.find_one({"set": query5["drop"]})
                if query4["maxhp"] <= 0:
                    reward = ""
                    boss = query4["boss"]
                    level = query4["level"]
                    img = query5["image"]
                    realmax = int((query5["hp"] + (query5["hp"] * 0.1 * level)) * 1000)
                    for x in self.domaindb.find({"role": "player"}):
                        member = await self.bot.fetch_user(x["uid"])
                        gold = int((10 * level) * (x["dmg"] / realmax))
                        if gold > 10 * level:
                            gold = 10 * level
                        query = self.playerdb.find_one({"uid": member.id})

                        if x["dmg"] > 1000000:
                            for x in range(4):
                                query7 = self.artifactdb.find(
                                    {"uid": member.id}, limit=1
                                ).sort("id", -1)
                                choice = random.choice(self.loot)
                                prize = query6[choice]["name"]
                                stats = []
                                for x in range(3):
                                    stats.append(random.choice(self.stat))

                                self.artifactdb.insert_one(
                                    self.art.generate(
                                        stats, prize, member, choice, query7[0]["id"]
                                    )
                                )
                                self.playerdb.update_one(
                                    {"uid": member.id},
                                    {"$set": {"painom": query["painom"] + gold}},
                                )
                                reward += f"\n{prize}\n__{gold}__ Painom"
                        elif x["dmg"] > 5000:
                            query7 = self.artifactdb.find(
                                {"uid": member.id}, limit=1
                            ).sort("id", -1)
                            choice = random.choice(self.loot)
                            prize = query6[choice]["name"]
                            stats = []
                            for x in range(3):
                                stats.append(random.choice(self.stat))

                            self.artifactdb.insert_one(
                                self.art.generate(
                                    stats, prize, member, choice, query7[0]["id"]
                                )
                            )
                            self.playerdb.update_one(
                                {"uid": member.id},
                                {"$set": {"painom": query["painom"] + gold}},
                            )
                            reward += f"\n{prize}\n__{gold}__ Painom"
                        else:
                            self.playerdb.update_one(
                                {"uid": member.id},
                                {"$set": {"painom": query["painom"] + gold}},
                            )
                            reward = f"No Drops\n__{gold}__ Painom"

                        embed = discord.Embed(
                            title="Domain Boss Defeated!",
                            color=discord.Color.gold(),
                            description=f"Congratulation Traveler, with your contribution, the **Level __{level}__ {boss}** was destroyed!\n\n**Loot:** \n{reward}",
                        )
                        embed.set_thumbnail(url=img)
                        embed.set_author(
                            name=ctx.author.display_name,
                            icon_url=ctx.author.display_avatar,
                        )
                        await member.send(embed=embed)

                    self.domaindb.delete_many({"role": "player"})
                    self.domaindb.delete_one({"role": "boss"})


async def setup(bot):
    await bot.add_cog(DomainCog(bot))
