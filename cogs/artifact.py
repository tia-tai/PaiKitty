import discord
from discord.ext import commands
from pymongo import MongoClient
from easy.interaction import Dex_Buttons
from easy.element import Element
from easy.misc import Misc
import random
from math import sqrt
from easy.interaction import Delete_Buttons


class ArtifactCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        self.client = MongoClient("mongodb://localhost:27017")
        self.playerdb = self.client.paikitty.player
        self.characterdb = self.client.paikitty.character
        self.artdb = self.client.painfo.artifacts
        self.artifactdb = self.client.paikitty.artifact

        self.elem = Element()
        self.misc = Misc()
        self.converto = {
            "flower": 0,
            "feather": 1,
            "hourglass": 2,
            "goblet": 3,
            "circlet": 4,
        }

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

        self.stat = ["crit rate", "crit dmg", "atk", "def", "hp" "element"]

    @commands.hybrid_group(name="artifact", with_app_command=True, aliases=["art"])
    @commands.cooldown(1, 5, commands.BucketType.user)
    async def artifact(self, ctx):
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
            query2 = self.artifactdb.find({"uid": user}).sort("id", 1)
            artifacts = []
            for x in query2:
                artifacts.append(x["id"])

            if not bool(artifacts):
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="You currently own no artifact",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            else:
                try:
                    composite_characters = [
                        artifacts[x : x + 10] for x in range(0, len(artifacts), 10)
                    ]
                    pages = []
                    page = 0
                    stuff = {}

                    for elements in composite_characters:
                        for element in elements:
                            query3 = self.artifactdb.find_one(
                                {"uid": user, "id": element}
                            )
                            name = query3["artifact"]
                            atype = query3["type"]
                            level = query3["level"]
                            equip = query3["equip"]
                            stats = 0
                            favorite = ":unlock:"
                            if bool(query3["crit rate"]):
                                stats += 1
                            if bool(query3["crit dmg"]):
                                stats += 1
                            if bool(query3["atk"]):
                                stats += 1
                            if bool(query3["def"]):
                                stats += 1
                            if bool(query3["hp"]):
                                stats += 1
                            if bool(query3["element"]):
                                stats += 1
                            if bool(query3["favorite"]):
                                favorite = ":lock:"

                            query4 = self.artdb.find_one({f"{atype}.name": name})
                            emoji = query4[atype]["emoji"]

                            title = f"{favorite} ID: {element} | {name} {emoji} [{atype.title()}]"
                            des = f"{equip} | {stats} stats | Level {level}"

                            stuff.update({title: des})

                    stuffs = list(stuff.keys())
                    composite_embed = [
                        stuffs[x : x + 10] for x in range(0, len(stuffs), 10)
                    ]

                    for items in composite_embed:
                        page += 1
                        embed = discord.Embed(
                            title=f"{ctx.author.display_name}'s Artifacts",
                            colour=discord.Colour.gold(),
                            description="Your artifacts are shown below:",
                        )
                        embed.set_author(
                            name=ctx.author.display_name,
                            icon_url=ctx.author.display_avatar,
                        )
                        for x in items:
                            embed.add_field(name=x, value=stuff[x], inline=False)
                        embed.set_footer(text=f"Page {page} of {len(composite_embed)}")
                        embed.set_thumbnail(
                            url="https://media.discordapp.net/attachments/925081269178617856/1142129037439942865/0EfFz1O5XRziT9bjOtQ6--1--df34v.png"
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
                        description="You don't own any artifacts",
                    )
                    embed.set_author(
                        name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                    )
                    await ctx.send(embed=embed)

    @commands.hybrid_command(name="ainfo", with_app_command=True)
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def ainfo(self, ctx, id: int = None):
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
        elif not bool(id):
            embed = discord.Embed(
                title="Usage Example",
                color=discord.Color.gold(),
                description="**Example:** `/ainfo {artifact id}`",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            query2 = self.artifactdb.find_one({"uid": user, "id": id})
            if not bool(query2):
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="The artifact ID you entered does not exist",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            else:
                name = query2["artifact"]
                atype = query2["type"]
                level = query2["level"]
                equip = query2["equip"]
                rate = int(query2["crit rate"] * 100)
                dmg = int(query2["crit dmg"] * 100)
                atk = int(query2["atk"] * 100)
                defi = query2["def"]
                hp = query2["hp"]
                ele = query2["element"]
                bonus = int(query2["bonus"] * 100)
                favorite = ":unlock:"
                if bool(query2["favorite"]):
                    favorite = ":lock:"

                query3 = self.artdb.find_one({f"{atype}.name": name})
                image = query3[atype]["image"]
                sets = query3["set"]

                embed = discord.Embed(
                    title=f"{favorite} {name} [{atype.title()}]",
                    color=discord.Color.gold(),
                    description=f"**Set:** {sets}\n**Level:** {level}\n**Holder:** {equip}",
                )
                embed.add_field(
                    name="__Stats:__",
                    value=f"**Crit Rate:** {rate}%\n**Crit DMG:** {dmg}%\n**ATK%:** {atk}%\n**DEF:** {defi}\n**HP:** {hp}\n**Element:** {str(ele).title()}\n**Element Bonus:** {bonus}%",
                )
                embed.set_thumbnail(url=image)
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )

                dex_buttons = Delete_Buttons()
                dex_buttons.data = embed
                dex_buttons.author = ctx.author
                await dex_buttons.send(ctx)

    @artifact.command(name="equip", with_app_command=True)
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def equip(self, ctx, character: int = 0, id: int = 0):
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
        elif not bool(character) or not bool(id):
            embed = discord.Embed(
                title="Usage Example",
                color=discord.Color.gold(),
                description="**Example:** `/artifact equip {character id} {artifact id}`",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            if len(query["characters"]) < character - 1 or character < 0:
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
                query2 = self.artifactdb.find_one({"uid": user, "id": id})
                if not bool(query2):
                    embed = discord.Embed(
                        title="⚠️Command Failed⚠️",
                        color=discord.Color.red(),
                        description="The artifact ID you entered does not exist",
                    )
                    embed.set_author(
                        name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                    )
                    await ctx.send(embed=embed)

                elif bool(query2["equip"]):
                    equip = query2["equip"]
                    embed = discord.Embed(
                        title="⚠️Command Failed⚠️",
                        color=discord.Color.red(),
                        description=f"The artifact is held by **{equip}**. Use `/artifact unequip` first to take the artifact from **{equip}**",
                    )
                    embed.set_author(
                        name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                    )
                    await ctx.send(embed=embed)
                else:
                    query3 = self.characterdb.find_one(
                        {"uid": user, "character": query["characters"][character - 1]}
                    )
                    atype = query2["type"]
                    index = self.converto[atype]
                    self.artifactdb.update_one(
                        {
                            "uid": user,
                            "artifact": query3["artifact"][index],
                            "equip": query3["character"],
                        },
                        {"$set": {"equip": None}},
                    )
                    self.characterdb.update_one(
                        {"uid": user, "character": query["characters"][character - 1]},
                        {"$set": {f"artifact.{index}": query2["artifact"]}},
                    )
                    self.artifactdb.update_one(
                        {"uid": user, "id": id},
                        {"$set": {"equip": query["characters"][character - 1]}},
                    )
                    character_name = query["characters"][character - 1]
                    artifact_name = query2["artifact"]
                    query3 = self.artdb.find_one({f"{atype}.name": artifact_name})
                    image = query3[atype]["image"]

                    embed = discord.Embed(
                        title="Success!",
                        color=discord.Color.gold(),
                        description=f"Your **{character_name}** has successfully equipped **{artifact_name}**",
                    )
                    embed.set_author(
                        name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                    )
                    embed.set_thumbnail(url=image)
                    await ctx.send(embed=embed)

    @artifact.command(name="unequip", with_app_command=True)
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def unequip(self, ctx, character: int = 0, atype: str = None):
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
        elif not bool(character) or not bool(atype):
            embed = discord.Embed(
                title="Usage Example",
                color=discord.Color.gold(),
                description="**Example:** `/artifact unequip {character id} {flower/feather/hourglass/goblet/circlet}`",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            atype = atype.lower()
            if len(query["characters"]) < character - 1 or character < 0:
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="The character ID you entered does not exist in your inventory",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            elif atype not in self.converto.keys():
                embed = discord.Embed(
                    title="Usage Example",
                    color=discord.Color.gold(),
                    description="**Example:** `/artifact unequip {character id} {flower/feather/hourglass/goblet/circlet}`",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            else:
                query2 = self.characterdb.find_one(
                    {"uid": user, "character": query["characters"][character - 1]}
                )
                index = self.converto[atype]
                self.artifactdb.update_one(
                    {
                        "uid": user,
                        "artifact": query2["artifact"][index],
                        "equip": query2["character"],
                    },
                    {"$set": {"equip": None}},
                )
                self.characterdb.update_one(
                    {"uid": user, "character": query["characters"][character - 1]},
                    {"$set": {f"artifact.{index}": "Empty"}},
                )
                character_name = query["characters"][character - 1]

                embed = discord.Embed(
                    title="Success!",
                    color=discord.Color.gold(),
                    description=f"Your **{character_name}** has successfully unequipped **{atype.title()}** artifact",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)

    @artifact.command(name="upgrade", with_app_command=True, aliases=["up"])
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def upgrade(self, ctx, artifact: int = 0, lvl: str = None):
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
        elif not bool(artifact) or not bool(lvl):
            embed = discord.Embed(
                title="Usage Example",
                color=discord.Color.gold(),
                description="**Example:** `/artifact upgrade {artifact id} {Level/Max}`",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            query2 = self.artifactdb.find_one({"uid": user, "id": artifact})
            if not bool(query2):
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="The artifact ID you entered does not exist",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            elif lvl.lower() == "max":
                materials = self.artifactdb.count_documents(
                    {"favorite": False, "equip": None, "uid": user}
                )
                currentexp = query2["exp"]
                lvl = int(sqrt(((materials * 2500) + currentexp) / 200))
            else:
                lvl = int(lvl)

            if not bool(query2):
                pass
            elif query2["level"] >= lvl or lvl > 20:
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="The level must be greater than the current level and no greater than level 20",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            else:
                name = query2["artifact"]
                currentexp = query2["exp"]
                expneeded = (200 * (lvl**2)) - currentexp
                materialcost = (int(expneeded / 2500)) + 1
                wastedexp = (materialcost * 2500) - expneeded
                totalexp = (materialcost * 2500) + currentexp - wastedexp
                currentlvl = query2["level"]
                statupgrade = int(lvl / 5) - int(currentlvl / 5)

                materials = self.artifactdb.count_documents(
                    {"favorite": False, "equip": None, "uid": user}
                )

                if materials < materialcost:
                    embed = discord.Embed(
                        title="⚠️Command Failed⚠️",
                        color=discord.Color.red(),
                        description=f"You don't have enough artifacts to upgrade **{name}** up to level __{lvl}__",
                    )
                    embed.set_author(
                        name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                    )
                    await ctx.send(embed=embed)
                elif expneeded > query["painom"]:
                    amountneeded = expneeded - query["painom"]
                    embed = discord.Embed(
                        title="⚠️Command Failed⚠️",
                        color=discord.Color.red(),
                        description=f"You don't have enough Painoms for the upgrade. __{amountneeded}__ more Painoms required",
                    )
                    embed.set_author(
                        name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                    )
                    await ctx.send(embed=embed)
                else:
                    query3 = (
                        self.artifactdb.find(
                            {"favorite": False, "equip": None, "uid": user}
                        )
                        .sort("id", -1)
                        .limit(materialcost)
                    )

                    for x in query3:
                        self.artifactdb.delete_one(
                            {
                                "favorite": False,
                                "equip": None,
                                "uid": user,
                                "id": x["id"],
                            }
                        )

                    self.playerdb.update_one(
                        {"uid": user}, {"$set": {"painom": query["painom"] - expneeded}}
                    )

                    rate = query2["crit rate"]
                    dmg = query2["crit dmg"]
                    atk = query2["atk"]
                    defi = query2["def"]
                    hp = query2["hp"]
                    ele = query2["element"]
                    bonus = query2["bonus"]
                    for x in range(statupgrade):
                        stats = random.choice(self.stat)

                        if "crit rate" == stats:
                            rate += random.uniform(0.02, 0.1)
                        if "crit dmg" == stats:
                            dmg += random.uniform(0.02, 0.1)
                        if "atk" == stats:
                            atk += random.uniform(0.02, 0.1)
                        if "def" == stats:
                            defi += random.randint(40, 90)
                        if " hp" == stats:
                            hp += random.randint(150, 300)
                        if "element" == stats:
                            if not bool(ele):
                                ele = random.choice(self.elements)
                            bonus += random.uniform(0.02, 0.1)
                    self.artifactdb.update_one(
                        {"uid": user, "id": artifact},
                        {
                            "$set": {
                                "level": lvl,
                                "exp": totalexp,
                                "crit rate": rate,
                                "crit dmg": dmg,
                                "atk": atk,
                                "def": defi,
                                "hp": hp,
                                "element": ele,
                                "bonus": bonus,
                            }
                        },
                    )

                    atype = query2["type"]
                    query4 = self.artdb.find_one({f"{atype}.name": name})
                    image = query4[atype]["image"]

                    embed = discord.Embed(
                        title="Upgrade Success!",
                        color=discord.Color.gold(),
                        description=f"**{name}** has been upgraded to level __{lvl}__.\n**Cost:**\n**x{materialcost}** Artifacts\n**{expneeded}** Painoms",
                    )
                    embed.set_footer(text=f"{wastedexp} EXP was wasted in the process")
                    embed.set_author(
                        name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                    )
                    embed.set_thumbnail(url=image)
                    await ctx.send(embed=embed)

    @artifact.command(name="lock", with_app_command=True)
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def lock(self, ctx, artifact: int = 0):
        user = ctx.author.id
        query = self.playerdb.find_one({"uid": user})
        query2 = self.artifactdb.find_one({"uid": user, "id": artifact})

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
        elif not bool(query2):
            embed = discord.Embed(
                title="Usage Example",
                color=discord.Color.gold(),
                description="**Example:** `/artifact lock {artifact id}`",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            self.artifactdb.update_one(
                {"uid": user, "id": artifact}, {"$set": {"favorite": True}}
            )
            name = query2["artifact"]
            embed = discord.Embed(
                title="Locked Successfully!",
                color=discord.Color.gold(),
                description=f"**{name}** is locked",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)

    @artifact.command(name="unlock", with_app_command=True)
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def unlock(self, ctx, artifact: int = 0):
        user = ctx.author.id
        query = self.playerdb.find_one({"uid": user})
        query2 = self.artifactdb.find_one({"uid": user, "id": artifact})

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
        elif not bool(query2):
            embed = discord.Embed(
                title="Usage Example",
                color=discord.Color.gold(),
                description="**Example:** `/artifact unlock {artifact id}`",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            self.artifactdb.update_one(
                {"uid": user, "id": artifact}, {"$set": {"favorite": False}}
            )
            name = query2["artifact"]

            embed = discord.Embed(
                title="Unlocked Successfully!",
                color=discord.Color.gold(),
                description=f"**{name}** is unlocked",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(ArtifactCog(bot))
