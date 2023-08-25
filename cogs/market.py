import discord
from discord.ext import commands
from pymongo import MongoClient
from easy.element import Element
from easy.interaction import Delete_Buttons


class MarketCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        self.client = MongoClient("mongodb://localhost:27017")
        self.playerdb = self.client.paikitty.player
        self.marketdb = self.client.paikitty.market
        self.pouchdb = self.client.paikitty.pouch

        self.elements = [
            "pyro",
            "hydro",
            "dendro",
            "cryo",
            "electro",
            "geo",
            "anemo",
            "photo",
            "shado",
        ]

        self.element = Element()

    @commands.hybrid_group(name="market", with_app_command=True, aliases=["mk"])
    async def market(self, ctx):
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
            embed = discord.Embed(title="Crystal Market", color=discord.Color.gold())
            for x in self.elements:
                query2 = self.marketdb.find_one({"element": x})
                name = x.title() + " Spirit Crystal"
                tribe = query2["tribe"]
                stock = query2["stock"]
                cost = query2["price"]
                tax = query2["tax"]

                embed.add_field(
                    name=f"{name} {self.element.ele_crystal(x)}",
                    value=f"**Tribe:** {tribe}\n**Tax:** {tax}%\n**Stock:** {stock}\n**Cost:** {cost}",
                )

            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            delete = Delete_Buttons()
            delete.data = embed
            await delete.send(ctx)

    @market.command(name="sell", with_app_command=True)
    async def sell(self, ctx, crystal: str = None, amount: int = 0):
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
        elif not bool(crystal):
            embed = discord.Embed(
                title="Usage Example",
                color=discord.Color.gold(),
                description="**Example:** `/market sell {element} {amount}`",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        elif crystal.lower() not in self.elements:
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="To type of Spirit Crystal you entered doesn't exist",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        elif amount < 1:
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="The amount you want to sell must be greater than zero",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            crystal = crystal.lower()
            name = crystal + " spirit crystal"
            query2 = self.pouchdb.find_one({"uid": user})


async def setup(bot):
    await bot.add_cog(MarketCog(bot))
