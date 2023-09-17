import discord
from discord.ext import commands
from pymongo import MongoClient
from easy.comma import Comma
from easy.interaction import Trade_Button


class TradeCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        self.client = MongoClient("mongodb://localhost:27017")
        self.playerdb = self.client.paikitty.player
        self.storagedb = self.client.paikitty.storage
        self.bagdb = self.client.paikitty.bag
        self.weapondb = self.client.painfo.weapons
        self.tradedb = self.client.paiglobal.trade

    @commands.hybrid_group(name="trade", with_app_command=True, aliases=["tr"])
    async def trade(self, ctx, member: discord.Member = None):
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
        elif not bool(member) or member.bot:
            embed = discord.Embed(
                title="Usage Example",
                color=discord.Color.gold(),
                description="**Example:** `/trade {user}`",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            query2 = self.playerdb.find_one({"uid": member.id})
            if not bool(query2):
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description=f"**{member.display_name}** doesn't appear to have started their adventure yet in the PaiVerse.",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            else:
                tquery = self.tradedb.find_one({"p1": user})
                tquery2 = self.tradedb.find_one({"p1": member.id})
                tquery3 = self.tradedb.find_one({"p2": user})
                tquery4 = self.tradedb.find_one({"p2": member.id})
                if bool(tquery) or bool(tquery2) or bool(tquery3) or bool(tquery4):
                    embed = discord.Embed(
                        title="⚠️Command Failed⚠️",
                        color=discord.Color.red(),
                        description="You or the other player is already currently in a trade. Please try again later",
                    )
                    embed.set_author(
                        name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                    )
                    await ctx.send(embed=embed)
                else:
                    trade = Trade_Button()
                    trade.ctx = ctx
                    trade.member = member
                    await trade.send(ctx)


async def setup(bot):
    await bot.add_cog(TradeCog(bot))
