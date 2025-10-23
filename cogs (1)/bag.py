import discord
from discord.ext import commands
from pymongo import MongoClient
from easy.interaction import Dex_Buttons
from easy.autofill import AutoFill
from easy.sort import Sort


class BagCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        self.client = MongoClient("mongodb://localhost:27017")
        self.playerdb = self.client.paikitty.player
        self.bagdb = self.client.paikitty.bag
        self.weapondb = self.client.painfo.weapons
        self.mess = Sort()
        self.weapon_types = ["sword", "claymore", "catalyst", "polearm", "bow"]

    @commands.hybrid_group(
        name="bag",
        with_app_command=True,
        pass_context=True,
        invoke_without_command=True,
    )
    @commands.cooldown(1, 5, commands.BucketType.user)
    async def bag(self, ctx, filter: str = "None"):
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
            if not bool(query["bag"]):
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="Your bag is currently empty. Try you luck with `/wish` and `/lucky` to get some weapons",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            else:
                filter = filter.lower()
                if filter not in self.weapon_types:
                    wquery = self.weapondb.find()
                else:
                    wquery = self.weapondb.find({"type": filter})

                weapons = []
                for x in wquery:
                    weapons.append(x["weapon"])

                try:
                    composite_items = [
                        query["bag"][x : x + 10]
                        for x in range(0, len(query["bag"]), 10)
                    ]
                    pages = []
                    page = 0
                    id = 0

                    stuff = {}

                    for elements in composite_items:
                        for element in elements:
                            id += 1
                            if element in weapons:
                                query2 = self.bagdb.find_one(
                                    {"uid": user, "item": element}
                                )
                                query3 = self.weapondb.find_one({"weapon": element})
                                amount = query2["amount"]
                                inuse = query2["in-use"]
                                itype = query2["type"]
                                tier = ""

                                for x in range(0, query3["star"]):
                                    tier += "⭐"

                                title = f"ID: {id} | {element} [{itype}]"
                                des = f"{tier} | Amount: {amount} | {inuse} In-Use"

                                stuff.update({title: des})

                    stuffs = list(stuff.keys())
                    composite_embed = [
                        stuffs[x : x + 10] for x in range(0, len(stuffs), 10)
                    ]

                    for items in composite_embed:
                        page += 1
                        embed = discord.Embed(
                            title=f"{ctx.author.display_name}'s Bag",
                            colour=discord.Colour.gold(),
                            description="Your items are shown below:",
                        )
                        embed.set_author(
                            name=ctx.author.display_name,
                            icon_url=ctx.author.display_avatar,
                        )
                        for x in items:
                            embed.add_field(name=x, value=stuff[x], inline=False)
                        embed.set_footer(text=f"Page {page} of {len(composite_embed)}")
                        embed.set_thumbnail(
                            url="https://media.discordapp.net/attachments/925081269178617856/1142129611602407495/208hdmZkcxN1j6H5aKL6--1--nmn88.png"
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
                        description="You don't own any weapons",
                    )
                    embed.set_author(
                        name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                    )
                    await ctx.send(embed=embed)

    @bag.command(name="sort", with_app_command=True)
    @commands.cooldown(1, 5, commands.BucketType.user)
    async def sort(self, ctx):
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
            weapons = query["bag"]
            new = []
            tiers = []
            for x in weapons:
                new.append(x)
                query2 = self.weapondb.find_one({"weapon": x})
                tiers.append(query2["star"])

            new = self.mess.sort(tiers, new)
            self.playerdb.update_one({"uid": user}, {"$set": {"bag": new}})

            embed = discord.Embed(
                title="Bag Sorted",
                color=discord.Color.gold(),
                description="Your bag is now sorted by **Rarity**",
            )
            embed.set_author(
                name=ctx.author.display_name,
                icon_url=ctx.author.display_avatar,
            )
            await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(BagCog(bot))
