import discord
from discord.ext import commands
from pymongo import MongoClient
from easy.interaction import TwoPage_Buttons
import random


class WishCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        self.client = MongoClient("mongodb://localhost:27017")
        self.playerdb = self.client.paikitty.player
        self.bagdb = self.client.paikitty.bag
        self.storagedb = self.client.paikitty.storage
        self.characterdb = self.client.paikitty.character
        self.chardb = self.client.painfo.characters
        self.weapondb = self.client.painfo.weapons
        self.wishdb = self.client.painfo.wish

    @commands.hybrid_command(name="wish", with_app_command=True)
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def wish(self, ctx, amount: int = 1):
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
        elif amount > 10 or amount < 1:
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="You are limited to 10 wishes max",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        elif query["wish"] < amount:
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="You do not have enough wishes",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            self.playerdb.update_one(
                {"uid": user}, {"$set": {"wish": query["wish"] - amount}}
            )

            items = {}
            itemlist = []
            for x in range(amount):
                query = self.playerdb.find_one({"uid": user})
                percentage = self.wishdb.find_one({"tag": "chance"})
                rarity = random.choice(percentage["selection"])
                category = self.wishdb.find_one({"tag": str(rarity)})
                item = random.choice(category["selection"])

                cquery = self.chardb.find_one({"character": item})

                if bool(cquery):
                    check = False
                    while check == False:
                        cid = random.randint(0, 999999999)
                        checker = self.characterdb.find_one({"id": cid})
                        checker2 = self.storagedb.find_one({"id": cid})
                        if bool(checker) or bool(checker2):
                            pass
                        else:
                            check = True

                    character_insert = {"uid": user, "id": cid, "character": item}

                    self.storagedb.insert_one(character_insert)

                    itemlist.append(item)
                    items.update({len(itemlist): cquery["image"]})

                else:
                    wquery = self.weapondb.find_one({"weapon": item})

                    if item not in query["bag"]:
                        self.playerdb.update_one(
                            {"uid": user}, {"$push": {"bag": item}}
                        )
                        item_insert = {
                            "uid": user,
                            "item": item,
                            "amount": 1,
                            "in-use": 0,
                            "type": wquery["type"],
                        }

                        self.bagdb.insert_one(item_insert)

                        itemlist.append(item)
                        items.update({len(itemlist): wquery["image"]})
                    else:
                        query2 = self.bagdb.find_one({"uid": user, "item": item})
                        self.bagdb.update_one(
                            {"uid": user, "item": item},
                            {"$set": {"amount": query2["amount"] + 1}},
                        )

                        itemlist.append(item)
                        items.update({len(itemlist): wquery["image"]})

            if len(itemlist) == 1:
                embed = discord.Embed(
                    title="You Pulled...",
                    color=discord.Color.gold(),
                    description=itemlist[0],
                )
                embed.set_thumbnail(url=items[1])
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            else:
                composite_items = [
                    itemlist[x : x + 1] for x in range(0, len(itemlist), 1)
                ]
                pages = []
                placement = 0

                for element in composite_items:
                    placement += 1
                    embed = discord.Embed(
                        title="You Pulled...",
                        color=discord.Color.gold(),
                        description=element[0],
                    )
                    embed.set_thumbnail(url=items[placement])
                    embed.set_author(
                        name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                    )
                    pages.append(embed)

                wish_buttons = TwoPage_Buttons()
                wish_buttons.data = pages
                wish_buttons.author = ctx.author
                await wish_buttons.send(ctx)

    @commands.hybrid_command(name="lucky", with_app_command=True)
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def lucky(self, ctx):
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
        elif query["lucky"] == 0:
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="You do not have enough lucky wishes",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            self.playerdb.update_one(
                {"uid": user}, {"$set": {"lucky": query["lucky"] - 1}}
            )

            items = {}
            itemlist = []
            amount = random.randint(2, 3)

            # Lucky wish is the equal of 2-3 normal wish with ~10x higher rates

            for x in range(amount):
                query = self.playerdb.find_one({"uid": user})
                percentage = self.wishdb.find_one({"tag": "lucky"})
                rarity = random.choice(percentage["selection"])
                category = self.wishdb.find_one({"tag": str(rarity)})
                item = random.choice(category["selection"])

                cquery = self.chardb.find_one({"character": item})

                if bool(cquery):
                    check = False
                    while check == False:
                        cid = random.randint(0, 999999999)
                        checker = self.characterdb.find_one({"id": cid})
                        checker2 = self.storagedb.find_one({"id": cid})
                        if bool(checker) or bool(checker2):
                            pass
                        else:
                            check = True
                    character_insert = {"uid": user, "id": cid, "character": item}

                    self.storagedb.insert_one(character_insert)

                    itemlist.append(item)
                    items.update({len(itemlist): cquery["image"]})

                else:
                    wquery = self.weapondb.find_one({"weapon": item})
                    if item not in query["bag"]:
                        self.playerdb.update_one(
                            {"uid": user}, {"$push": {"bag": item}}
                        )
                        item_insert = {
                            "uid": user,
                            "item": item,
                            "amount": 1,
                            "in-use": 0,
                            "type": wquery["type"],
                        }

                        self.bagdb.insert_one(item_insert)

                        itemlist.append(item)
                        items.update({len(itemlist): wquery["image"]})
                    else:
                        query2 = self.bagdb.find_one({"uid": user, "item": item})
                        self.bagdb.update_one(
                            {"uid": user, "item": item},
                            {"$set": {"amount": query2["amount"] + 1}},
                        )

                        itemlist.append(item)
                        items.update({len(itemlist): wquery["image"]})

            composite_items = [itemlist[x : x + 1] for x in range(0, len(itemlist), 1)]
            pages = []
            placement = 0

            for element in composite_items:
                placement += 1
                embed = discord.Embed(
                    title="You Pulled...",
                    color=discord.Color.gold(),
                    description=element[0],
                )
                embed.set_thumbnail(url=items[placement])
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                pages.append(embed)

            wish_buttons = TwoPage_Buttons()
            wish_buttons.data = pages
            wish_buttons.author = ctx.author
            await wish_buttons.send(ctx)


async def setup(bot):
    await bot.add_cog(WishCog(bot))
