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
                cmember = domaindb.find({"role": "player"})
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
            domaindb.insert_one(insert_domain)
            channel = bot.get_channel(1134644520798146630)
            embed = discord.Embed(
                title="New domain Boss Spawned",
                color=ele_color[ele],
                description=f"**__Boss:__ Level {level} {boss} {ele_emo[ele]}**\n**__HP:__ {maxhp} / {maxhp}**",
            )
            embed.set_image(url=img)
            await channel.send(embed=embed)

    @commands.Cog.listener()
    async def on_ready(self):
        self.domain_manager.start()


async def setup(bot):
    await bot.add_cog(DomainCog(bot))
