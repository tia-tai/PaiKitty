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
        self.elements = [
            "pyro",
            "cryo",
            "dendro",
            "geo",
            "electro",
            "anemo",
            "photo",
            "shado",
            "hydro",
        ]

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

    @trade.command(name="view", with_app_command=True)
    async def view(self, ctx):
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
            tquery = self.tradedb.find_one({"p1": user})
            tquery2 = self.tradedb.find_one({"p2": user})
            if bool(tquery) or bool(tquery2):
                tquery = tquery or tquery2
                member2 = await self.bot.fetch_user(tquery["p2"])
                member = await self.bot.fetch_user(tquery["p1"])
                offer = tquery["p1_offer"]
                offer2 = tquery["p2_offer"]
                offerform = ""
                offerform2 = ""

                for x in list(offer.keys()):
                    value = tquery["p1_offer"][x]
                    offerform += value + f" {x}\n"

                for x in list(offer2.keys()):
                    value = tquery["p2_offer"][x]
                    offerform2 += value + f" {x}\n"

                if not bool(offerform):
                    offerform = "\n \n \n \n"
                if not bool(offerform2):
                    offerform2 = "\n \n \n \n"

                embed = discord.Embed(title="Trade View", color=discord.Color.gold())
                embed.add_field(
                    name=f"{member.display_name}'s Offer",
                    value=f"```{offerform}```",
                )
                embed.add_field(
                    name=f"{member2.display_name}'s Offer",
                    value=f"```{offerform2}```",
                )
                embed.set_thumbnail(
                    url="https://cdn.discordapp.com/attachments/925829655125192744/1152772764911030374/image-removebg-preview.png"
                )
                embed.set_author(
                    name=ctx.author.display_name,
                    icon_url=ctx.author.display_avatar,
                )
                await ctx.send(embed=embed)
            else:
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="You are not in a trade right now",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)

    @trade.command(name="cancel", with_app_command=True)
    async def cancel(self, ctx):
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
            tquery = self.tradedb.find_one({"p1": user})
            tquery2 = self.tradedb.find_one({"p2": user})
            if bool(tquery) or bool(tquery2):
                self.tradedb.delete_one({"p1": user})
                self.tradedb.delete_one({"p2": user})

                embed = discord.Embed(
                    title="Trade Cancelled", color=discord.Color.red()
                )
                embed.set_author(
                    name=ctx.author.display_name,
                    icon_url=ctx.author.display_avatar,
                )
                await ctx.send(embed=embed)
            else:
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="You are not in a trade right now",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)

    @trade.command(name="add", with_app_command=True)
    async def add(self, ctx, item: str = None, number: int = 0, ele: str = None):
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
            tquery = self.tradedb.find_one({"p1": user})
            tquery2 = self.tradedb.find_one({"p2": user})
            categories = ["gold", "crystal", "crystal2", "stardust"]

            if ele not in self.elements:
                ele = None

            if bool(tquery) or bool(tquery2):
                if not bool(item) or item.lower() not in categories:
                    embed = discord.Embed(
                        title="Usage Example",
                        color=discord.Color.gold(),
                        description="**Example:** `/trade add {gold/crystal/crystal2/stardust} {amount/Global ID} {element (for crystal only)}`",
                    )
                    embed.set_author(
                        name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                    )
                    embed.set_footer(
                        text="Crystal for level 1 spirit crystal, crystal2 for level 2 spirit crystal"
                    )
                    await ctx.send(embed=embed)
                elif not bool(number):
                    embed = discord.Embed(
                        title="⚠️Command Failed⚠️",
                        color=discord.Color.red(),
                        description="If you chose gold or crystal/crystal2, include the amount of gold or crystal you are adding. If you chose stardust, include the stardust's global ID instead.",
                    )
                    embed.set_author(
                        name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                    )
                    await ctx.send(embed=embed)
                elif item.lower() in ["crystal", "crystal2"] and not bool(ele):
                    embed = discord.Embed(
                        title="⚠️Command Failed⚠️",
                        color=discord.Color.red(),
                        description="You forgot to include the spirit crystal element.\nExample: `/trade add crystal 20 pyro`",
                    )
                    embed.set_author(
                        name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                    )
                    await ctx.send(embed=embed)
                else:
                    p = "p2"
                    if bool(tquery):
                        p = "p1"
                    await ctx.send("work in progress. You wish")
            else:
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="You are not in a trade right now",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(TradeCog(bot))
