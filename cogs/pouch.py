import discord
from discord.ext import commands
from pymongo import MongoClient
from easy.interaction import TwoPage_Buttons
from easy.interaction import Promote_Button
from easy.element import Element
from easy.misc import Misc


class PouchCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        self.client = MongoClient("mongodb://localhost:27017")
        self.playerdb = self.client.paikitty.player
        self.chardb = self.client.paikitty.characters
        self.characterdb = self.client.paikitty.character
        self.pouchdb = self.client.paikitty.pouch

        self.elem = Element()
        self.misc = Misc()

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

    @commands.hybrid_command(name="pouch", with_app_command=True)
    @commands.cooldown(1, 5, commands.BucketType.user)
    async def pouch(self, ctx):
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
            pages = []
            level = 0
            for x in range(2):
                level += 1
                l_stack = f"l{level}"
                query2 = self.pouchdb.find_one({"uid": user})
                item = [
                    "pyro spirit crystal",
                    "hydro spirit crystal",
                    "electro spirit crystal",
                    "cryo spirit crystal",
                    "geo spirit crystal",
                    "dendro spirit crystal",
                    "anemo spirit crystal",
                    "photo spirit crystal",
                    "shado spirit crystal",
                ]
                string = f"**__Level {level} Spirit Crystals__**\n"
                for x in query2:
                    if x in item:
                        amount = query2[x][l_stack]
                        ide = x.split()
                        string += f"**{self.elem.ele_crystal(ide[0])} {ide[0].title()}:** {amount}\n"

                embed = discord.Embed(
                    title=f"{ctx.author.display_name}'s Pouch",
                    color=discord.Color.gold(),
                    description=f"All of the items in your pouch are displayed below:\n\n{string}",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                embed.set_thumbnail(
                    url="https://media.discordapp.net/attachments/925081269178617856/1142132087684608131/QGDgbJCtCQ5oK0ZpivjH--1--24sid.png"
                )
                pages.append(embed)

            dex_buttons = TwoPage_Buttons()
            dex_buttons.data = pages
            dex_buttons.author = ctx.author
            await dex_buttons.send(ctx)

    @commands.hybrid_command(name="upgrade", with_app_command=True, aliases=["up"])
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def upgrade(self, ctx, element: str = None, amount: int = 0):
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
        elif not bool(amount) and not bool(element):
            embed = discord.Embed(
                title="Usage Example",
                color=discord.Color.gold(),
                description="**Example:** `/upgrade {element of spirit crystal} {amount of level 1 crystals}`",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        elif amount < 0:
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="The amount of spirit crystals you want to level up to level 2 must be a positive and non-zero amount",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        elif element.lower() not in self.elements:
            await ctx.send("Invalid element, please try again")
        else:
            query2 = self.pouchdb.find_one({"uid": user})
            element_full = element.lower() + " spirit crystal"
            count = query2[element_full]["l1"]
            if amount * 6 > count:
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description=f"You only have enough for **__{int(count/6)}__ Level 2 {element_full.title()} {self.elem.ele_crystal(element.lower())}**",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            else:
                total = count - amount * 6
                increase = query2[element_full]["l2"] + amount
                self.pouchdb.update_one(
                    {"uid": user},
                    {
                        "$set": {
                            f"{element_full}.l1": int(total),
                            f"{element_full}.l2": int(increase),
                        }
                    },
                )
                image = self.misc.shark(element_full.title())
                embed = discord.Embed(
                    title="UPGRADE SUCCESSFUl",
                    color=self.elem.ele_color(element.lower()),
                    description=f"**Material:**\n__{amount*6}__ Level 1 {element_full.title()} {self.elem.ele_crystal(element.lower())}\n\n**Upgraded Material:**\n__{amount}__ Level 2 {element_full.title()} {self.elem.ele_crystal(element.lower())}",
                )
                embed.set_thumbnail(url=image)
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)

    @commands.hybrid_command(name="promote", with_app_command=True)
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def promote(self, ctx, id: int = 0):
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
                description="**Example:** `/promote {character ID}`",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        elif id < 0 or id > len(query["characters"]):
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
            card = query["characters"][id - 1]
            query2 = self.characterdb.find_one({"uid": user, "character": card})
            cquery = self.chardb.find_one({"character": card})
            if query2["evo"] == 3:
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description=f"Your **__Terminus__ {card}** is already at max promotion",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                embed.set_thumbnail(url=cquery["image"])
                await ctx.send(embed=embed)
            elif query2["level"] < 100:
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description=f"**{card}** must be level 100 to promote",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                embed.set_thumbnail(url=cquery["image"])
                await ctx.send(embed=embed)
            else:
                query3 = self.pouchdb.find_one({"uid": user})
                element = cquery["element"]
                evo = query2["evo"]

                if cquery["star"] == 5:
                    material = [400, 500]
                    cost = [60000, 100000]
                else:
                    material = [320, 420]
                    cost = [20000, 50000]

                if query3[f"{element} spirit crystal"][f"l{evo}"] < material[evo - 1]:
                    embed = discord.Embed(
                        title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                        description=f"You don't have enough Level {evo} {element} spirit crystals. The promotion requires **__{material[evo-1]}__ Level {evo-1} {element} spirit crystals**",
                    )
                    embed.set_author(
                        name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                    )
                    await ctx.send(embed=embed)
                elif query["painom"] < cost[evo - 1]:
                    embed = discord.Embed(
                        title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                        description=f"You don't have enough painom. The promotion costs **{cost[0]} Painoms**",
                    )
                    embed.set_author(
                        name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                    )
                    await ctx.send(embed=embed)
                else:
                    promote_buttons = Promote_Button()
                    promote_buttons.card = card
                    promote_buttons.material = material[evo - 1]
                    promote_buttons.cost = cost[evo - 1]
                    promote_buttons.painom = query["painom"]
                    promote_buttons.pouch = query3[f"{element} spirit crystal"][
                        f"l{evo}"
                    ]
                    promote_buttons.evo = evo
                    promote_buttons.crystal = f"{element} spirit crystal"
                    promote_buttons.level = f"Level {evo}"
                    promote_buttons.l = f"l{evo}"
                    promote_buttons.user = user
                    promote_buttons.author = ctx.author
                    await promote_buttons.send(ctx)


async def setup(bot):
    await bot.add_cog(PouchCog(bot))
