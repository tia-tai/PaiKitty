import discord
from discord.ext import commands
from pymongo import MongoClient

from easy.element import Element
from easy.filter import Filter
from easy.interaction import Dex_Buttons, Sell_Button, Buy_Button, TwoPage_Buttons
from easy.misc import Misc
from easy.comma import Comma


class MarketCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        self.client = MongoClient("mongodb://localhost:27017")
        self.playerdb = self.client.paikitty.player
        self.chardb = self.client.painfo.characters
        self.storagedb = self.client.paikitty.storage
        self.marketdb = self.client.paiglobal.market
        self.misc = Misc()
        self.element = Element()
        self.coma = Comma()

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
            fil_ele, fil_ability, fil_wtype, fil_character = Filter().market_filter(
                filter
            )

            stocks = []
            market = self.marketdb.find({})
            for x in market:
                if x["character"] in fil_character:
                    cquery = self.chardb.find_one({"character": x["character"]})
                    if (
                        cquery["element"] in fil_ele
                        and cquery["ability"] in fil_ability
                    ):
                        if cquery["type"] in fil_wtype:
                            stocks.append(x["id"])

            try:
                composite_stardust = [
                    stocks[x : x + 10] for x in range(0, len(stocks), 10)
                ]

                pages = []
                page = 0
                stuff = {}

                for elements in composite_stardust:
                    for element in elements:
                        query2 = self.marketdb.find_one({"id": element})
                        character = query2["character"]
                        cquery = self.chardb.find_one({"character": character})
                        ele = cquery["element"]
                        price = query2["price"]

                        title = f"{character} {self.element.ele_emo(ele)} | __{self.coma.comma(price)}__ Painom"
                        des = f"ID: __{element}__"

                        stuff.update({title: des})

                stuffs = list(stuff.keys())
                composite_embed = [
                    stuffs[x : x + 10] for x in range(0, len(stuffs), 10)
                ]

                for items in composite_embed:
                    page += 1
                    embed = discord.Embed(
                        title="Global Market",
                        colour=discord.Colour.gold(),
                        description="Your characters are shown below:",
                    )
                    embed.set_author(
                        name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                    )
                    for x in items:
                        embed.add_field(name=x, value=stuff[x], inline=False)
                    embed.set_footer(text=f"Page {page} of {len(composite_embed)}")
                    embed.set_thumbnail(
                        url="https://media.discordapp.net/attachments/782775683943235584/1146477134794207232/mYQbeMtC5MqXswqX-1Boe.png"
                    )
                    pages.append(embed)

                dex_buttons = Dex_Buttons()
                dex_buttons.data = pages
                dex_buttons.author = ctx.author
                await dex_buttons.send(ctx)

            except IndexError:
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="No stardust were found on the market",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)

    @market.command(name="sell", with_app_command=True)
    async def sell(self, ctx, id: int = 0, price: int = 0):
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
        elif not bool(id) or not bool(price):
            embed = discord.Embed(
                title="Usage Example",
                color=discord.Color.gold(),
                description="**Example:** `/market sell {stardust ID} {Price}`",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        elif price < 0:
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="The price you set must be positive",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            count = self.storagedb.count_documents({"uid": user})
            if id > count:
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="Invalid stardust ID. Check your storage to make sure that the ID you entered exists",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            else:
                full = self.storagedb.find({"uid": user})
                character = full[id - 1]["character"]
                cid = full[id - 1]["id"]
                cquery = self.chardb.find_one({"character": character})

                sell = Sell_Button()
                sell.name = character
                sell.id = cid
                sell.ctx = ctx
                sell.price = price
                sell.image = cquery["image"]
                await sell.send(ctx)

    @market.command(name="buy", with_app_command=True)
    async def buy(self, ctx, card: int = 0):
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
        elif not bool(card):
            embed = discord.Embed(
                title="Usage Example",
                color=discord.Color.gold(),
                description="**Example:** `/market buy {Stardust ID}`",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            query2 = self.marketdb.find_one({"id": card})
            if not bool(query2):
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="Invalid stardust ID. The ID you entered doesn't exist on the market",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            elif query2["price"] > query["painom"]:
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="You can't afford the stardust",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            else:
                query3 = self.playerdb.find_one({"uid": query2["uid"]})
                cquery = self.chardb.find_one({"character": query2["character"]})

                buy = Buy_Button()
                buy.ctx = ctx
                buy.id = query2["id"]
                buy.name = query2["character"]
                buy.price = query2["price"]
                buy.bal = query["painom"]
                buy.sellerbal = query3["painom"]
                buy.seller = await self.bot.fetch_user(query2["uid"])
                buy.image = cquery["image"]
                await buy.send(ctx)

    @market.command(name="list", with_app_command=True)
    async def list(self, ctx, *, filter: str = "None"):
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
            fil_ele, fil_ability, fil_wtype, fil_character = Filter().market_filter(
                filter
            )

            stocks = []
            market = self.marketdb.find({"uid": user})
            for x in market:
                if x["character"] in fil_character:
                    cquery = self.chardb.find_one({"character": x["character"]})
                    if (
                        cquery["element"] in fil_ele
                        and cquery["ability"] in fil_ability
                    ):
                        if cquery["type"] in fil_wtype:
                            stocks.append(x["id"])

            try:
                composite_stardust = [
                    stocks[x : x + 10] for x in range(0, len(stocks), 10)
                ]

                pages = []
                page = 0
                stuff = {}

                for elements in composite_stardust:
                    for element in elements:
                        query2 = self.marketdb.find_one({"id": element})
                        character = query2["character"]
                        cquery = self.chardb.find_one({"character": character})
                        ele = cquery["element"]
                        price = query2["price"]

                        title = f"{character} {self.element.ele_emo(ele)} | __{self.coma.comma(price)}__ Painom"
                        des = f"ID: __{element}__"

                        stuff.update({title: des})

                stuffs = list(stuff.keys())
                composite_embed = [
                    stuffs[x : x + 10] for x in range(0, len(stuffs), 10)
                ]

                for items in composite_embed:
                    page += 1
                    embed = discord.Embed(
                        title=f"{ctx.author.display_name}'s Market Listing",
                        colour=discord.Colour.gold(),
                        description="The stardust you are selling on the global market are shown below:",
                    )
                    embed.set_author(
                        name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                    )
                    for x in items:
                        embed.add_field(name=x, value=stuff[x], inline=False)
                    embed.set_footer(text=f"Page {page} of {len(composite_embed)}")
                    embed.set_thumbnail(
                        url="https://media.discordapp.net/attachments/782775683943235584/1146477134794207232/mYQbeMtC5MqXswqX-1Boe.png"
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
                    description="You are not selling any stardust at the moment",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)

    @market.command(name="cancel", with_app_command=True)
    async def cancel(self, ctx, cid: int = 0):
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
        elif not bool(cid):
            embed = discord.Embed(
                title="Usage Example",
                color=discord.Color.gold(),
                description="**Example:** `/market cancel {Stardust ID}`",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            query2 = self.marketdb.find_one({"id": cid})
            if not bool(query2):
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="This stardust doesn't exist on the global market",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            elif user != query2["uid"]:
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="You are not the seller of this stardust",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            else:
                name = query2["character"]
                cquery = self.chardb.find_one({"character": name})
                image = cquery["image"]
                character_insert = {
                    "uid": user,
                    "id": query2["id"],
                    "character": name,
                }

                self.storagedb.insert_one(character_insert)
                self.marketdb.delete_one({"id": cid})

                embed = discord.Embed(
                    title="Success!",
                    color=discord.Color.gold(),
                    description=f"Your **{name}** Stardust ({cid}) has been taken off the global market",
                )
                embed.set_thumbnail(url=image)
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(MarketCog(bot))
