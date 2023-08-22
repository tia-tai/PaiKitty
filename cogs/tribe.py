import discord
from discord.ext import commands
from pymongo import MongoClient
from easy.interaction import Delete_Buttons


class TribeCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        self.client = MongoClient("mongodb://localhost:27017")
        self.playerdb = self.client.paikitty.player
        self.tribedb = self.client.paikitty.tribe

    @commands.hybrid_group(name="tribe", with_app_command=True)
    async def tribe(self, ctx):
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
        elif not bool(query["tribe"]):
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="You are not currently with a tribe",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            tribe_name = query["tribe"]
            query2 = self.tribedb.find_one({"tribe": tribe_name})
            image = query2["imaeg"]
            description = query2["description"]
            chief = await self.bot.fetch_user(query2["chief"])
            bal = query2["bal"]
            members = len(query2["members"])
            level = query2["level"]
            max_mem = 10 + (level * 2)
            painom = query2["painom"]
            crystal = query2["crystal"]
            hp = query2["hp"]
            atk = query2["atl"]
            defi = query2["def"]
            spe = query2["spe"]
            mana = query2["mana"]
            max_mana = query2["max mana"]

            await ctx.send("Bro shut up, I'm too lazy to make this command")


async def setup(bot):
    await bot.add_cog(TribeCog(bot))
