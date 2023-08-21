import discord
from discord.ext import commands
from easy.comma import Comma
from pymongo import MongoClient
import random


class SimpleEconCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        self.client = MongoClient("mongodb://localhost:27017")
        self.playerdb = self.client.paikitty.player
        self.coma = Comma()

    @commands.hybrid_command(name="balance", with_app_command=True, aliases=["bal"])
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def balance(self, ctx):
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
            # Loads all of the player's assets
            painom = query["painom"]
            paigem = query["paigem"]
            wish = query["wish"]
            lucky = query["lucky"]

            embed = discord.Embed(
                title=ctx.author.display_name + "'s Balance",
                color=discord.Color.gold(),
                description=f"\n**Painom:** {self.coma.comma(painom)}\n**Paigem:** {self.coma.comma(paigem)}\n**Wish:** {self.coma.comma(wish)}\n**Lucky Wish:** {self.coma.comma(lucky)}",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            embed.set_thumbnail(
                url="https://images-ext-1.discordapp.net/external/nUzg6CnEriXyHzF2ux1sgnOQFcDwxnetX4SUtQO0Rmw/%3Fsize%3D4096/https/cdn.discordapp.com/avatars/902284084741546014/9104d61c1b0933f0adc6a6a5485ec48d.png"
            )
            await ctx.send(embed=embed)

    @commands.hybrid_command(name="beg", with_app_command=True)
    @commands.cooldown(1, 300, commands.BucketType.user)
    async def beg(self, ctx):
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
            amount = random.randint(0, 2000)
            # Loading painom into the player's balance
            self.playerdb.update_one(
                {"uid": user}, {"$set": {"painom": query["painom"] + amount}}
            )

            await ctx.send(
                f"**{ctx.author.display_name}**, it seems today was your lucky day. Morax shat **{amount}** painoms into your hands"
            )

    @commands.hybrid_command(name="give", with_app_command=True)
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def give(self, ctx, user: discord.Member = None, amount: int = 0):
        author = ctx.author.id
        query = self.playerdb.find_one({"uid": author})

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
            if not bool(user):
                embed = discord.Embed(
                    title="Usage Example",
                    color=discord.Color.gold(),
                    description="**Example:** `/give {@user} {amount}`",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            elif amount <= 0:
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="The amount of Painom must be greater than zero",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            else:
                userid = user.id
                query2 = self.playerdb.find_one({"uid": userid})

                if not bool(query2):
                    embed = discord.Embed(
                        title="⚠️Command Failed⚠️",
                        color=discord.Color.red(),
                        description=f"**{user.display_name}** doesn't appear to have started their adventure yet in the PaiVerse.",
                    )
                    embed.set_author(
                        name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                    )
                    await ctx.send(embed=embed)
                else:
                    if query["painom"] < amount:
                        embed = discord.Embed(
                            title="⚠️Command Failed⚠️",
                            color=discord.Color.red(),
                            description="The amount of Painom is greater than your balance",
                        )
                        embed.set_author(
                            name=ctx.author.display_name,
                            icon_url=ctx.author.display_avatar,
                        )
                        await ctx.send(embed=embed)
                        await ctx.send("Amount is greater than balance")
                    else:
                        # Take Paimon from your balance and give it to the other user
                        self.playerdb.update_one(
                            {"uid": author},
                            {"$set": {"painom": query["painom"] - amount}},
                        )
                        self.playerdb.update_one(
                            {"uid": userid},
                            {"$set": {"painom": query2["painom"] + amount}},
                        )

                        await ctx.send(
                            f"**{user.display_name}** recieved **{amount}** painoms"
                        )
                        await user.send(
                            f"You recieved **{amount}** painoms from **{ctx.author.display_name}**"
                        )

    @commands.hybrid_command(name="shop", with_app_command=True)
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def shop(self, ctx):
        embed = discord.Embed(
            title="PaiKitty Shop",
            color=discord.Color.gold(),
            description="\n**ID: 1 | Wish:** 160 Painoms\n**ID: 2 | Lucky Wish:** 16000 Painoms",
        )
        embed.set_image(
            url="https://cdn.discordapp.com/attachments/1128005707971711066/1132110226552782938/mJGAGONcia2hXGu2iuvX--1--ndrjd.png"
        )
        embed.set_footer(
            text="Format [id# | item: price] Use command [/buy {id} {amount}] (Shop is limited to wishes ATM)"
        )
        await ctx.send(embed=embed)

    @commands.hybrid_command(name="buy", with_app_command=True)
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def buy(self, ctx, id: int = 0, amount: int = 1):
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
            if amount <= 0:
                embed = discord.Embed(
                    title="Usage Example",
                    color=discord.Color.gold(),
                    description="**Example:** `/buy {id from shop} {amount}`",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            elif id == 1:
                if query["painom"] >= 160 * amount:
                    self.playerdb.update_one(
                        {"uid": user},
                        {
                            "$set": {
                                "painom": query["painom"] - (amount * 160),
                                "wish": query["wish"] + amount,
                            }
                        },
                    )
                    await ctx.send(
                        f"**Transaction Successful** You bought **{amount} wish** for **{amount*160}** painoms"
                    )
                else:
                    embed = discord.Embed(
                        title="⚠️Command Failed⚠️",
                        color=discord.Color.red(),
                        description="The price of the items are greater than your balance",
                    )
                    embed.set_author(
                        name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                    )
                    await ctx.send(embed=embed)
            elif id == 2:
                if query["painom"] >= 16000 * amount:
                    self.playerdb.update_one(
                        {"uid": user},
                        {
                            "$set": {
                                "painom": query["painom"] - (amount * 16000),
                                "lucky": query["lucky"] + amount,
                            }
                        },
                    )
                    await ctx.send(
                        f"**Transaction Successful** You bought **{amount} lucky wish** for **{amount*16000}** painoms"
                    )
                else:
                    embed = discord.Embed(
                        title="⚠️Command Failed⚠️",
                        color=discord.Color.red(),
                        description="The price of the items are greater than your balance",
                    )
                    embed.set_author(
                        name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                    )
                    await ctx.send(embed=embed)
            else:
                embed = discord.Embed(
                    title="Usage Example",
                    color=discord.Color.gold(),
                    description="**Example:** `/buy {id from shop} {amount}`",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(SimpleEconCog(bot))
