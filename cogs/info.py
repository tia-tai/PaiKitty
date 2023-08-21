import discord
from discord.ext import commands
from pymongo import MongoClient
from easy.interaction import TwoPage_Buttons
from easy.interaction import Delete_Buttons


class InfoCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        self.client = MongoClient("mongodb://localhost:27017")
        self.abildb = self.client.paikitty.ability

    @commands.hybrid_command(name="element", with_app_command=True, aliases=["ele"])
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def ele(self, ctx):
        pyro = "🍂 Dendro, 🧊 Cryo"
        dendro = "⛰️ Geo, 💦 Hydro"
        hydro = "🔥 Pyro"
        cryo = "🍂 Dendro, ⛰️ Geo"
        electro = "💦 Hydro, 🌪️ Anemo"
        geo = "🔥 Pyro, ⚡ Electro"
        anemo = "⛰️ Geo"
        photo = "👻 Shado"
        shado = "☀️ Photo"

        embed = discord.Embed(
            title="PaiDex.Elements",
            color=discord.Color.gold(),
            description="This list shows the advantage(Pyro is strong against Dendro) and weakness(Cryo is weak against Pyro) of each element.",
        )
        embed.set_author(
            name=ctx.author.display_name, icon_url=ctx.author.display_avatar
        )
        embed.add_field(name=f"Pyro 🔥-", value=pyro)
        embed.add_field(name=f"Dendro 🍂-", value=dendro)
        embed.add_field(name=f"Hydro 💦-", value=hydro)
        embed.add_field(name=f"Cryo 🧊-", value=cryo)
        embed.add_field(name=f"Electro ⚡-", value=electro)
        embed.add_field(name=f"Geo ⛰️-", value=geo)
        embed.add_field(name=f"Anemo 🌪️-", value=anemo)
        embed.add_field(name=f"Photo ☀️-", value=photo)
        embed.add_field(name=f"Shado 👻-", value=shado)
        embed.set_thumbnail(
            url="https://images-ext-1.discordapp.net/external/nUzg6CnEriXyHzF2ux1sgnOQFcDwxnetX4SUtQO0Rmw/%3Fsize%3D4096/https/cdn.discordapp.com/avatars/902284084741546014/9104d61c1b0933f0adc6a6a5485ec48d.png"
        )
        dex_buttons = Delete_Buttons()
        dex_buttons.data = embed
        dex_buttons.author = ctx.author
        await dex_buttons.send(ctx)

    @commands.hybrid_command(name="ability", with_app_command=True, aliases=["adex"])
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def ability(self, ctx):
        abilities = self.abildb.find()
        ability = []
        for x in abilities:
            ability.append(x["ability"])
        composite_abilities = [ability[x : x + 10] for x in range(0, len(ability), 10)]
        pages = []
        page = 0

        for elements in composite_abilities:
            stuff = {}
            page += 1
            for element in elements:
                query = self.abildb.find_one({"ability": element})
                des = query["description"]

                stuff.update({element: des})

            stuffs = list(stuff.keys())

            embed = discord.Embed(
                title="PaiDex.Abilities",
                colour=discord.Colour.gold(),
                description="All the abilities currently avaliable are shown below:",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            for x in range(0, len(stuffs)):
                embed.add_field(name=stuffs[x], value=stuff[stuffs[x]], inline=False)
            embed.set_footer(text=f"Page {page} of {len(composite_abilities)}")
            embed.set_thumbnail(
                url="https://images-ext-1.discordapp.net/external/nUzg6CnEriXyHzF2ux1sgnOQFcDwxnetX4SUtQO0Rmw/%3Fsize%3D4096/https/cdn.discordapp.com/avatars/902284084741546014/9104d61c1b0933f0adc6a6a5485ec48d.png"
            )
            pages.append(embed)

        dex_buttons = TwoPage_Buttons()
        dex_buttons.data = pages
        dex_buttons.author = ctx.author
        await dex_buttons.send(ctx)


async def setup(bot):
    await bot.add_cog(InfoCog(bot))
