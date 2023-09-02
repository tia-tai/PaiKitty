import discord
from discord.ext import commands
from pymongo import MongoClient
import random


class StartCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        self.client = MongoClient("mongodb://localhost:27017")
        self.playerdb = self.client.paikitty.player
        self.characterdb = self.client.paikitty.character
        self.bagdb = self.client.paikitty.bag
        self.chardb = self.client.painfo.characters
        self.pouchdb = self.client.paikitty.pouch
        self.storagedb = self.client.paikitty.storage

    @commands.hybrid_command(name="start", with_app_command=True)
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def start(self, ctx):
        user = ctx.author.id
        query = self.playerdb.find_one({"uid": user})

        if not bool(query):
            characters = self.chardb.find({})
            character = self.chardb.count_documents({})
            choice = characters[random.randint(0, character - 1)]["character"]

            cquery = self.chardb.find_one({"character": choice})
            check = False

            while check == False:
                cid = random.randint(0, 999999999)
                checker = self.characterdb.find_one({"id": cid})
                checker2 = self.storagedb.find_one({"id": cid})
                if bool(checker) or bool(checker2):
                    pass
                else:
                    check = True

            player_insert = {
                "uid": user,
                "exp": 0,
                "level": 0,
                "selected": choice,
                "tribe": None,
                "painom": 100,
                "paigem": 0,
                "wish": 10,
                "lucky": 0,
                "location": 1.01,
                "max_location": 1.01,
                "characters": [choice],
                "bag": [],
                "team": {
                    "team1": ["Empty", "Empty", "Empty", "Empty"],
                    "team2": ["Empty", "Empty", "Empty", "Empty"],
                    "team3": ["Empty", "Empty", "Empty", "Empty"],
                    "team4": ["Empty", "Empty", "Empty", "Empty"],
                },
                "seteam": 1,
                "raid": 0,
                "completed_raids": 0,
                "in_bt": False,
                "in_rdbt": False,
                "in_wbbt": False,
            }

            character_insert = {
                "uid": user,
                "id": cid,
                "character": choice,
                "exp": 0,
                "level": 0,
                "cons": 0,
                "weapon": "No Weapon",
                "evo": 1,
                "artifact": ["Empty", "Empty", "Empty", "Empty", "Empty"],
            }

            pouch_insert = {
                "uid": user,
                "pyro spirit crystal": {
                    "l1": 0,
                    "l2": 0,
                },
                "hydro spirit crystal": {
                    "l1": 0,
                    "l2": 0,
                },
                "electro spirit crystal": {
                    "l1": 0,
                    "l2": 0,
                },
                "cryo spirit crystal": {
                    "l1": 0,
                    "l2": 0,
                },
                "geo spirit crystal": {
                    "l1": 0,
                    "l2": 0,
                },
                "dendro spirit crystal": {
                    "l1": 0,
                    "l2": 0,
                },
                "anemo spirit crystal": {
                    "l1": 0,
                    "l2": 0,
                },
                "photo spirit crystal": {
                    "l1": 0,
                    "l2": 0,
                },
                "shado spirit crystal": {
                    "l1": 0,
                    "l2": 0,
                },
            }

            # Inserting documents into MongoDB
            self.playerdb.insert_one(player_insert)
            self.characterdb.insert_one(character_insert)
            self.pouchdb.insert_one(pouch_insert)

            # Sends a little welcome embed to the player
            embed = discord.Embed(
                title="Welcome Traveler",
                color=discord.Colour.gold(),
                description=f"{ctx.author.mention}, your adventure begins here. You received **{choice}**.",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            embed.set_thumbnail(url=cquery["image"])
            await ctx.send(embed=embed)
        else:
            # If the player document is already in MongoDB
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="You have already began your adventure in the PaiVerse",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(StartCog(bot))
