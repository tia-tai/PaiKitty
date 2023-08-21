import discord
from discord.ext import commands
from pymongo import MongoClient


class EquipCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        self.client = MongoClient("mongodb://localhost:27017")
        self.playerdb = self.client.paikitty.player
        self.chardb = self.client.paikitty.characters
        self.characterdb = self.client.paikitty.character
        self.bagdb = self.client.paikitty.bag

    @commands.hybrid_command(name="select", with_app_command=True)
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def select(self, ctx, id: int = 0):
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
            if not bool(id):
                embed = discord.Embed(
                    title="Usage Example",
                    color=discord.Color.gold(),
                    description="**Example:** `/select {character id}`",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            else:
                if len(query["characters"]) < id or id < 0:
                    embed = discord.Embed(
                        title="⚠️Command Failed⚠️",
                        color=discord.Color.red(),
                        description="The character ID you entered does not exist in your inventory",
                    )
                    embed.set_author(
                        name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                    )
                    await ctx.send(embed=embed)
                else:
                    character_name = query["characters"][id - 1]
                    self.playerdb.update_one(
                        {"uid": user}, {"$set": {"selected": character_name}}
                    )

                    cquery = self.chardb.find_one({"character": character_name})
                    image = cquery["image"]

                    embed = discord.Embed(
                        title="Character Successfully Selected",
                        color=discord.Color.gold(),
                        description=f"**{character_name}** has been selected to aid you in defeating foes.",
                    )
                    embed.set_author(
                        name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                    )
                    embed.set_thumbnail(url=image)
                    await ctx.send(embed=embed)

    @commands.hybrid_command(name="equip", with_app_command=True)
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def equip(self, ctx, character: int = 0, weapon: int = 0):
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
        elif character <= 0 or weapon <= 0:
            embed = discord.Embed(
                title="Usage Example",
                color=discord.Color.gold(),
                description="**Example:** `/equip {character id} {weapon id}`",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            if len(query["characters"]) < character or len(query["bag"]) < weapon:
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="The character ID or weapon ID you entered does not exist in your inventory",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            else:
                character_name = query["characters"][character - 1]
                weapon_name = query["bag"][weapon - 1]
                cquery = self.chardb.find_one({"character": character_name})
                query2 = self.bagdb.find_one({"uid": user, "item": weapon_name})

                if query2["in-use"] == query2["amount"]:
                    embed = discord.Embed(
                        title="⚠️Command Failed⚠️",
                        color=discord.Color.red(),
                        description=f"All of your **{weapon_name}** are in use",
                    )
                    embed.set_author(
                        name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                    )
                    await ctx.send(embed=embed)
                else:
                    wtype = cquery["type"]
                    if wtype != query2["type"]:
                        embed = discord.Embed(
                            title="⚠️Command Failed⚠️",
                            color=discord.Color.red(),
                            description=f"**{character_name}** can only be equip with **{wtype}** weapons",
                        )
                        embed.set_author(
                            name=ctx.author.display_name,
                            icon_url=ctx.author.display_avatar,
                        )
                        await ctx.send(embed=embed)
                    else:
                        self.bagdb.update_one(
                            {"uid": user, "item": weapon_name},
                            {"$set": {"in-use": query2["in-use"] + 1}},
                        )
                        query3 = self.characterdb.find_one(
                            {"uid": user, "character": character_name}
                        )
                        if query3["weapon"] != "No Weapon":
                            query4 = self.bagdb.find_one(
                                {"uid": user, "item": query3["weapon"]}
                            )
                            self.bagdb.update_one(
                                {"uid": user, "item": query3["weapon"]},
                                {"$set": {"in-use": query4["in-use"] - 1}},
                            )

                        self.characterdb.update_one(
                            {"uid": user, "character": character_name},
                            {"$set": {"weapon": weapon_name}},
                        )

                        image = cquery["image"]

                        embed = discord.Embed(
                            title="Success",
                            color=discord.Color.gold(),
                            description=f"**{character_name}** has been equipped with **{weapon_name}**",
                        )
                        embed.set_author(
                            name=ctx.author.display_name,
                            icon_url=ctx.author.display_avatar,
                        )
                        embed.set_thumbnail(url=image)
                        await ctx.send(embed=embed)

    @commands.hybrid_command(name="unequip", with_app_command=True)
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def unequip(self, ctx, character: int = 0):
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
        elif character <= 0:
            embed = discord.Embed(
                title="Usage Example",
                color=discord.Color.gold(),
                description="**Example:** `/unequip {character id}`",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            if len(query["characters"]) < character:
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="The character ID you entered does not exist in your inventory",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            else:
                character_name = query["characters"][character - 1]
                query2 = self.characterdb.find_one(
                    {"uid": user, "character": character_name}
                )
                weapon_name = query2["weapon"]

                if weapon_name == "No Weapon":
                    embed = discord.Embed(
                        title="⚠️Command Failed⚠️",
                        color=discord.Color.red(),
                        description=f"**{character_name}** is not equipt with a weapon",
                    )
                    embed.set_author(
                        name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                    )
                    await ctx.send(embed=embed)
                else:
                    query3 = self.bagdb.find_one({"uid": user, "item": weapon_name})
                    self.bagdb.update_one(
                        {"uid": user, "item": weapon_name},
                        {"$set": {"in-use": query3["in-use"] - 1}},
                    )
                    self.characterdb.update_one(
                        {"uid": user, "character": character_name},
                        {"$set": {"weapon": "No Weapon"}},
                    )

                    cquery = self.chardb.find_one({"character": character_name})
                    image = cquery["image"]

                    embed = discord.Embed(
                        title="Success",
                        color=discord.Color.gold(),
                        description=f"**{weapon_name}** was unequipped from **{character_name}**",
                    )
                    embed.set_author(
                        name=ctx.author.display_name,
                        icon_url=ctx.author.display_avatar,
                    )
                    embed.set_thumbnail(url=image)
                    await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(EquipCog(bot))
