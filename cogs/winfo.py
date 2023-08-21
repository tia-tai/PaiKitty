import discord
from discord.ext import commands
from pymongo import MongoClient
from easy.interaction import Dex_Buttons
from easy.autofill import AutoFill
from easy.interaction import Delete_Buttons


class WinfoCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        self.client = MongoClient("mongodb://localhost:27017")
        self.weapondb = self.client.paikitty.weapons
        self.weapon_types = ["sword", "claymore", "catalyst", "polearm", "bow"]

    @commands.hybrid_command(name="weapon", with_app_command=True, aliases=["wdex"])
    @commands.cooldown(1, 5, commands.BucketType.user)
    async def weapon(self, ctx, filter: str = "None"):
        filter = filter.lower()
        if filter not in self.weapon_types:
            wquery = self.weapondb.find()
        else:
            wquery = self.weapondb.find({"type": filter})

        weapons = []
        for x in wquery:
            weapons.append(x["weapon"])

        composite_weapons = [weapons[x : x + 10] for x in range(0, len(weapons), 10)]
        pages = []
        page = 0

        for elements in composite_weapons:
            page += 1
            stuff = {}
            for element in elements:
                query = self.weapondb.find_one({"weapon": element})
                wtype = query["type"].title()
                atk = query["atk"]
                tier = ""

                for x in range(0, query["star"]):
                    tier += "⭐"

                string = f"**Weapon Type:** {wtype} | **ATK:** {atk}"
                stuff.update({f"{element} {tier}": string})

            stuffs = list(stuff.keys())
            embed = discord.Embed(
                title="PaiDex.Weapons",
                colour=discord.Colour.gold(),
                description="All the weapons currently equipable are shown below:",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            for x in range(0, len(stuffs)):
                embed.add_field(name=stuffs[x], value=stuff[stuffs[x]], inline=False)
            embed.set_footer(text=f"Page {page} of {len(composite_weapons)}")
            embed.set_thumbnail(
                url="https://images-ext-1.discordapp.net/external/nUzg6CnEriXyHzF2ux1sgnOQFcDwxnetX4SUtQO0Rmw/%3Fsize%3D4096/https/cdn.discordapp.com/avatars/902284084741546014/9104d61c1b0933f0adc6a6a5485ec48d.png"
            )
            pages.append(embed)

        dex_buttons = Dex_Buttons()
        dex_buttons.data = pages
        dex_buttons.author = ctx.author
        await dex_buttons.send(ctx)

    @commands.hybrid_command(name="winfo", with_app_command=True)
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def winfo(self, ctx, *, weapon: str = None):
        if not bool(weapon):
            embed = discord.Embed(
                title="Usage Example",
                color=discord.Color.gold(),
                description="**Example:** `/winfo {full weapon name}`",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            weapon = weapon.title().replace("'", "\u2019").replace("\u2019S", "\u2019s")

            autofill = AutoFill().weapon(weapon)

            wquery = self.weapondb.find_one({"weapon": autofill})

            if bool(wquery):
                wtype = wquery["type"].title()
                tier = ""

                for x in range(0, wquery["star"]):
                    tier += "⭐"

                atk = wquery["atk"]
                img = wquery["image"]

                embed = discord.Embed(
                    title=f"{weapon}",
                    color=discord.Color.gold(),
                    description=f"**Tier:** {tier}\n**Weapon Type:** {wtype}\n**ATK BUFF:** {atk}",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                embed.set_thumbnail(url=img)
                dex_buttons = Delete_Buttons()
                dex_buttons.data = embed
                dex_buttons.author = ctx.author
                await dex_buttons.send(ctx)
            else:
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="The weapon you entered does not seem to exist. Try again with the full name of the weapon",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(WinfoCog(bot))
