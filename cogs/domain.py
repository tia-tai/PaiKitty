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
        self.misc = Misc()
        self.element = Element()
        self.coma = Comma()
        self.bat = Battle()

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
                cmember = self.domaindb.find({"role": "player"})
                for x in cmember:
                    user = await self.bot.fetch_user(x["uid"])
                    await user.send("Domain was not defeated on time and disappeared")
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
            maxhp = int((cquery["hp"] + (cquery["hp"] * 0.1 * level)) * 200)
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
            embed = discord.Embed(
                title="New domain Boss Spawned",
                color=self.element.ele_color(ele),
                description=f"**__Boss:__ Level {level} {boss} {self.element.ele_emo(ele)}**\n**__HP:__ {maxhp} / {maxhp}**",
            )
            embed.set_image(url=img)
            await channel.send(embed=embed)

    @commands.Cog.listener()
    async def on_ready(self):
        self.domain_manager.start()

    @commands.hybrid_command(name="domain", with_app_command=True, aliases=["dm"])
    async def domain(self, ctx):
        user = ctx.author.id
        query = self.playerdb.find_one({"uid": user})

        if not bool(query):
            await ctx.send("Use `7start` to began your adventure")
        else:
            bossquery = self.domaindb.find_one({"role": "boss"})
            if not bool(bossquery):
                await ctx.send("A world boss hasn't spawned yet")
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
                realmax = int((cquery["hp"] + (cquery["hp"] * 0.1 * level)) * 200)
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
                embed.set_image(url=img)
                await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(DomainCog(bot))
