import discord
from discord.ext import commands
from pymongo import MongoClient
from easy.interaction import Dex_Buttons
from easy.element import Element
from easy.misc import Misc


class ArtifactCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        self.client = MongoClient("mongodb://localhost:27017")
        self.playerdb = self.client.paikitty.player
        self.characterdb = self.client.paikitty.character
        self.artdb = self.client.paikitty.artifacts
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

    @commands.hybrid_group(name="artifact", with_app_command=True, aliases=["art"])
    async def artifact(self, ctx):
        user = ctx.author.id
        query = self.playerdb.find_one({"uid": user})

        if not bool(query):
            await ctx.send("Use `7start` to began your adventure")
        else:
            query2 = self.artifactdb.find({"uid": user}).sort("id", 1)
            artifacts = []
            for x in query2:
                artifacts.append(x["id"])

            composite_characters = [
                artifacts[x : x + 10] for x in range(0, len(artifacts), 10)
            ]
            pages = []
            page = 0
            stuff = {}

            for elements in composite_characters:
                for element in elements:
                    query3 = self.artifactdb.find_one({"uid": user, "id": element})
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

                    title = (
                        f"{favorite} ID: {element} | {name} {emoji} [{atype.title()}]"
                    )
                    des = f"{equip} | {stats} stats | Level {level}"

                    stuff.update({title: des})

            stuffs = list(stuff.keys())
            composite_embed = [stuffs[x : x + 10] for x in range(0, len(stuffs), 10)]

            for items in composite_embed:
                page += 1
                embed = discord.Embed(
                    title=f"{ctx.author.display_name}'s Artifacts",
                    colour=discord.Colour.gold(),
                    description="Your artifacts are shown below:",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                for x in items:
                    embed.add_field(name=x, value=stuff[x], inline=False)
                embed.set_footer(text=f"Page {page} of {len(composite_embed)}")
                embed.set_thumbnail(
                    url="https://images-ext-1.discordapp.net/external/nUzg6CnEriXyHzF2ux1sgnOQFcDwxnetX4SUtQO0Rmw/%3Fsize%3D4096/https/cdn.discordapp.com/avatars/902284084741546014/9104d61c1b0933f0adc6a6a5485ec48d.png?width=624&height=624"
                )
                pages.append(embed)

            dex_buttons = Dex_Buttons()
            dex_buttons.data = pages
            dex_buttons.author = ctx.author
            await dex_buttons.send(ctx)

    @commands.hybrid_command(name="ainfo", with_app_command=True)
    async def ainfo(self, ctx, id: int = None):
        user = ctx.author.id
        query = self.playerdb.find_one({"uid": user})

        if not bool(query):
            await ctx.send("Use `7start` to began your adventure")
        elif not bool(id):
            await ctx.send("Use command like `7ainfo {artifact id}`")
        else:
            query2 = self.artifactdb.find_one({"uid": user, "id": id})
            if not bool(query2):
                await ctx.send("Invalid ID")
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
                await ctx.send(embed=embed)

    @artifact.command(name="equip", with_app_command=True)
    async def equip(self, ctx, character: int = 0, id: int = 0):
        user = ctx.author.id
        query = self.playerdb.find_one({"uid": user})

        if not bool(query):
            await ctx.send("Use `7start` to began your adventure")
        elif not bool(character) or not bool(id):
            await ctx.send(
                "Use command like `7artifact equip {character id} {artifact id}`"
            )
        else:
            if len(query["characters"]) < character - 1 or character < 0:
                await ctx.send("Invalid character ID")
            else:
                query2 = self.artifactdb.find_one({"uid": user, "id": id})
                if not bool(query2):
                    await ctx.send("Invalid artifact ID")
                elif bool(query2["equip"]):
                    equip = query2["equip"]
                    await ctx.send(f"This artifact is already equipt to **{equip}**")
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

                    await ctx.send(
                        f"**{character_name}** is now holding {artifact_name}"
                    )

    @artifact.command(name="unequip", with_app_command=True)
    async def unequip(self, ctx, character: int = 0, atype: str = None):
        user = ctx.author.id
        query = self.playerdb.find_one({"uid": user})

        if not bool(query):
            await ctx.send("Use `7start` to began your adventure")
        elif not bool(character) or not bool(atype):
            await ctx.send(
                "Use command like `7artifact unequip {character id} {flower/feather/hourglass/goblet/circlet}`"
            )
        else:
            atype = atype.lower()
            if len(query["characters"]) < character - 1 or character < 0:
                await ctx.send("Invalid character ID")
            elif atype not in self.converto.keys():
                await ctx.send(
                    "Use command like `7artifact unequip {character id} {flower/feather/hourglass/goblet/circlet}`"
                )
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

                await ctx.send(
                    f"**{atype.title()}** artifact has been removed from **{character_name}**"
                )


async def setup(bot):
    await bot.add_cog(ArtifactCog(bot))
