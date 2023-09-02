import discord
from discord.ext import commands
from pymongo import MongoClient

from easy.element import Element
from easy.filter import Filter
from easy.misc import Misc


class MarketCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        self.client = MongoClient("mongodb://localhost:27017")
        self.playerdb = self.client.paikitty.player
        self.chardb = self.client.paikitty.characters
        self.storagedb = self.client.paikitty.storage
        self.marketdb = self.client.paikitty.market
        self.misc = Misc()
        self.element = Element()

    @commands.hybrid_group(name="market", with_app_command=True, aliases=["mk"])
    async def market(self, ctx, *, filter: str = "None"):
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
            fil_ele, fil_ability, fil_wtype = Filter().cfilter(filter)

            stocks = []
            market = self.marketdb.find({})
            for x in market:
                cquery = self.chardb.find_one({"character": x["character"]})
                if cquery["element"] in fil_ele and cquery["ability"] in fil_ability:
                    if cquery["type"] in fil_wtype:
                        stocks

            composite_stardust = [stocks[x : x + 10] for x in range(0, len(stocks), 10)]
