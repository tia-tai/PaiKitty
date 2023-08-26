import discord
from discord.ext import commands
from pymongo import MongoClient
from easy.element import Element
from easy.filter import Filter
from easy.interaction import Dex_Buttons
from easy.autofill import AutoFill
from easy.interaction import Delete_Buttons


class CinfoCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        self.client = MongoClient("mongodb://localhost:27017")
        self.chardb = self.client.paikitty.characters
        self.abildb = self.client.paikitty.ability
        self.convert = Element()

    @commands.hybrid_command(name="dex", with_app_command=True)
    @commands.cooldown(1, 5, commands.BucketType.user)
    async def dex(self, ctx, *, filter: str = "none"):
        # Filter out the characters that will be shown in the dex
        fil_ele, fil_ability, fil_wtype = Filter().cfilter(filter)
        characters = []
        for x in self.chardb.find():
            if x["element"] in fil_ele and x["ability"] in fil_ability:
                if x["type"] in fil_wtype:
                    characters.append(x["character"])

        composite_characters = [
            characters[x : x + 10] for x in range(0, len(characters), 10)
        ]
        pages = []
        page = 0

        for elements in composite_characters:
            stuff = {}
            page += 1
            for element in elements:
                cquery = self.chardb.find_one({"character": element})
                hp = cquery["hp"]
                atk = cquery["atk"]
                defe = cquery["def"]
                spe = cquery["spe"]
                ele = cquery["element"]
                abi = cquery["ability"]

                string = (
                    f"**HP:** {hp}  **ATK:** {atk}  **DEF:** {defe}  **SPE:** {spe}"
                )
                stuff.update(
                    {
                        f"{element} {self.convert.ele_emo(ele)} **Ability:** {abi}": string
                    }
                )

            stuffs = list(stuff.keys())
            embed = discord.Embed(
                title="PaiDex.Characters",
                colour=discord.Colour.gold(),
                description="All the characters currently playable are shown below:",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            for x in range(0, len(stuffs)):
                embed.add_field(name=stuffs[x], value=stuff[stuffs[x]], inline=False)
            embed.set_footer(text=f"Page {page} of {len(composite_characters)}")
            embed.set_thumbnail(
                url="https://images-ext-1.discordapp.net/external/nUzg6CnEriXyHzF2ux1sgnOQFcDwxnetX4SUtQO0Rmw/%3Fsize%3D4096/https/cdn.discordapp.com/avatars/902284084741546014/9104d61c1b0933f0adc6a6a5485ec48d.png"
            )
            pages.append(embed)

        dex_buttons = Dex_Buttons()
        dex_buttons.author = ctx.author
        dex_buttons.data = pages
        await dex_buttons.send(ctx)

    @commands.hybrid_command(name="minfo", with_app_command=True)
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def minfo(self, ctx, *, character: str = None):
        if not bool(character):
            embed = discord.Embed(
                title="Usage Example",
                color=discord.Color.gold(),
                description="**Example:** `/minfo {character name}`",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            # Makes sure that if the character has 2 word names, just the first of second word will be enough to find the character
            character = character.title()
            character = AutoFill().character(character)

            cquery = self.chardb.find_one({"character": character})

            if bool(cquery):
                stars = ""
                # Insert 1 star for each of the ranking
                for x in range(0, cquery["star"]):
                    stars += "⭐"

                hp = cquery["hp"]
                atk = cquery["atk"]
                defe = cquery["def"]
                spe = cquery["spe"]
                ability = cquery["ability"]
                ability_des = self.abildb.find_one({"ability": ability})["description"]
                ele = cquery["element"]
                image = cquery["image"]
                wtype = cquery["type"].title()
                origin = cquery["origin"]

                embed = discord.Embed(
                    title=f"{character}", color=self.convert.ele_color(ele)
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                embed.add_field(
                    name="__Stats__",
                    value=f"**Tier:** {stars}\n**Origin:** {origin}\n**Element:** {ele.title()} {self.convert.ele_emo(ele)}\n**HP:** {hp}\n**ATK:** {atk}\n**DEF:** {defe}\n**SPEED:** {spe}\n**Weapon Type:** {wtype}\n\n**__Ability__**\n**{ability}:** {ability_des}.",
                )
                embed.set_image(url=image)
                embed.set_thumbnail(
                    url="https://images-ext-1.discordapp.net/external/nUzg6CnEriXyHzF2ux1sgnOQFcDwxnetX4SUtQO0Rmw/%3Fsize%3D4096/https/cdn.discordapp.com/avatars/902284084741546014/9104d61c1b0933f0adc6a6a5485ec48d.png"
                )

                dex_buttons = Delete_Buttons()
                dex_buttons.data = embed
                dex_buttons.author = ctx.author
                await dex_buttons.send(ctx)
            else:
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="The character name you entered doesn't exist",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(CinfoCog(bot))
