import discord
from discord.ext import commands
from pymongo import MongoClient
from easy.interaction import TwoPage_Buttons
from easy.misc import Misc
from easy.element import Element
from easy.battle import Battle
from math import sqrt
import random
import asyncio


class RegionCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        self.client = MongoClient("mongodb://localhost:27017")
        self.playerdb = self.client.paikitty.player
        self.chardb = self.client.paikitty.characters
        self.characterdb = self.client.paikitty.character
        self.weapondb = self.client.paikitty.weapons
        self.artifactdb = self.client.paikitty.artifact
        self.regdb = self.client.paikitty.region
        self.mobdb = self.client.paikitty.mob
        self.abildb = self.client.paikitty.ability
        self.tribedb = self.client.paikitty.tribe
        self.misc = Misc()
        self.element = Element()
        self.bat = Battle()

    @commands.hybrid_command(name="region", with_app_command=True, aliases=["rg"])
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def region(self, ctx, region: int = 0):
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
        elif region == 0:
            embed = discord.Embed(
                title="Paikitty.Regions",
                color=discord.Color.gold(),
                description="All the regions/worlds in the Nekoverse are shown below:",
            )
            embed.add_field(name="Region 1", value="Teyvet (Genshin Impact)")
            embed.set_footer(
                text="To travel to different regions, use command `7region {region number}`"
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            embed.set_thumbnail(
                url="https://images-ext-1.discordapp.net/external/nUzg6CnEriXyHzF2ux1sgnOQFcDwxnetX4SUtQO0Rmw/%3Fsize%3D4096/https/cdn.discordapp.com/avatars/902284084741546014/9104d61c1b0933f0adc6a6a5485ec48d.png"
            )
            await ctx.send(embed=embed)
        else:
            query2 = self.regdb.find_one({"region": region})
            if not bool(query2):
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="The region you entered does not seem to exist",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            else:
                if query["max_location"] < float(region):
                    embed = discord.Embed(
                        title="⚠️Command Failed⚠️",
                        color=discord.Color.red(),
                        description="The region you entered is locked",
                    )
                    embed.set_author(
                        name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                    )
                    await ctx.send(embed=embed)
                else:
                    area = float(f"{region}.01")
                    self.playerdb.update_one(
                        {"uid": user}, {"$set": {"location": area}}
                    )

                    name = query2["name"]
                    description = query2["description"]
                    img = query2["image"]

                    embed = discord.Embed(
                        title=name, color=discord.Color.gold(), description=description
                    )
                    embed.set_image(url=img)
                    embed.set_author(
                        name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                    )
                    await ctx.send(embed=embed)

    @commands.hybrid_command(name="area", with_app_command=True, aliases=["ar"])
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def area(self, ctx, floor: str = None):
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
        elif not bool(floor):
            region = str(query["location"])[0]
            query2 = self.regdb.find_one({"region": int(region)})
            region_name = query2["name"]
            img = query2["image"]
            floors = list(query2["floor"].keys())

            composite_floors = [floors[x : x + 10] for x in range(0, len(floors), 10)]
            pages = []

            for elements in composite_floors:
                stuffs = {}
                for element in elements:
                    mob = query2["floor"][element]["boss"]
                    level = query2["floor"][element]["level"]

                    title = f"Area {element}"
                    des = f"**Guardian:** Lvl {level} {mob}"

                    stuffs.update({title: des})

                stuff = list(stuffs.keys())
                embed = discord.Embed(
                    title="Paikitty.Areas",
                    color=discord.Color.gold(),
                    description=f"The areas in **{region_name}** are shown below:",
                )
                for x in stuff:
                    embed.add_field(name=x, value=stuffs[x], inline=False)
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                embed.set_footer(
                    text="To travel to a different area, use command `7area {area number}`"
                )
                embed.set_image(url=img)
                pages.append(embed)

            dex_buttons = TwoPage_Buttons()
            dex_buttons.data = pages
            dex_buttons.author = ctx.author
            await dex_buttons.send(ctx)
        else:
            if floor in ["n", "next"]:
                floor = str(query["location"] + 0.01)
                if floor == "1.1300000000000001":
                    floor = str(1.13)

            region = floor[0]
            query2 = self.regdb.find_one({"region": int(region)})
            max_loc = query["max_location"]

            if floor not in query2["floor"]:
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="The area you entered does not seem to exist",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            elif float(floor) > max_loc:
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="The area you entered is locked",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            else:
                self.playerdb.update_one(
                    {"uid": user}, {"$set": {"location": float(floor)}}
                )

                boss = query2["floor"][floor]["boss"]
                level = query2["floor"][floor]["level"]

                query3 = self.mobdb.find_one({"mob": boss})

                hp = query3["hp"] + (query3["hp"] * 0.1 * level)
                atk = query3["atk"] + (query3["atk"] * 0.1 * level)
                defe = query3["def"] + (query3["def"] * 0.1 * level)
                speed = query3["spe"] + (query3["spe"] * 0.1 * level)
                ability = query3["ability"]

                query4 = self.abildb.find_one({"ability": ability})

                ability_des = query4["description"]
                img = query3["image"]
                ele = query3["ele"]

                embed = discord.Embed(
                    title=f"Area {floor}", color=self.element.ele_color(ele)
                )
                embed.add_field(
                    name=f"Guardian: Lvl {level} {boss}",
                    value=f"**Element:** {ele.title()} {self.element.ele_emo(ele)}\n**HP:** {int(hp)}\n**ATK:** {int(atk)}\n**DEF:** {int(defe)}\n**SPEED:** {int(speed)}\n\n**Ability-**\n**{ability}:** {ability_des}",
                )
                embed.set_thumbnail(url=img)
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)

    @commands.hybrid_command(name="battle", with_app_command=True, aliases=["bt"])
    @commands.cooldown(1, 5, commands.BucketType.user)
    async def battle(self, ctx, amount: int = 1):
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
        elif bool(query["in_bt"]):
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="Only **__1__** battle allowed at one instance",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            tribe_name = query["tribe"]
            if not bool(tribe_name):
                thp = 1
                tatk = 1
                tdef = 1
                tspe = 1
                tpainom = 1
            else:
                tquery = self.tribedb.find_one({"tribe": tribe_name})
                thp = 1 + (tquery["hp"] * 0.02)
                tatk = 1 + (tquery["atk"] * 0.02)
                tdef = 1 + (tquery["def"] * 0.02)
                tspe = 1 + (tquery["spe"] * 0.02)
                tpainom = 1 + (tquery["painom"] * 0.05)

            query2 = self.characterdb.find_one(
                {"uid": user, "character": query["selected"]}
            )
            character = query2["character"]
            level = query2["level"]
            evo = query2["evo"]
            weapon = query2["weapon"]

            cquery = self.chardb.find_one({"character": character})
            ele = cquery["element"]
            img = cquery["image"]

            region = self.regdb.find_one({"region": int(query["location"])})
            boss = region["floor"][str(query["location"])]["boss"]
            boss_level = region["floor"][str(query["location"])]["level"]

            if amount < 1 or amount > 5:
                await ctx.send("Use command like `7battle {1 =< Amount >= 5}`")
            elif amount > 1:
                if query["location"] == query["max_location"]:
                    loc = query["location"]
                    embed = discord.Embed(
                        title="⚠️Command Failed⚠️",
                        color=discord.Color.red(),
                        description=f"You have not unlocked Area **{loc}**",
                    )
                    embed.set_author(
                        name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                    )
                    await ctx.send(embed=embed)
                else:
                    if cquery["ability"] == "Morax\u2019s Blessing":
                        total = int((10 * boss_level * amount) * 1.25 * tpainon)
                    else:
                        total = int(10 * boss_level * amount * tpainom)
                    self.playerdb.update_one(
                        {"uid": user},
                        {
                            "$set": {
                                "painom": query["painom"] + total,
                                "exp": int(query["exp"] + (4 * boss_level * amount)),
                            }
                        },
                    )

                    gain = int(7.5 * boss_level * amount)
                    if gain > 2000:
                        gain = 2000

                    if int(query2["exp"] + gain) >= 300000:
                        self.characterdb.update_one(
                            {"uid": user, "character": character},
                            {"$set": {"exp": 300000}},
                        )
                    else:
                        self.characterdb.update_one(
                            {"uid": user, "character": character},
                            {"$set": {"exp": int(query2["exp"] + gain)}},
                        )

                    embed = discord.Embed(
                        title=f"{ctx.author.display_name} was victorious!",
                        color=discord.Color.gold(),
                        description=f"**Loot:**\n**{total}** Painom\n**{character}** earns **{gain}** EXP\nYou earned **{4 * (boss_level * amount)}** EXP",
                    )
                    embed.set_author(
                        name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                    )
                    embed.set_thumbnail(
                        url="https://images-ext-1.discordapp.net/external/nUzg6CnEriXyHzF2ux1sgnOQFcDwxnetX4SUtQO0Rmw/%3Fsize%3D4096/https/cdn.discordapp.com/avatars/902284084741546014/9104d61c1b0933f0adc6a6a5485ec48d.png"
                    )
                    await ctx.send(embed=embed)

                    # Set The level of the character after each battle
                    query3 = self.characterdb.find_one(
                        {"uid": user, "character": query["selected"]}
                    )
                    query4 = self.playerdb.find_one({"uid": user})
                    if int(sqrt(query3["exp"] / 30)) > query3["level"]:
                        self.characterdb.update_one(
                            {"uid": user, "character": character},
                            {"$set": {"level": int(sqrt(query3["exp"] / 30))}},
                        )
                    if int(sqrt(query4["exp"] / 50)) > query4["level"]:
                        self.playerdb.update_one(
                            {"uid": user},
                            {"$set": {"level": int(sqrt(query4["exp"] / 50))}},
                        )
            else:
                self.playerdb.update_one({"uid": user}, {"$set": {"in_bt": True}})
                mob = self.mobdb.find_one({"mob": boss})
                round = 0

                # Extracting character data from database
                if weapon == "No Weapon":
                    watk = 0
                else:
                    wquery = self.weapondb.find_one({"weapon": weapon})
                    watk = (
                        wquery["atk"]
                        + (wquery["atk"] * 0.1 * level)
                        + (wquery["atk"] * 0.1 * 150 * (evo - 1))
                    )

                speed = (
                    cquery["spe"]
                    + (cquery["spe"] * 0.1 * level)
                    + (int(cquery["spe"]) * 0.1 * 150 * (evo - 1))
                ) * tdef

                # Extracting Enemy Mob database from Region and Mobdb
                boss_element = mob["ele"]
                boss_img = mob["image"]

                boss_speed = mob["spe"] + (mob["spe"] * 0.1 * boss_level)

                # Atk multiplier for elemental weakness
                multiplier, boss_multiplier = self.element.ele_multiplier(
                    ele, boss_element
                )

                hp_bonus = 0
                atk_percent = 1.0
                def_bonus = 0
                ele_bonus = 1.0
                rate = 0
                dmg = 1
                for artifact in query2["artifact"]:
                    if artifact == "Empty":
                        pass
                    else:
                        query3 = self.artifactdb.find_one(
                            {
                                "uid": user,
                                "artifact": artifact,
                                "equip": character,
                            }
                        )

                        hp_bonus += query3["hp"]
                        atk_percent += query3["atk"]
                        def_bonus += query3["def"]
                        rate += query3["crit rate"]
                        dmg += query3["crit dmg"]

                        if query3["element"] == ele:
                            ele_bonus += float(query3["bonus"] / 100)

                if speed >= boss_speed:
                    # You will be Player 1, Enemy will be player 2
                    p1 = character
                    p1_oghp = (
                        int(
                            (
                                (cquery["hp"] + (cquery["hp"] * 0.1 * level))
                                + ((cquery["hp"]) * 0.1 * 150 * (evo - 1))
                                + hp_bonus
                            )
                            * thp
                        )
                        * 10
                    )
                    p1_hp = p1_oghp
                    p1_ogatk = int(
                        (
                            cquery["atk"]
                            + (cquery["atk"] * 0.1 * level)
                            + ((cquery["atk"]) * 0.1 * 150 * (evo - 1))
                            + watk
                        )
                        * ele_bonus
                        * atk_percent
                        * tatk
                    )
                    p1_multiplier = multiplier
                    p1_atk = int(p1_ogatk * multiplier)
                    p1_def = int(
                        (
                            cquery["def"]
                            + (cquery["def"] * 0.1 * level)
                            + ((cquery["def"]) * 0.1 * 150 * (evo - 1))
                            + def_bonus
                        )
                        * tdef
                        / 4
                    )
                    p1_element = ele
                    p1_evade = 0.05
                    p1_crit = 0.05 + rate
                    p1_shield = 0
                    p1_turns = 0
                    p1_cons = query2["cons"]
                    p1_ability = cquery["ability"]
                    p1_level = level
                    p1_evo = evo
                    p1_critdmg = dmg

                    p2 = boss
                    p2_oghp = int((mob["hp"] + (mob["hp"] * 0.1 * boss_level)) * 10)
                    p2_hp = p2_oghp
                    p2_ogatk = int(mob["atk"] + (mob["atk"] * 0.1 * boss_level))
                    p2_multiplier = boss_multiplier
                    p2_atk = int(p2_ogatk * boss_multiplier)
                    p2_def = int((mob["def"] + (mob["def"] * 0.1 * boss_level)) / 4)
                    p2_element = boss_element
                    p2_evade = 0.05
                    p2_crit = 0.05
                    p2_shield = 0
                    p2_turns = 0
                    p2_cons = 0
                    p2_ability = mob["ability"]
                    p2_level = boss_level
                    p2_evo = 1
                    p2_critdmg = 1
                else:
                    # You will be Player 2, Enemy will be player 1
                    p2 = character
                    p2_oghp = (
                        int(
                            (
                                (cquery["hp"] + (cquery["hp"] * 0.1 * level))
                                + ((cquery["hp"]) * 0.1 * 150 * (evo - 1))
                                + hp_bonus
                            )
                            * thp
                        )
                        * 10
                    )
                    p2_hp = p1_oghp
                    p2_ogatk = int(
                        (
                            cquery["atk"]
                            + (cquery["atk"] * 0.1 * level)
                            + ((cquery["atk"]) * 0.1 * 150 * (evo - 1))
                            + watk
                        )
                        * ele_bonus
                        * atk_percent
                        * tatk
                    )
                    p2_multiplier = multiplier
                    p2_atk = int(p1_ogatk * multiplier)
                    p2_def = int(
                        (
                            cquery["def"]
                            + (cquery["def"] * 0.1 * level)
                            + ((cquery["def"]) * 0.1 * 150 * (evo - 1))
                            + def_bonus
                        )
                        * tdef
                        / 4
                    )
                    p2_element = ele
                    p2_evade = 0.05
                    p2_crit = 0.05 + rate
                    p2_shield = 0
                    p2_turns = 0
                    p2_cons = query2["cons"]
                    p2_ability = cquery["ability"]
                    p2_level = level
                    p2_evo = evo
                    p2_critdmg = dmg

                    p1 = boss
                    p1_oghp = int((mob["hp"] + (mob["hp"] * 0.1 * boss_level)) * 10)
                    p1_hp = p1_oghp
                    p1_ogatk = int(mob["atk"] + (mob["atk"] * 0.1 * boss_level))
                    p1_multiplier = boss_multiplier
                    p1_atk = int(p1_ogatk * boss_multiplier)
                    p1_def = int((mob["def"] + (mob["def"] * 0.1 * boss_level)) / 4)
                    p1_element = boss_element
                    p1_evade = 0.05
                    p1_crit = 0.05
                    p1_shield = 0
                    p1_turns = 0
                    p1_cons = 0
                    p1_ability = mob["ability"]
                    p1_level = boss_level
                    p1_evo = 1
                    p1_critdmg = 1

                embed = discord.Embed(
                    title="The battle has begun!", color=discord.Color.gold()
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                message = await ctx.send(embed=embed)

                # If player's hp reaches <= 0, the battle is over
                while p1_hp > 0:
                    round += 1
                    statement = ""

                    p1_atk = int(p1_ogatk * p1_multiplier) - p2_def
                    if p1_atk < p1_ogatk * 0.2:
                        p1_atk = int(p1_ogatk * p1_multiplier * 0.2)
                    if random.random() < p1_crit:
                        crit = 1
                    else:
                        crit = 0

                    if random.random() < p1_evade:
                        evade = 1
                    else:
                        evade = 0

                    if p1_ability == "Asclepius\u2019s Blessing":
                        p1_hp, statement = self.bat.asclepius_blessing(
                            round, p1_hp, p1_oghp, p1_cons, p1, statement
                        )

                    elif p1_ability == "Fervor":
                        p1_atk, p1_ogatk, p1_hp, statement = self.bat.fervor(
                            round,
                            p1_atk,
                            p1_ogatk,
                            p1_cons,
                            p1_multiplier,
                            p2_def,
                            p1_hp,
                            p1_oghp,
                            p1,
                            statement,
                        )

                    elif p1_ability == "Analytical Eyes":
                        p1_atk, statement = self.bat.analytical_eyes(
                            crit, p1_atk, p1_cons, p1, statement
                        )

                    elif p1_ability == "Weapon Mastery":
                        p1_atk, p1_ogatk, statement = self.bat.weapon_mastery(
                            round,
                            p1_atk,
                            p1_ogatk,
                            p1_cons,
                            p1_multiplier,
                            p2_def,
                            p1,
                            statement,
                        )

                    elif p1_ability == "Arrow Rain":
                        p2_shield, p2_hp, p1_turns, statement = self.bat.arrow_rain(
                            round,
                            p1_ogatk,
                            p1_cons,
                            p1_turns,
                            p2_shield,
                            p2_hp,
                            p1,
                            p2,
                            statement,
                        )

                    elif p1_ability == "Elemental Shield":
                        p1_shield, statement = self.bat.elemental_shield(
                            round, p1_oghp, p1_shield, p1_cons, p1, statement
                        )

                    elif p1_ability == "Split Shot":
                        p1_atk, statement = self.bat.split_shot(
                            round, p1_atk, p1, p2, statement
                        )

                    elif p1_ability == "Crippling Chill":
                        p2_ogatk, statement = self.bat.crippling_chill(
                            round, p1_cons, p2_ogatk, p1, p2, statement
                        )

                    elif p1_ability == "Archon\u2019s Might":
                        p2_shield, p2_hp, statement = self.bat.archon_might(
                            round, p1_oghp, p1_cons, p2_shield, p2_hp, p1, p2, statement
                        )

                    elif p1_ability == "Dvalin\u2019s Wings":
                        p1_evade, statement = self.bat.dvalin_wings(
                            round, p1_cons, p1_evade, p1, statement
                        )

                    elif p1_ability == "Eternity Seeker":
                        p1_atk, statement = self.bat.eternity_seeker(
                            round, p1_atk, p1_ogatk, p1_cons, p1, statement
                        )

                    elif p1_ability == "Yaksha\u2019s Madness":
                        p1_ogatk, p1_atk, statement = self.bat.yaksha_madness(
                            round,
                            p1_atk,
                            p1_ogatk,
                            p1_cons,
                            p1_multiplier,
                            p2_def,
                            p1,
                            statement,
                        )

                    elif p1_ability == "Adaptive Armor":
                        (
                            p1_element,
                            p2_element,
                            p1_multiplier,
                            p2_multiplier,
                            p1_atk,
                            statement,
                        ) = self.bat.adaptive_armor(
                            round,
                            p1_element,
                            p2_element,
                            p1_multiplier,
                            p2_multiplier,
                            p1_atk,
                            p1_ogatk,
                            p2_def,
                            p1,
                            statement,
                        )

                    elif p1_ability == "Elemental Strike":
                        p2_shield, p2_hp, statement = self.bat.elemental_strike(
                            round,
                            p1_ogatk,
                            p1_cons,
                            p2_shield,
                            p2_hp,
                            p1,
                            p2,
                            statement,
                        )

                    if bool(evade):
                        statement = statement + f"\n**{p2}** evaded **{p1}'s** attack"
                    elif bool(crit):
                        if p2_shield >= int(p1_atk * 1.25 * p1_critdmg):
                            p2_shield -= int(p1_atk * 1.25 * p1_critdmg)
                        else:
                            p2_hp -= int(p1_atk * 1.25 * p1_critdmg) - p2_shield
                            p2_shield = 0

                        if p1_ability == "Ocean\u2019s Pulse":
                            p1_hp, statement = self.bat.ocean_pulse_crit(
                                round,
                                p1_hp,
                                p1_oghp,
                                p1_cons,
                                p1_atk,
                                p2_shield,
                                p1,
                                statement,
                            )

                        statement = (
                            statement
                            + f"\n**{p1}** deals __{int(p1_atk*1.25 * p1_critdmg)} DMG__ to **{p2}**. **CRITICAL HIT**"
                        )
                    else:
                        if p2_shield >= p1_atk:
                            p2_shield -= p1_atk
                        else:
                            p2_hp -= p1_atk - p2_shield
                            p2_shield = 0

                        if p1_ability == "Ocean\u2019s Pulse":
                            p1_hp, statement = self.bat.ocean_pulse(
                                round,
                                p1_hp,
                                p1_oghp,
                                p1_cons,
                                p1_atk,
                                p2_shield,
                                p1,
                                statement,
                            )

                        statement = (
                            statement + f"\n**{p1}** deals __{p1_atk} DMG__ to **{p2}**"
                        )

                    embed = discord.Embed(
                        title=f"Round {round}",
                        color=discord.Color.gold(),
                        description=statement,
                    )
                    embed.add_field(
                        name=f"Level {p1_level} __{self.misc.promo_rank(p1_evo)}__ {p1} {self.element.ele_emo(p1_element)}",
                        value=f"**HP:** {p1_hp} / {p1_oghp}\n**Shield:** {p1_shield}",
                    )
                    embed.add_field(
                        name=f"Level {p2_level} __{self.misc.promo_rank(p2_evo)}__ {p2} {self.element.ele_emo(p2_element)}",
                        value=f"**HP:** {p2_hp} / {p2_oghp}\n**Shield:** {p2_shield}",
                    )
                    embed.set_thumbnail(url=boss_img)
                    embed.set_image(url=img)
                    embed.set_author(
                        name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                    )
                    await message.edit(embed=embed)
                    await asyncio.sleep(2)

                    if p2_hp > 0:
                        statement = ""

                        p2_atk = int(p2_ogatk * p2_multiplier) - p1_def
                        if p2_atk < p2_ogatk * 0.2:
                            p2_atk = int(p2_ogatk * p2_multiplier * 0.2)
                        if random.random() < p2_crit:
                            crit = 1
                        else:
                            crit = 0

                        if random.random() < p2_evade:
                            evade = 1
                        else:
                            evade = 0

                        if p2_ability == "Asclepius\u2019s Blessing":
                            p2_hp, statement = self.bat.asclepius_blessing(
                                round, p2_hp, p2_oghp, p2_cons, p2, statement
                            )

                        elif p2_ability == "Fervor":
                            p2_atk, p2_ogatk, p2_hp, statement = self.bat.fervor(
                                round,
                                p2_atk,
                                p2_ogatk,
                                p2_cons,
                                p2_multiplier,
                                p1_def,
                                p2_hp,
                                p2_oghp,
                                p2,
                                statement,
                            )

                        elif p2_ability == "Analytical Eyes":
                            p2_atk, statement = self.bat.analytical_eyes(
                                crit, p2_atk, p2_cons, p2, statement
                            )

                        elif p2_ability == "Weapon Mastery":
                            p2_atk, p2_ogatk, statement = self.bat.weapon_mastery(
                                round,
                                p2_atk,
                                p2_ogatk,
                                p2_cons,
                                p2_multiplier,
                                p1_def,
                                p2,
                                statement,
                            )

                        elif p2_ability == "Arrow Rain":
                            p1_shield, p1_hp, p2_turns, statement = self.bat.arrow_rain(
                                round,
                                p2_ogatk,
                                p2_cons,
                                p2_turns,
                                p1_shield,
                                p1_hp,
                                p2,
                                p1,
                                statement,
                            )

                        elif p2_ability == "Elemental Shield":
                            p2_shield, statement = self.bat.elemental_shield(
                                round, p2_oghp, p2_shield, p2_cons, p2, statement
                            )

                        elif p2_ability == "Split Shot":
                            p2_atk, statement = self.bat.split_shot(
                                round, p2_atk, p2, p1, statement
                            )

                        elif p2_ability == "Crippling Chill":
                            p1_ogatk, statement = self.bat.crippling_chill(
                                round, p2_cons, p1_ogatk, p2, p1, statement
                            )

                        elif p2_ability == "Archon\u2019s Might":
                            p1_shield, p1_hp, statement = self.bat.archon_might(
                                round,
                                p2_oghp,
                                p2_cons,
                                p1_shield,
                                p1_hp,
                                p2,
                                p1,
                                statement,
                            )

                        elif p2_ability == "Dvalin\u2019s Wings":
                            p2_evade, statement = self.bat.dvalin_wings(
                                round, p2_cons, p2_evade, p2, statement
                            )

                        elif p2_ability == "Eternity Seeker":
                            p2_atk, statement = self.bat.eternity_seeker(
                                round, p2_atk, p2_ogatk, p2_cons, p2, statement
                            )

                        elif p2_ability == "Yaksha\u2019s Madness":
                            p2_ogatk, p2_atk, statement = self.bat.yaksha_madness(
                                round,
                                p2_atk,
                                p2_ogatk,
                                p2_cons,
                                p2_multiplier,
                                p1_def,
                                p2,
                                statement,
                            )

                        elif p2_ability == "Adaptive Armor":
                            (
                                p2_element,
                                p1_element,
                                p2_multiplier,
                                p1_multiplier,
                                p2_atk,
                                statement,
                            ) = self.bat.adaptive_armor(
                                round,
                                p2_element,
                                p1_element,
                                p2_multiplier,
                                p1_multiplier,
                                p2_atk,
                                p2_ogatk,
                                p1_def,
                                p2,
                                statement,
                            )

                        elif p2_ability == "Elemental Strike":
                            p1_shield, p1_hp, statement = self.bat.elemental_strike(
                                round,
                                p2_ogatk,
                                p2_cons,
                                p1_shield,
                                p1_hp,
                                p2,
                                p1,
                                statement,
                            )

                        if bool(evade) == True:
                            statement = (
                                statement + f"\n**{p1}** evaded **{p2}'s** attack"
                            )
                        elif bool(crit) == True:
                            if p1_shield >= int(p2_atk * 1.25 * p2_critdmg):
                                p1_shield -= int(p2_atk * 1.25 * p2_critdmg)
                            else:
                                p1_hp -= int(p2_atk * 1.25 * p2_critdmg) - p1_shield
                                p1_shield = 0

                            if p2_ability == "Ocean\u2019s Pulse":
                                p2_hp, statement = self.bat.ocean_pulse_crit(
                                    round,
                                    p2_hp,
                                    p2_oghp,
                                    p2_cons,
                                    p2_atk,
                                    p1_shield,
                                    p2,
                                    statement,
                                )

                            statement = (
                                statement
                                + f"\n**{p2}** deals __{int(p2_atk*1.25 * p2_critdmg)} DMG__ to **{p1}**. **CRITICAL HIT**"
                            )
                        else:
                            if p1_shield >= p2_atk:
                                p1_shield -= p2_atk
                            else:
                                p1_hp -= p2_atk - p1_shield
                                p1_shield = 0

                            if p2_ability == "Ocean\u2019s Pulse":
                                p2_hp, statement = self.bat.ocean_pulse(
                                    round,
                                    p2_hp,
                                    p2_oghp,
                                    p2_cons,
                                    p2_atk,
                                    p1_shield,
                                    p2,
                                    statement,
                                )

                            statement = (
                                statement
                                + f"\n**{p2}** deals __{p2_atk} DMG__ to **{p1}**"
                            )

                        embed = discord.Embed(
                            title=f"Round {round}",
                            color=discord.Color.gold(),
                            description=statement,
                        )
                        embed.add_field(
                            name=f"Level {p1_level} __{self.misc.promo_rank(p1_evo)}__ {p1} {self.element.ele_emo(p1_element)}",
                            value=f"**HP:** {p1_hp} / {p1_oghp}\n**Shield:** {p1_shield}",
                        )
                        embed.add_field(
                            name=f"Level {p2_level} __{self.misc.promo_rank(p2_evo)}__ {p2} {self.element.ele_emo(p2_element)}",
                            value=f"**HP:** {p2_hp} / {p2_oghp}\n**Shield:** {p2_shield}",
                        )
                        embed.set_thumbnail(url=boss_img)
                        embed.set_image(url=img)
                        embed.set_author(
                            name=ctx.author.display_name,
                            icon_url=ctx.author.display_avatar,
                        )
                        await message.edit(embed=embed)
                        await asyncio.sleep(2)

                    else:
                        self.playerdb.update_one(
                            {"uid": user}, {"$set": {"in_bt": False}}
                        )
                        lookup = self.chardb.find_one({"character": p2})
                        if bool(lookup):
                            self.playerdb.update_one(
                                {"uid": user}, {"$set": {"painom": query["painom"] + 4}}
                            )
                            embed = discord.Embed(
                                title=f"{ctx.author.display_name} was defeated!",
                                color=discord.Color.gold(),
                                description="**Loot:**\n**4** Painom",
                            )
                            embed.set_author(
                                name=ctx.author.display_name,
                                icon_url=ctx.author.display_avatar,
                            )
                            embed.set_thumbnail(
                                url="https://images-ext-1.discordapp.net/external/nUzg6CnEriXyHzF2ux1sgnOQFcDwxnetX4SUtQO0Rmw/%3Fsize%3D4096/https/cdn.discordapp.com/avatars/902284084741546014/9104d61c1b0933f0adc6a6a5485ec48d.png"
                            )
                            await ctx.send(embed=embed)
                            break
                        else:
                            next = ""

                            if cquery["ability"] == "Morax\u2019s Blessing":
                                total = int((10 * boss_level) * 1.25 * tpainom)
                            else:
                                total = int(10 * boss_level * tpainom)
                            self.playerdb.update_one(
                                {"uid": user},
                                {
                                    "$set": {
                                        "painom": query["painom"] + total,
                                        "exp": int(query["exp"] + (4 * boss_level)),
                                    }
                                },
                            )

                            gain = int(7.5 * boss_level)
                            if gain > 2000:
                                gain = 2000

                            if int(query2["exp"] + gain) >= int(
                                ((level + 1) ** 2) * 30
                            ):
                                if level + 1 > 100:
                                    self.characterdb.update_one(
                                        {"uid": user, "character": character},
                                        {"$set": {"exp": 300000}},
                                    )
                                else:
                                    self.characterdb.update_one(
                                        {"uid": user, "character": character},
                                        {
                                            "$set": {
                                                "exp": int(query2["exp"] + gain),
                                                "level": level + 1,
                                            }
                                        },
                                    )
                            elif int(query2["exp"] + gain) >= 300000:
                                self.characterdb.update_one(
                                    {"uid": user, "character": character},
                                    {"$set": {"exp": 300000}},
                                )
                            else:
                                self.characterdb.update_one(
                                    {"uid": user, "character": character},
                                    {"$set": {"exp": int(query2["exp"] + gain)}},
                                )

                            if query["location"] == query["max_location"]:
                                if query["max_location"] == region["max"]:
                                    # Change 1.3 to 2.0, etc, since 1.3 is the max of region 1, when the next region is released.
                                    self.playerdb.update_one(
                                        {"uid": user}, {"$set": {"max_location": 1.3}}
                                    )
                                else:
                                    max_loc = query["max_location"] + 0.01
                                    if max_loc == 1.1300000000000001:
                                        max_loc = 1.13
                                    next = f"\n**Area {max_loc} Unlocked**"
                                    self.playerdb.update_one(
                                        {"uid": user},
                                        {"$set": {"max_location": max_loc}},
                                    )

                            embed = discord.Embed(
                                title=f"{ctx.author.display_name} was victorious!",
                                color=discord.Color.gold(),
                                description=f"**Loot:**\n**{total}** Painom\n**{character}** earns **{gain}** EXP\nYou earned **{4 * boss_level}** EXP"
                                + next,
                            )
                            embed.set_author(
                                name=ctx.author.display_name,
                                icon_url=ctx.author.display_avatar,
                            )
                            embed.set_thumbnail(
                                url="https://images-ext-1.discordapp.net/external/nUzg6CnEriXyHzF2ux1sgnOQFcDwxnetX4SUtQO0Rmw/%3Fsize%3D4096/https/cdn.discordapp.com/avatars/902284084741546014/9104d61c1b0933f0adc6a6a5485ec48d.png"
                            )
                            await ctx.send(embed=embed)

                            # Set The level of the character after each battle
                            query3 = self.characterdb.find_one(
                                {"uid": user, "character": query["selected"]}
                            )
                            query4 = self.playerdb.find_one({"uid": user})
                            if int(sqrt(query3["exp"] / 30)) > query3["level"]:
                                self.characterdb.update_one(
                                    {"uid": user, "character": character},
                                    {"$set": {"level": int(sqrt(query3["exp"] / 30))}},
                                )
                            if int(sqrt(query4["exp"] / 50)) > query4["level"]:
                                self.playerdb.update_one(
                                    {"uid": user},
                                    {"$set": {"level": int(sqrt(query4["exp"] / 50))}},
                                )
                            break
                else:
                    self.playerdb.update_one({"uid": user}, {"$set": {"in_bt": False}})
                    lookup = self.chardb.find_one({"character": p2})
                    if bool(lookup):
                        self.playerdb.update_one(
                            {"uid": user}, {"$set": {"painom": query["painom"] + 4}}
                        )
                        embed = discord.Embed(
                            title=f"{ctx.author.display_name} was defeated!",
                            color=discord.Color.gold(),
                            description="**Loot:**\n**4** Painom",
                        )
                        embed.set_author(
                            name=ctx.author.display_name,
                            icon_url=ctx.author.display_avatar,
                        )
                        embed.set_thumbnail(
                            url="https://images-ext-1.discordapp.net/external/nUzg6CnEriXyHzF2ux1sgnOQFcDwxnetX4SUtQO0Rmw/%3Fsize%3D4096/https/cdn.discordapp.com/avatars/902284084741546014/9104d61c1b0933f0adc6a6a5485ec48d.png"
                        )
                        await ctx.send(embed=embed)
                    else:
                        next = ""

                        if cquery["ability"] == "Morax\u2019s Blessing":
                            total = int((10 * boss_level) * 1.25 * tpainom)
                        else:
                            total = int(10 * boss_level * tpainom)

                        self.playerdb.update_one(
                            {"uid": user},
                            {
                                "$set": {
                                    "painom": query["painom"] + total,
                                    "exp": int(query["exp"] + (4 * boss_level)),
                                }
                            },
                        )

                        gain = int(7.5 * boss_level)
                        if gain > 2000:
                            gain = 2000

                        if int(query2["exp"] + gain) >= int(((level + 1) ** 2) * 30):
                            if level + 1 > 100:
                                self.characterdb.update_one(
                                    {"uid": user, "character": character},
                                    {"$set": {"exp": 300000}},
                                )
                            else:
                                self.characterdb.update_one(
                                    {"uid": user, "character": character},
                                    {
                                        "$set": {
                                            "exp": int(query2["exp"] + gain),
                                            "level": level + 1,
                                        }
                                    },
                                )
                        elif int(query2["exp"] + gain) >= 300000:
                            self.characterdb.update_one(
                                {"uid": user, "character": character},
                                {"$set": {"exp": 300000}},
                            )
                        else:
                            self.characterdb.update_one(
                                {"uid": user, "character": character},
                                {"$set": {"exp": int(query2["exp"] + gain)}},
                            )

                        if query["location"] == query["max_location"]:
                            if query["max_location"] == region["max"]:
                                # Change 1.3 to 2.0, etc, since 1.3 is the max of region 1, when the next region is released.
                                self.playerdb.update_one(
                                    {"uid": user}, {"$set": {"max_location": 1.3}}
                                )
                            else:
                                max_loc = query["max_location"] + 0.01
                                if max_loc == 1.1300000000000001:
                                    max_loc = 1.13
                                next = f"\n**Area {max_loc} Unlocked**"
                                self.playerdb.update_one(
                                    {"uid": user},
                                    {"$set": {"max_location": max_loc}},
                                )

                        embed = discord.Embed(
                            title=f"{ctx.author.display_name} was victorious!",
                            color=discord.Color.gold(),
                            description=f"**Loot:**\n**{total}** Painom\n**{character}** earns **{gain}** EXP\nYou earned **{4 * boss_level}** EXP"
                            + next,
                        )
                        embed.set_author(
                            name=ctx.author.display_name,
                            icon_url=ctx.author.display_avatar,
                        )
                        embed.set_thumbnail(
                            url="https://images-ext-1.discordapp.net/external/nUzg6CnEriXyHzF2ux1sgnOQFcDwxnetX4SUtQO0Rmw/%3Fsize%3D4096/https/cdn.discordapp.com/avatars/902284084741546014/9104d61c1b0933f0adc6a6a5485ec48d.png"
                        )
                        await ctx.send(embed=embed)

                        # Set The level of the character after each battle
                        query3 = self.characterdb.find_one(
                            {"uid": user, "character": query["selected"]}
                        )
                        query4 = self.playerdb.find_one({"uid": user})
                        if int(sqrt(query3["exp"] / 30)) > query3["level"]:
                            self.characterdb.update_one(
                                {"uid": user, "character": character},
                                {"$set": {"level": int(sqrt(query3["exp"] / 30))}},
                            )
                        if int(sqrt(query4["exp"] / 50)) > query4["level"]:
                            self.playerdb.update_one(
                                {"uid": user},
                                {"$set": {"level": int(sqrt(query4["exp"] / 50))}},
                            )


async def setup(bot):
    await bot.add_cog(RegionCog(bot))
