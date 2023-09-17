import asyncio
import datetime
import os
import random
import time

import discord
import pytz
import requests
from PIL import Image
from bson.timestamp import Timestamp
from discord.ext import commands, tasks
from pymongo import MongoClient

from easy.battle import Battle
from easy.comma import Comma
from easy.element import Element
from easy.filter import Filter
from easy.interaction import TwoPage_Buttons
from easy.misc import Misc


class RaidCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        self.client = MongoClient("mongodb://localhost:27017")
        self.playerdb = self.client.paikitty.player
        self.chardb = self.client.painfo.characters
        self.characterdb = self.client.paikitty.character
        self.weapondb = self.client.painfo.weapons
        self.artifactdb = self.client.paikitty.artifact
        self.raiddb = self.client.paiglobal.raid
        self.abildb = self.client.painfo.abilities
        self.pouchdb = self.client.paikitty.pouch
        self.timg = self.client.paikitty.teamimg
        self.tribedb = self.client.paiglobal.tribe
        self.misc = Misc()
        self.element = Element()
        self.coma = Comma()
        self.filter = Filter()
        self.bat = Battle()
        self.dif = {
            1: "easy",
            2: "hard",
            3: "impossible",
            "e": "easy",
            "h": "hard",
            "i": "impossible",
        }

    @tasks.loop(minutes=1)
    async def raid_manager(self):
        await self.bot.wait_until_ready()
        timestamp = Timestamp(
            int(datetime.datetime.now(tz=pytz.timezone("US/Eastern")).timestamp())
            - 14400,
            1,
        )
        self.raiddb.delete_many({"active": False, "summoned": {"$lt": timestamp}})

        rdactive_timestamp = Timestamp(
            int(datetime.datetime.now(tz=pytz.timezone("US/Eastern")).timestamp())
            - 43200,
            1,
        )
        query = self.raiddb.find(
            {"active": True, "summoned": {"$lt": rdactive_timestamp}}
        )
        for raid in query:
            squad = raid["squad"]
            boss = raid["boss"]
            level = raid["level"]
            image = self.chardb.find_one({"character": boss})["image"]
            embed = discord.Embed(
                title="Raid Expired",
                color=discord.Color.red(),
                description=f"You were defeated by **Level __{level}__ {boss}** better luck raiding next time",
            )
            embed.set_thumbnail(url=image)
            for player in squad:
                member = await self.bot.fetch_user(player)
                await member.send(embed=embed)
                self.playerdb.update_one({"uid": player}, {"$set": {"raid": 0}})
        self.raiddb.delete_many(
            {"active": True, "summoned": {"$lt": rdactive_timestamp}}
        )

    @commands.Cog.listener()
    async def on_ready(self):
        self.raid_manager.start()

    @commands.hybrid_group(
        name="raid",
        with_app_command=True,
        pass_context=True,
        invoke_without_command=True,
        aliases=["rd"],
    )
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def raid(self, ctx):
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
            raids = query["completed_raids"]
            embed = discord.Embed(
                title=f"Raid Log",
                color=discord.Color.gold(),
                description=f"**Raids Completed:** {raids} Raids",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)

    @raid.command(name="spawn", with_app_command=True)
    @commands.cooldown(1, 10800, commands.BucketType.user)
    async def spawn(self, ctx, difficulty: str = "easy"):
        user = ctx.author.id
        difficulty = difficulty.lower()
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
        elif difficulty not in self.dif.values() and difficulty not in self.dif.keys():
            embed = discord.Embed(
                title="Usage Example",
                color=discord.Color.gold(),
                description="**Example:** `/raid spawn {easy, hard, impossible}`",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            if difficulty == "easy" or difficulty == "e":
                dif_rate = 1
                level = random.randint(75, 650)
                difi = "Easy"
                amount = 6
            elif difficulty == "hard" or difficulty == "h":
                dif_rate = 2
                level = random.randint(650, 1750)
                difi = "Hard"
                amount = 14
            elif difficulty == "impossible" or difficulty == "i":
                dif_rate = 3
                level = random.randint(1750, 3000)
                difi = "Impossible"
                amount = 36

            bosses = []

            for x in self.chardb.find():
                bosses.append(x["character"])

            boss = random.choice(bosses)

            id = random.randint(100000, 999999)
            query2 = self.raiddb.find_one({"id": id})

            while bool(query2) == True:
                id = random.randint(100000, 999999)
                query2 = self.raiddb.find_one({"id": id})

            cquery = self.chardb.find_one({"character": boss})

            hp = int(cquery["hp"] + (cquery["hp"] * 0.1 * level))
            atk = int(cquery["atk"] + (cquery["atk"] * 0.1 * level))
            defe = int(cquery["def"] + (cquery["def"] * 0.1 * level))
            spe = int(cquery["spe"] + (cquery["spe"] * 0.1 * level))
            ele = cquery["element"]
            image = cquery["image"]
            ability = cquery["ability"]

            abil_d = self.abildb.find_one({"ability": ability})

            ability_des = abil_d["description"]
            crystals = ele.title() + " Spirit Crystals"
            rate = int(0.033 * level)

            timestamp = Timestamp(
                int(datetime.datetime.now(tz=pytz.timezone("US/Eastern")).timestamp()),
                1,
            )

            insert_raid = {
                "boss": boss,
                "level": level,
                "health": hp * 100,
                "squad": [],
                "dmg": [],
                "battles": [],
                "difficulty": dif_rate,
                "active": False,
                "id": id,
                "started": False,
                "summoned": timestamp,
                "public": False,
            }

            self.raiddb.insert_one(insert_raid)

            gold = level * 4

            embed = discord.Embed(
                title=f"{boss} [{difi}]", color=self.element.ele_color(ele)
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            embed.add_field(
                name=f"Level {self.coma.comma(level)}",
                value=f"**Element:** {ele.title()} {self.element.ele_emo(ele)}\n**HP:** {self.coma.comma(int(hp))}\n**ATK:** {self.coma.comma(int(atk))}\n**DEF:** {self.coma.comma(int(defe))}\n**SPEED:** {self.coma.comma(int(spe))}\n**TOTAL:** {self.coma.comma(int(hp + atk + defe + spe))}\n\n**Ability-**\n**{ability}:** {ability_des}",
            )
            embed.add_field(
                name="Raid Loot",
                value=f"Guarantee **__{2 * (dif_rate ** 2)}__ {crystals} {self.element.ele_crystal(ele)}**\nUp to **__{amount}__ {crystals} {self.element.ele_crystal(ele)} BONUS** ({rate}% chance)\nUp to **__{gold}__ Painom 🪙**",
                inline=False,
            )
            embed.set_image(url=image)
            embed.set_footer(text=f"Use /raid join {id} to join the raid")
            embed.set_thumbnail(
                url="https://cdn.discordapp.com/attachments/925829655125192744/1152772764911030374/image-removebg-preview.png"
            )
            await ctx.author.send(embed=embed)

    @raid.command(name="join", with_app_command=True)
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def join(self, ctx, id: int = None):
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
        elif not bool(id):
            embed = discord.Embed(
                title="Usage Example",
                color=discord.Color.gold(),
                description="**Example:** `/raid join {raid ID}`",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            query2 = self.raiddb.find_one({"id": id})
            if not bool(query2):
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="The raid ID you entered does not seem to exist",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            elif query["raid"] != 0:
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="You can't join this raid party because you are currently in another raid party",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            elif len(query2["squad"]) == 4:
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="The raid party is full",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            elif bool(query2["started"]):
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="You can't join a raid that has already started",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            else:
                if not query2["active"]:
                    self.raiddb.update_one({"id": id}, {"$set": {"active": True}})
                self.raiddb.update_one(
                    {"id": id},
                    {"$push": {"squad": ctx.author.id, "dmg": 0, "battles": 0}},
                )
                self.playerdb.update_one({"uid": user}, {"$set": {"raid": id}})
                character = query2["boss"]
                level = query2["level"]
                cquery = self.chardb.find_one({"character": character})
                image = cquery["image"]

                embed = discord.Embed(
                    title="Raid Joined!",
                    color=discord.Color.gold(),
                    description=f"You have successfully joined the **__Level {level} {character}__** raid",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                embed.set_thumbnail(url=image)
                await ctx.send(embed=embed)

    @raid.command(name="leave", with_app_command=True)
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def leave(self, ctx):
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
        elif not bool(query["raid"]):
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="You are not currently in a raid",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            query2 = self.raiddb.find_one({"id": query["raid"]})
            if not bool(len(query2["squad"]) - 1):
                self.raiddb.update_one(
                    {"id": query["raid"]}, {"$set": {"active": False}}
                )
            self.raiddb.update_one(
                {"id": query["raid"]},
                {"$pull": {"squad": ctx.author.id, "dmg": 0, "battles": 0}},
            )
            self.playerdb.update_one({"uid": user}, {"$set": {"raid": 0}})

            await ctx.send("You have successfully left the raid")

    @raid.command(name="view", with_app_command=True)
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def view(self, ctx, id: int = None):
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
        elif not bool(query["raid"]) and not bool(id):
            embed = discord.Embed(
                title="Usage Example",
                color=discord.Color.gold(),
                description="**Example:** `/raid view {raid id (optional)}`",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            if not bool(id):
                id = query["raid"]
            query2 = self.raiddb.find_one({"id": id})
            if not bool(query2):
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="The raid ID you entered does not seem to exist",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            else:
                boss = query2["boss"]
                level = query2["level"]
                dif_rate = query2["difficulty"]
                difi = self.dif[dif_rate]
                if difi == "easy":
                    amount = 6
                elif difi == "hard":
                    amount = 14
                elif difi == "impossible":
                    amount = 36

                cquery = self.chardb.find_one({"character": boss})

                hp = int(cquery["hp"] + (cquery["hp"] * 0.1 * level))
                atk = int(cquery["atk"] + (cquery["atk"] * 0.1 * level))
                defe = int(cquery["def"] + (cquery["def"] * 0.1 * level))
                spe = int(cquery["spe"] + (cquery["spe"] * 0.1 * level))
                ele = cquery["element"]
                image = cquery["image"]
                ability = cquery["ability"]

                abil_d = self.abildb.find_one({"ability": ability})

                ability_des = abil_d["description"]
                crystals = ele.title() + " Spirit Crystals"
                rate = int(0.033 * level)
                gold = 4 * level

                embed = discord.Embed(
                    title=f"{boss} [{difi.title()}]", color=self.element.ele_color(ele)
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                embed.add_field(
                    name=f"Level {self.coma.comma(level)}",
                    value=f"**Element:** {ele.title()} {self.element.ele_emo(ele)}\n**HP:** {self.coma.comma(int(hp))}\n**ATK:** {self.coma.comma(int(atk))}\n**DEF:** {self.coma.comma(int(defe))}\n**SPEED:** {self.coma.comma(int(spe))}\n**TOTAL:** {self.coma.comma(int(hp + atk + defe + spe))}\n\n**Ability-**\n**{ability}:** {ability_des}",
                )
                embed.add_field(
                    name="Raid Loot",
                    value=f"Guarantee **__{2 * (dif_rate ** 2)}__ {crystals} {self.element.ele_crystal(ele)}**\nUp to **__{amount}__ {crystals} {self.element.ele_crystal(ele)} BONUS** ({rate}% chance)\nUp to **__{gold}__ Painom 🪙**",
                    inline=False,
                )
                embed.set_image(url=image)
                embed.set_footer(text=f"Raid ID: {id}")
                embed.set_thumbnail(
                    url="https://cdn.discordapp.com/attachments/925829655125192744/1152772764911030374/image-removebg-preview.png"
                )
                await ctx.send(embed=embed)

    @raid.command(name="public", with_app_command=True, aliases=["pub"])
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def public(self, ctx):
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
        elif not bool(query["raid"]):
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="You are not in a raid party",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            query2 = self.raiddb.find_one({"id": query["raid"]})
            index = query2["squad"].index(user)
            if not bool(index):
                self.raiddb.update_one(
                    {"id": query["raid"]}, {"$set": {"public": True}}
                )
                embed = discord.Embed(
                    title="Success!",
                    color=discord.Color.gold(),
                    description=f"Your raid party is now **Public**. It will be on display in `/rd parties` for other Travelers to join",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            else:
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="This command is restricted. Only the raid leader can public the raid",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)

    @raid.command(name="private", with_app_command=True, aliases=["priv"])
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def priv(self, ctx):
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
        elif not bool(query["raid"]):
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="You are not in a raid party",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            query2 = self.raiddb.find_one({"id": query["raid"]})
            index = query2["squad"].index(user)
            if not bool(index):
                self.raiddb.update_one(
                    {"id": query["raid"]}, {"$set": {"public": False}}
                )
                embed = discord.Embed(
                    title="Success!",
                    color=discord.Color.gold(),
                    description=f"Your raid party is now **Private**",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            else:
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="This command is restricted. Only the raid leader can private the raid",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)

    @raid.command(name="parties", with_app_command=True)
    @commands.cooldown(1, 5, commands.BucketType.user)
    async def parties(self, ctx, *, filter: str = "None"):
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
            (
                fil_characters,
                fil_element,
                fil_ability,
                fil_difficulty,
            ) = self.filter.raid_filter(filter)

            query2 = self.raiddb.count_documents({"public": True, "started": False})

            if query2 == 0:
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="There are no raid parties public currently",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            else:
                query3 = self.raiddb.find({"public": True, "started": False})
                raids = []
                for raid in query3:
                    boss = raid["boss"]
                    cquery = self.chardb.find_one({"character": boss})
                    difi = self.dif[raid["difficulty"]]
                    if boss in fil_characters and cquery["element"] in fil_element:
                        if cquery["ability"] in fil_ability and difi in fil_difficulty:
                            raids.append(raid["id"])

                try:
                    composite_raids = [
                        raids[x : x + 10] for x in range(0, len(raids), 10)
                    ]
                    pages = []
                    page = 0

                    for elements in composite_raids:
                        stuff = {}
                        page += 1
                        for element in elements:
                            query4 = self.raiddb.find_one({"id": element})
                            id = element
                            boss = query4["boss"]
                            level = query4["level"]
                            cquery = self.chardb.find_one({"character": boss})
                            ele = cquery["element"]
                            dif = self.dif[query4["difficulty"]]
                            lobby = len(query4["squad"])

                            title = (
                                f"{boss} [{dif.title()}] {self.element.ele_emo(ele)}"
                            )
                            des = f"Level {self.coma.comma(level)} | ID: {id} | **{lobby}/4**"

                            stuff.update({title: des})

                        stuffs = list(stuff.keys())

                        embed = discord.Embed(
                            title="PaiKitty.Raids",
                            colour=discord.Colour.gold(),
                            description="All available raid parties are shown below:",
                        )
                        embed.set_author(
                            name=ctx.author.display_name,
                            icon_url=ctx.author.display_avatar,
                        )
                        for x in stuffs:
                            embed.add_field(name=x, value=stuff[x], inline=False)
                        embed.set_footer(text=f"Page {page} of {len(composite_raids)}")
                        embed.set_thumbnail(
                            url="https://cdn.discordapp.com/attachments/925829655125192744/1152772764911030374/image-removebg-preview.png"
                        )
                        pages.append(embed)

                    dex_buttons = TwoPage_Buttons()
                    dex_buttons.data = pages
                    dex_buttons.author = ctx.author
                    await dex_buttons.send(ctx)
                except IndexError:
                    embed = discord.Embed(
                        title="⚠️Command Failed⚠️",
                        color=discord.Color.red(),
                        description="No public raids were found",
                    )
                    embed.set_author(
                        name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                    )
                    await ctx.send(embed=embed)

    @raid.command(name="party", with_app_command=True)
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def party(self, ctx):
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
        elif not bool(query["raid"]):
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="You are not in a raid party",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            query2 = self.raiddb.find_one({"id": query["raid"]})
            boss = query2["boss"]
            cquery = self.chardb.find_one({"character": boss})
            level = query2["level"]
            difi = self.dif[query2["difficulty"]]
            max_hp = query2["health"]
            real_hp = int(cquery["hp"] + (cquery["hp"] * 0.1 * level)) * 100
            squad = query2["squad"]
            ele = cquery["element"]
            image = cquery["image"]
            id = query["raid"]
            summoned = query2["summoned"].time + 43200
            timestamp = Timestamp(
                int(datetime.datetime.now(tz=pytz.timezone("US/Eastern")).timestamp()),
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

            embed = discord.Embed(
                title=f"{ctx.author.display_name}'s Raid Party",
                color=self.element.ele_color(ele),
                description=f"\n**Level {self.coma.comma(level)} {boss} [{difi}]** {self.element.ele_emo(ele)}\n**[{timer} Till End]**\nHealth: {self.coma.comma(max_hp)} / {self.coma.comma(real_hp)}",
            )
            for x in squad:
                index = squad.index(x)
                person = await self.bot.fetch_user(x)
                query3 = self.playerdb.find_one({"uid": x})
                plevel = query3["level"]
                battle = query2["battles"][index]
                dmg = query2["dmg"][index]
                selected = query3["seteam"]
                team_name = list(query3["team"].keys())
                team = query3["team"][team_name[selected - 1]]
                Total_power = 0
                for y in team:
                    cquery = self.chardb.find_one({"character": y})
                    if bool(cquery):
                        query4 = self.characterdb.find_one({"uid": x, "character": y})
                        clevel = query4["level"]
                        weapon = query4["weapon"]
                        evo = query4["evo"]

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
                        for artifact in query4["artifact"]:
                            if artifact == "Empty":
                                pass
                            else:
                                query5 = self.artifactdb.find_one(
                                    {
                                        "uid": user,
                                        "artifact": artifact,
                                        "equip": y,
                                    }
                                )

                                hp_bonus += query5["hp"]
                                atk_percent += query5["atk"]
                                def_bonus += query5["def"]

                                if query5["element"] == ele:
                                    ele_bonus += float(query5["bonus"] / 100)

                        Total_power += int(
                            cquery["hp"]
                            + (cquery["hp"] * 0.1 * clevel)
                            + ((cquery["hp"]) * 0.1 * 150 * (evo - 1))
                            + hp_bonus
                        )
                        Total_power += int(
                            (
                                cquery["atk"]
                                + (cquery["atk"] * 0.1 * clevel)
                                + ((cquery["atk"]) * 0.1 * 150 * (evo - 1))
                                + watk
                            )
                            * ele_bonus
                            * atk_percent
                        )
                        Total_power += int(
                            cquery["def"]
                            + (cquery["def"] * 0.1 * clevel)
                            + ((cquery["def"]) * 0.1 * 150 * (evo - 1))
                            + def_bonus
                        )
                        Total_power += int(
                            cquery["spe"]
                            + (cquery["spe"] * 0.1 * clevel)
                            + ((cquery["spe"]) * 0.1 * 150 * (evo - 1))
                        )
                if not bool(index):
                    embed.add_field(
                        name=f"Leader | {person.display_name} | Level {plevel} | Total Power: {self.coma.comma(Total_power)}",
                        value=f"Total Battles: {battle}\nDamage Dealt: {self.coma.comma(dmg)}",
                        inline=False,
                    )
                else:
                    embed.add_field(
                        name=f"Member #{index} | {person.display_name} | Level {plevel} | Total Power: {self.coma.comma(Total_power)}",
                        value=f"Total Battles: {battle}\nDamage Dealt: {self.coma.comma(dmg)}",
                        inline=False,
                    )
            embed.set_thumbnail(url=image)
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            embed.set_footer(text=f"Raid ID: {id}")
            await ctx.send(embed=embed)

    @raid.command(name="start", with_app_command=True)
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def start(self, ctx):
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
        elif not bool(query["raid"]):
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="You are not in a raid party",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            query2 = self.raiddb.find_one({"id": query["raid"]})
            if bool(query2["started"]):
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="The raid has already started",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            else:
                team = query2["squad"]
                if not bool(team.index(ctx.author.id)):
                    self.raiddb.update_one(
                        {"id": query["raid"]}, {"$set": {"started": True}}
                    )
                    await ctx.send("Raid is starting")
                    for x in team:
                        person = await self.bot.fetch_user(x)
                        await person.send(
                            "Your raid has been started. Use `/raid battle` to fight the boss."
                        )
                else:
                    embed = discord.Embed(
                        title="⚠️Command Failed⚠️",
                        color=discord.Color.red(),
                        description="This command is restricted. Only the raid leader can start the raid",
                    )
                    embed.set_author(
                        name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                    )
                    await ctx.send(embed=embed)

    @raid.command(name="battle", with_app_command=True, aliases=["bt"])
    @commands.cooldown(1, 5, commands.BucketType.user)
    async def battle(self, ctx):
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

        elif not bool(query["raid"]):
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="You are not in a raid party",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)

        elif bool(query["in_rdbt"]):
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="Only **__1__** raid battle allowed at one instance",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            query2 = self.raiddb.find_one({"id": query["raid"]})
            if not bool(query2["started"]):
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="The raid has not started",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            else:
                round = 0
                tribe_name = query["tribe"]
                if not bool(tribe_name):
                    thp = 1
                    tatk = 1
                    tdef = 1
                    tspe = 1
                    cry = 0
                else:
                    tquery = self.tribedb.find_one({"tribe": tribe_name})
                    thp = 1 + (tquery["hp"] * 0.02)
                    tatk = 1 + (tquery["atk"] * 0.02)
                    tdef = 1 + (tquery["def"] * 0.02)
                    tspe = 1 + (tquery["spe"] * 0.02)
                    cry = 1 + (tquery["crystal"] * 0.05)

                selected = query["seteam"]
                team_name = list(query["team"].keys())[selected - 1]
                team = query["team"][team_name]
                if team == ["Empty", "Empty", "Empty", "Empty"]:
                    embed = discord.Embed(
                        title="⚠️Command Failed⚠️",
                        color=discord.Color.red(),
                        description="Empty teams aren't usable in raid battles. Please set up your team.",
                    )
                    embed.set_author(
                        name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                    )
                    await ctx.send(embed=embed)
                else:
                    self.playerdb.update_one({"uid": user}, {"$set": {"in_rdbt": True}})
                    bossquery = self.chardb.find_one({"character": query2["boss"]})
                    elements = []
                    cons = []
                    abilities = []
                    hp = 0
                    atk = 0
                    defe = 0
                    speed = 0
                    lvl = 0
                    evos = 0
                    div = 0
                    rate = 0
                    dmg = 1.0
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
                                    (
                                        cquery["def"]
                                        + (cquery["def"] * 0.1 * level)
                                        + ((cquery["def"]) * 0.1 * 150 * (evo - 1))
                                        + def_bonus
                                    )
                                    * tdef
                                )
                            )
                            speed += int(
                                (
                                    (
                                        cquery["spe"]
                                        + (cquery["spe"] * 0.1 * level)
                                        + ((cquery["spe"]) * 0.1 * 150 * (evo - 1))
                                    )
                                    * tspe
                                )
                            )
                            elements.append(cquery["element"])
                            cons.append(con)
                            abilities.append(cquery["ability"])
                            lvl += level
                            div += 1
                            real_team.append(y)
                            evos += evo

                    iquery = self.timg.find_one(
                        {"top": team, "bottom": [query2["boss"]]}
                    )
                    if bool(iquery):
                        url = iquery["image"]
                    else:
                        image = Image.open(
                            requests.get(
                                self.element.ele_background(bossquery["element"]),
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
                        file = discord.File(
                            fp=f"raidmg/{user}.jpg", filename="image.jpg"
                        )
                        channel = self.bot.get_channel(1130292278745890818)
                        theOne = await channel.send(file=file)
                        url = theOne.attachments[0].url
                        os.remove(f"raidmg/{user}.jpg")

                        insert_team = {
                            "top": team,
                            "bottom": [query2["boss"]],
                            "image": url,
                        }
                        self.timg.insert_one(insert_team)

                    lvl = int(lvl / div)
                    evos = int(evos / div)

                    boss = query2["boss"]
                    boss_level = query2["level"]
                    boss_element = bossquery["element"]
                    boss_speed = bossquery["spe"] + (
                        bossquery["spe"] * 0.1 * boss_level
                    )
                    boss_hp = query2["health"]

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
                        p1_def = int(defe / 4)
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

                        p2 = boss
                        p2_team = [boss]
                        p2_realhp = int(
                            (bossquery["hp"] + (bossquery["hp"] * 0.1 * boss_level))
                            * 10
                        )
                        p2_oghp = query2["health"]
                        p2_hp = query2["health"]
                        p2_ogatk = int(
                            (bossquery["atk"] + (bossquery["atk"] * 0.1 * boss_level))
                            * 2
                        )
                        p2_multiplier = boss_multiplier
                        p2_atk = int(p2_ogatk * boss_multiplier)
                        p2_def = int(
                            (bossquery["def"] + (bossquery["def"] * 0.1 * boss_level))
                            / 4
                        )
                        p2_element = [boss_element]
                        p2_evade = 0.05
                        p2_crit = 0.05
                        p2_shield = 0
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
                        p2_def = int(defe / 4)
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

                        p1 = boss
                        p1_team = [boss]
                        p1_realhp = int(
                            (bossquery["hp"] + (bossquery["hp"] * 0.1 * boss_level))
                            * 10
                        )
                        p1_oghp = query2["health"]
                        p1_hp = query2["health"]
                        p1_ogatk = int(
                            (bossquery["atk"] + (bossquery["atk"] * 0.1 * boss_level))
                            * 2
                        )
                        p1_multiplier = boss_multiplier
                        p1_atk = int(p1_ogatk * boss_multiplier)
                        p1_def = int(
                            (bossquery["def"] + (bossquery["def"] * 0.1 * boss_level))
                            / 4
                        )
                        p1_element = [boss_element]
                        p1_evade = 0.05
                        p1_crit = 0.05
                        p1_shield = 0
                        p1_turns = 0
                        p1_con = [0]
                        p1_level = boss_level
                        p1_evo = 1
                        p1_abilities = [bossquery["ability"]]
                        p1_critdmg = 1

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
                            int(player1["ogatk"] * player1["multiplier"])
                            - player2["def"]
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
                            statement = (
                                statement + f"\n**{p2}** evaded **{p1}'s** attack"
                            )
                        elif bool(crit):
                            if player2["shield"] >= int(
                                player1["atk"] * 1.25 * p1_critdmg
                            ):
                                player2["shield"] -= int(
                                    player1["atk"] * 1.25 * p1_critdmg
                                )
                            else:
                                player2["hp"] -= (
                                    int(player1["atk"] * 1.25 * p1_critdmg)
                                    - player2["shield"]
                                )
                                player2["shield"] = 0

                            statement = (
                                statement
                                + f"\n**{p1}** deals __{int(atk * 1.25 * critdmg)} DMG__ to **{p2}**. **CRITICAL HIT**"
                            )
                        else:
                            if player2["shield"] >= player1["atk"]:
                                player2["shield"] -= player1["atk"]
                            else:
                                player2["hp"] -= player1["atk"] - player2["shield"]
                                player2["shield"] = 0

                            statement = (
                                statement
                                + f"\n**{p1}** deals __{atk} DMG__ to **{p2}**"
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
                        if round == 21:
                            if p1 == boss:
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
                                    + f"\n**{p2}** deals __{int(atk * 1.25 * critdmg)} DMG__ to **{p1}**. **CRITICAL HIT**"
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

                            if round == 21:
                                if p1 == boss:
                                    player2["hp"] = 0
                                else:
                                    player1["hp"] = 0
                        else:
                            gold = random.randint(70, 300)
                            dmg = 0
                            hp = 0
                            self.playerdb.update_one(
                                {"uid": user},
                                {
                                    "$set": {
                                        "in_rdbt": False,
                                        "painom": query["painom"] + gold,
                                    }
                                },
                            )
                            query3 = self.raiddb.find_one({"id": query["raid"]})
                            cquery = self.chardb.find_one({"character": query3["boss"]})
                            max_hp = int(
                                cquery["hp"] + (cquery["hp"] * 0.1 * boss_level) * 100
                            )
                            if p1 == boss:
                                hp = p1_hp
                                dmg = int(boss_hp - p1_hp)
                                self.raiddb.update_one(
                                    {"id": query["raid"]},
                                    {"$set": {"health": int(p1_hp)}},
                                )
                                index = query3["squad"].index(user)
                                battles = query3["battles"]
                                dmgs = query3["dmg"]
                                for x in range(index + 1):
                                    if x == index:
                                        self.raiddb.update_one(
                                            {"id": query["raid"]},
                                            {"$set": {f"battles.{x}": battles[x] + 1}},
                                        )
                                        self.raiddb.update_one(
                                            {"id": query["raid"]},
                                            {"$set": {f"dmg.{x}": dmgs[x] + dmg}},
                                        )
                                    else:
                                        self.raiddb.update_one(
                                            {"id": query["raid"]},
                                            {"$set": {f"battles.{x}": battles[x]}},
                                        )
                                        self.raiddb.update_one(
                                            {"id": query["raid"]},
                                            {"$set": {f"dmg.{x}": dmgs[x]}},
                                        )
                            else:
                                hp = p2_hp
                                dmg = int(boss_hp - p2_hp)
                                self.raiddb.update_one(
                                    {"id": query["raid"]},
                                    {"$set": {"health": int(p2_hp)}},
                                )
                                index = query3["squad"].index(user)
                                battles = query3["battles"]
                                dmgs = query3["dmg"]
                                for x in range(index + 1):
                                    if x == index:
                                        self.raiddb.update_one(
                                            {"id": query["raid"]},
                                            {"$set": {f"battles.{x}": battles[x] + 1}},
                                        )
                                        self.raiddb.update_one(
                                            {"id": query["raid"]},
                                            {"$set": {f"dmg.{x}": dmgs[x] + dmg}},
                                        )
                                    else:
                                        self.raiddb.update_one(
                                            {"id": query["raid"]},
                                            {"$set": {f"battles.{x}": battles[x]}},
                                        )
                                        self.raiddb.update_one(
                                            {"id": query["raid"]},
                                            {"$set": {f"dmg.{x}": dmgs[x]}},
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
                        self.playerdb.update_one(
                            {"uid": user},
                            {
                                "$set": {
                                    "in_rdbt": False,
                                    "painom": query["painom"] + gold,
                                }
                            },
                        )
                        query3 = self.raiddb.find_one({"id": query["raid"]})
                        cquery = self.chardb.find_one({"character": query3["boss"]})
                        max_hp = int(
                            cquery["hp"] + (cquery["hp"] * 0.1 * boss_level) * 100
                        )
                        if p1 == boss:
                            hp = p1_hp
                            dmg = int(boss_hp - p1_hp)
                            self.raiddb.update_one(
                                {"id": query["raid"]}, {"$set": {"health": int(p1_hp)}}
                            )
                            index = query3["squad"].index(user)
                            battles = query3["battles"]
                            dmgs = query3["dmg"]
                            for x in range(index + 1):
                                if x == index:
                                    self.raiddb.update_one(
                                        {"id": query["raid"]},
                                        {"$set": {f"battles.{x}": battles[x] + 1}},
                                    )
                                    self.raiddb.update_one(
                                        {"id": query["raid"]},
                                        {"$set": {f"dmg.{x}": dmgs[x] + dmg}},
                                    )
                                else:
                                    self.raiddb.update_one(
                                        {"id": query["raid"]},
                                        {"$set": {f"battles.{x}": battles[x]}},
                                    )
                                    self.raiddb.update_one(
                                        {"id": query["raid"]},
                                        {"$set": {f"dmg.{x}": dmgs[x]}},
                                    )
                        else:
                            hp = p2_hp
                            dmg = int(boss_hp - p2_hp)
                            self.raiddb.update_one(
                                {"id": query["raid"]}, {"$set": {"health": int(p2_hp)}}
                            )
                            index = query3["squad"].index(user)
                            battles = query3["battles"]
                            dmgs = query3["dmg"]
                            for x in range(index):
                                if x == index:
                                    self.raiddb.update_one(
                                        {"id": query["raid"]},
                                        {"$set": {f"battles.{x}": battles[x] + 1}},
                                    )
                                    self.raiddb.update_one(
                                        {"id": query["raid"]},
                                        {"$set": {f"dmg.{x}": dmgs[x] + dmg}},
                                    )
                                else:
                                    self.raiddb.update_one(
                                        {"id": query["raid"]},
                                        {"$set": {f"battles.{x}": battles[x]}},
                                    )
                                    self.raiddb.update_one(
                                        {"id": query["raid"]},
                                        {"$set": {f"dmg.{x}": dmgs[x]}},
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

                    query4 = self.raiddb.find_one({"id": query["raid"]})
                    if query4["health"] <= 0:
                        boss = query4["boss"]
                        cquery = self.chardb.find_one({"character": boss})
                        level = query4["level"]
                        boss_element = cquery["element"]
                        img = cquery["image"]
                        max_hp = int(cquery["hp"] + (cquery["hp"] * 0.1 * level) * 100)
                        rate = int(0.033 * level)
                        crystals = boss_element + " spirit crystal"
                        difi = self.dif[query4["difficulty"]]
                        full = []
                        quarter = []

                        for x in range(rate):
                            full.append(rate)
                        for x in range(100 - rate):
                            full.append(0)

                        for x in range(int(rate / 4)):
                            quarter.append(rate)
                        for x in range(int(100 - (rate / 4))):
                            quarter.append(0)

                        random.shuffle(full)
                        random.shuffle(quarter)

                        if difi == "easy":
                            amount = [1, 6]
                        elif difi == "hard":
                            amount = [4, 14]
                        elif difi == "impossible":
                            amount = [10, 36]

                        for x in query4["squad"]:
                            query5 = self.playerdb.find_one({"uid": x})
                            puch = self.pouchdb.find_one({"uid": x})
                            index = query4["squad"].index(x)
                            dmg = query4["dmg"][index]
                            gold = int((4 * level) * (dmg / max_hp))
                            if gold > 10 * level:
                                gold = 10 * level

                            if dmg < max_hp * 0.05:
                                result = random.choice(quarter)
                            else:
                                result = random.choice(full)

                            if result == rate:
                                bonus = random.randint(amount[0], amount[1])
                            else:
                                bonus = 0
                            total = int(
                                ((2 * (query4["difficulty"] ** 2)) + bonus) * cry
                            )
                            mana = int(dmg / 50000)
                            if bool(query["tribe"]):
                                tquery = self.tribedb.find_one(
                                    {"tribe": query["tribe"]}
                                )
                                if tquery["mana"] + mana > tquery["max mana"]:
                                    self.tribedb.update_one(
                                        {"tribe": query["tribe"]},
                                        {"$set": {"mana": tquery["max mana"]}},
                                    )
                                else:
                                    self.tribedb.update_one(
                                        {"tribe": query["tribe"]},
                                        {"$set": {"mana": tquery["mana"] + mana}},
                                    )

                            self.pouchdb.update_one(
                                {"uid": x},
                                {
                                    "$set": {
                                        f"{crystals}.l1": puch[crystals]["l1"] + total
                                    }
                                },
                            )

                            self.playerdb.update_one(
                                {"uid": x},
                                {
                                    "$set": {
                                        "raid": 0,
                                        "completed_raids": query5["completed_raids"]
                                        + 1,
                                        "painom": query5["painom"] + gold,
                                    }
                                },
                            )
                            person = await self.bot.fetch_user(x)
                            embed = discord.Embed(
                                title=f"**Level {level} {boss}** has been defeated",
                                color=self.element.ele_color(boss_element),
                            )
                            embed.add_field(
                                name="Raid Loot",
                                value=f"**__{total}__ {crystals.title()}**\n**__{mana}__ Tribe Mana**\n**__{gold}__ Painom**",
                            )
                            embed.set_thumbnail(url=img)
                            embed.set_author(
                                name=ctx.author.display_name,
                                icon_url=ctx.author.display_avatar,
                            )
                            await person.send(embed=embed)

                        self.raiddb.delete_one({"id": query4["id"]})


async def setup(bot):
    await bot.add_cog(RaidCog(bot))
