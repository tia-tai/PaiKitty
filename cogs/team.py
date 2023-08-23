import discord
from discord.ext import commands
from pymongo import MongoClient
from easy.misc import Misc
from easy.element import Element
from easy.comma import Comma


class TeamCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        self.client = MongoClient("mongodb://localhost:27017")
        self.playerdb = self.client.paikitty.player
        self.chardb = self.client.paikitty.characters
        self.characterdb = self.client.paikitty.character
        self.weapondb = self.client.paikitty.weapons
        self.artifactdb = self.client.paikitty.artifact
        self.tribedb = self.client.paikitty.tribe
        self.misc = Misc()
        self.element = Element()
        self.coma = Comma()

    @commands.hybrid_command(name="teams", with_app_command=True)
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def teams(self, ctx):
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
            teams = list(query["team"].keys())
            embed = discord.Embed(
                title=f"{ctx.author.display_name}'s Teams",
                color=discord.Color.gold(),
                description=f"Your teams are shown below:",
            )
            for x in teams:
                percentage = 0
                des = ""
                for y in query["team"][x]:
                    cquery = self.chardb.find_one({"character": y})
                    if bool(cquery):
                        percentage += 1
                        des += self.element.ele_emo(cquery["element"])
                embed.add_field(
                    name=f"**__Team {x}__**",
                    value=f"{percentage}/4 Full | {des}",
                    inline=False,
                )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            embed.set_thumbnail(
                url="https://images-ext-1.discordapp.net/external/nUzg6CnEriXyHzF2ux1sgnOQFcDwxnetX4SUtQO0Rmw/%3Fsize%3D4096/https/cdn.discordapp.com/avatars/902284084741546014/9104d61c1b0933f0adc6a6a5485ec48d.png"
            )
            await ctx.send(embed=embed)

    @commands.hybrid_group(
        name="team",
        with_app_command=True,
        pass_context=True,
        invoke_without_command=True,
    )
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def team(self, ctx):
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
            tribe_name = query["tribe"]
            if not bool(tribe_name):
                thp = 1
                tatk = 1
                tdef = 1
                tspe = 1
            else:
                tquery = self.tribedb.find_one({"tribe": tribe_name})
                thp = 1 + (tquery["hp"] * 0.02)
                tatk = 1 + (tquery["atk"] * 0.02)
                tdef = 1 + (tquery["def"] * 0.02)
                tspe = 1 + (tquery["spe"] * 0.02)

            team_name = list(query["team"].keys())[query["seteam"] - 1]
            team = query["team"][team_name]

            embed = discord.Embed(title=f"Team {team_name}", color=discord.Color.gold())
            hp = 0
            atk = 0
            defe = 0
            spe = 0
            id = 0

            for x in team:
                id += 1
                cquery = self.chardb.find_one({"character": x})
                if bool(cquery):
                    query2 = self.characterdb.find_one({"uid": user, "character": x})
                    level = query2["level"]
                    con = query2["cons"]
                    weapon = query2["weapon"]
                    evo = query2["evo"]
                    ele = cquery["element"]

                    if weapon == "No Weapon":
                        watk = 0
                    else:
                        wquery = self.weapondb.find_one({"weapon": weapon})
                        watk = (
                            wquery["atk"]
                            + (wquery["atk"] * 0.1 * level)
                            + (wquery["atk"] * 0.1 * 150 * (evo - 1))
                        )

                    hp_bonus = 0
                    atk_percent = 1.0
                    def_bonus = 0
                    ele_bonus = 1.0
                    for artifact in query2["artifact"]:
                        if artifact == "Empty":
                            pass
                        else:
                            query3 = self.artifactdb.find_one(
                                {
                                    "uid": user,
                                    "artifact": artifact,
                                    "equip": x,
                                }
                            )

                            hp_bonus += query3["hp"]
                            atk_percent += query3["atk"]
                            def_bonus += query3["def"]

                            if query3["element"] == ele:
                                ele_bonus += float(query3["bonus"] / 100)

                    hp += int(
                        (
                            cquery["hp"]
                            + (cquery["hp"] * 0.1 * level)
                            + ((cquery["hp"]) * 0.1 * 150 * (evo - 1) + hp_bonus)
                        )
                        * thp
                    )
                    atk += int(
                        (
                            cquery["atk"]
                            + (cquery["atk"] * 0.1 * level)
                            + ((cquery["atk"]) * 0.1 * 150 * (evo - 1))
                            + watk
                        )
                        * ele_bonus
                        * atk_percent
                        * tatk
                    )
                    defe += int(
                        (
                            cquery["def"]
                            + (cquery["def"] * 0.1 * level)
                            + ((cquery["def"]) * 0.1 * 150 * (evo - 1) + def_bonus)
                        )
                        * tdef
                    )
                    spe += int(
                        (
                            cquery["spe"]
                            + (cquery["spe"] * 0.1 * level)
                            + ((cquery["spe"]) * 0.1 * 150 * (evo - 1))
                        )
                        * tspe
                    )

                    embed.add_field(
                        name=f"__Position #{id}__",
                        value=f"C{con} __{self.misc.promo_rank(evo)}__ {x} [Lvl {level}] {self.element.ele_emo(ele)}",
                        inline=False,
                    )
                else:
                    embed.add_field(
                        name=f"__Position #{id}__", value=f"Empty", inline=False
                    )

            embed.add_field(
                name="__Total Stat__",
                value=f"**HP:** {self.coma.comma(hp)}\n**ATK:** {self.coma.comma(atk)}\n**DEF:** {self.coma.comma(defe)}\n**SPE:** {self.coma.comma(spe)}\n\n**TOTAL:** {self.coma.comma(hp+atk+defe+spe)}",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            embed.set_thumbnail(
                url="https://images-ext-1.discordapp.net/external/nUzg6CnEriXyHzF2ux1sgnOQFcDwxnetX4SUtQO0Rmw/%3Fsize%3D4096/https/cdn.discordapp.com/avatars/902284084741546014/9104d61c1b0933f0adc6a6a5485ec48d.png"
            )
            await ctx.send(embed=embed)

    @team.command(name="select", with_app_command=True)
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def select(self, ctx, name: str = None):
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
        elif not bool(name):
            embed = discord.Embed(
                title="Usage Example",
                color=discord.Color.gold(),
                description="**Example:** `/team select {team name}`",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        elif name not in query["team"]:
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="You do not have a team with that name. Make sure to type the exact team name as it's case sensitive",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            selected = list(query["team"].keys()).index(name) + 1
            self.playerdb.update_one({"uid": user}, {"$set": {"seteam": selected}})

            await ctx.send(f"You've successfully deployed **Team {name}**")

    @team.command(name="view", with_app_command=True)
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def view(self, ctx, name: str = None):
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
        elif not bool(name):
            embed = discord.Embed(
                title="Usage Example",
                color=discord.Color.gold(),
                description="**Example:** `/team view {team name}`",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        elif name not in query["team"]:
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="You do not have a team with that name. Make sure to type the exact team name as it's case sensitive",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            team = query["team"][name]

            embed = discord.Embed(title=f"Team {name}", color=discord.Color.gold())
            hp = 0
            atk = 0
            defe = 0
            spe = 0
            id = 0

            for x in team:
                id += 1
                cquery = self.chardb.find_one({"character": x})
                if bool(cquery):
                    query2 = self.characterdb.find_one({"uid": user, "character": x})
                    level = query2["level"]
                    con = query2["cons"]
                    weapon = query2["weapon"]
                    evo = query2["evo"]
                    ele = cquery["element"]

                    if weapon == "No Weapon":
                        watk = 0
                    else:
                        wquery = self.weapondb.find_one({"weapon": weapon})
                        watk = (
                            wquery["atk"]
                            + (wquery["atk"] * 0.1 * level)
                            + (wquery["atk"] * 0.1 * 150 * (evo - 1))
                        )

                    hp_bonus = 0
                    atk_percent = 1.0
                    def_bonus = 0
                    ele_bonus = 1.0
                    for artifact in query2["artifact"]:
                        if artifact == "Empty":
                            pass
                        else:
                            query3 = self.artifactdb.find_one(
                                {
                                    "uid": user,
                                    "artifact": artifact,
                                    "equip": x,
                                }
                            )

                            hp_bonus += query3["hp"]
                            atk_percent += query3["atk"]
                            def_bonus += query3["def"]

                            if query3["element"] == ele:
                                ele_bonus += float(query3["bonus"] / 100)

                    hp += int(
                        cquery["hp"]
                        + (cquery["hp"] * 0.1 * level)
                        + ((cquery["hp"]) * 0.1 * 150 * (evo - 1) + hp_bonus)
                    )
                    atk += int(
                        (
                            cquery["atk"]
                            + (cquery["atk"] * 0.1 * level)
                            + ((cquery["atk"]) * 0.1 * 150 * (evo - 1))
                            + watk
                        )
                        * ele_bonus
                        * atk_percent
                    )
                    defe += int(
                        cquery["def"]
                        + (cquery["def"] * 0.1 * level)
                        + ((cquery["def"]) * 0.1 * 150 * (evo - 1) + def_bonus)
                    )
                    spe += int(
                        cquery["spe"]
                        + (cquery["spe"] * 0.1 * level)
                        + ((cquery["spe"]) * 0.1 * 150 * (evo - 1))
                    )

                    embed.add_field(
                        name=f"__Position #{id}__",
                        value=f"C{con} __{self.misc.promo_rank(evo)}__ {x} [Lvl {level}] {self.element.ele_emo(ele)}",
                        inline=False,
                    )
                else:
                    embed.add_field(
                        name=f"__Position #{id}__", value=f"Empty", inline=False
                    )

            embed.add_field(
                name="__Total Stat__",
                value=f"**HP:** {self.coma.comma(hp)}\n**ATK:** {self.coma.comma(atk)}\n**DEF:** {self.coma.comma(defe)}\n**SPE:** {self.coma.comma(spe)}\n\n**TOTAL:** {self.coma.comma(hp+atk+defe+spe)}",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            embed.set_thumbnail(
                url="https://images-ext-1.discordapp.net/external/nUzg6CnEriXyHzF2ux1sgnOQFcDwxnetX4SUtQO0Rmw/%3Fsize%3D4096/https/cdn.discordapp.com/avatars/902284084741546014/9104d61c1b0933f0adc6a6a5485ec48d.png"
            )
            await ctx.send(embed=embed)

    @team.command(name="rename", with_app_command=True)
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def rename(self, ctx, name: str = None, new: str = None):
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
        elif not bool(name):
            embed = discord.Embed(
                title="Usage Example",
                color=discord.Color.gold(),
                description="**Example:** `/team rename {team name} {new name}`",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        elif name not in query["team"]:
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="You do not have a team with that name. Make sure to type the exact team name as it's case sensitive",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        elif not bool(new):
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="The new name you entered is invalid",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        elif new in query["team"]:
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="The new name you entered is already in use",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            for x in query["team"]:
                if x == name:
                    self.playerdb.update_one(
                        {"uid": user}, {"$rename": {f"team.{name}": f"team.{new}"}}
                    )
                else:
                    self.playerdb.update_one(
                        {"uid": user}, {"$rename": {f"team.{x}": f"team.t"}}
                    )
                    self.playerdb.update_one(
                        {"uid": user}, {"$rename": {"team.t": f"team.{x}"}}
                    )

            await ctx.send(
                f"Team {name} has been successfully renamed to **Team {new}**"
            )

    @team.command(name="add", with_app_command=True)
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def add(self, ctx, id: int = 0, name: str = None, pos: int = 0):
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
        elif not bool(name):
            embed = discord.Embed(
                title="Usage Example",
                color=discord.Color.gold(),
                description="**Example:** `/team add {character id} {team name} {position}`",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        elif name not in query["team"]:
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="You do not have a team with that name. Make sure to type the exact team name as it's case sensitive",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        elif id <= 0 or id > len(query["characters"]):
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="The character ID you entered does not exist in your inventory",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        elif pos < 1 or pos > 4:
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="The position you entered was invalid. Team positions go from 1-4",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            character = query["characters"][id - 1]
            if character in query["team"][name]:
                if query["team"][name].index(character) + 1 == pos:
                    embed = discord.Embed(
                        title="⚠️Command Failed⚠️",
                        color=discord.Color.red(),
                        description=f"**{character}** is already on the team",
                    )
                    embed.set_author(
                        name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                    )
                    await ctx.send(embed=embed)
                else:
                    index = query["team"][name].index(character)
                    self.playerdb.update_one(
                        {"uid": user}, {"$set": {f"team.{name}.{index}": "Empty"}}
                    )
                    self.playerdb.update_one(
                        {"uid": user}, {"$set": {f"team.{name}.{pos-1}": character}}
                    )

                    await ctx.send(
                        f"**{character}** successfully added to **Team {name}** in **Position {pos}**"
                    )
            else:
                self.playerdb.update_one(
                    {"uid": user}, {"$set": {f"team.{name}.{pos-1}": character}}
                )
                cquery = self.chardb.find_one({"character": character})
                image = cquery["image"]

                embed = discord.Embed(
                    title="Success",
                    color=discord.Color.gold(),
                    description=f"**{character}** has successfully been added to Team **__{name}__** in Position __{pos}__",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                embed.set_thumbnail(url=image)
                await ctx.send(embed=embed)

    @team.command(name="remove", with_app_command=True)
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def remove(self, ctx, name: str = None, pos: int = 0):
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
        elif not bool(name):
            embed = discord.Embed(
                title="Usage Example",
                color=discord.Color.gold(),
                description="**Example:** `/team remove {team name} {position}`",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        elif name not in query["team"]:
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="You do not have a team with that name. Make sure to type the exact team name as it's case sensitive",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        elif pos < 1 or pos > 4:
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="The position you entered was invalid. Team positions go from 1-4",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            self.playerdb.update_one(
                {"uid": user}, {"$set": {f"team.{name}.{pos-1}": "Empty"}}
            )

            await ctx.send(
                f"Successfully emptied **Position {pos}** in **Team {name}**"
            )


async def setup(bot):
    await bot.add_cog(TeamCog(bot))
