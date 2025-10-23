import discord
from discord.ext import commands
from pymongo import MongoClient

from easy.artgenerate import Artgenerate
from easy.element import Element
from easy.filter import Filter
from easy.interaction import Dex_Buttons, TwoPage_Buttons, Activate_Button
from easy.misc import Misc
from easy.sort import Sort


class InvCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        self.client = MongoClient("mongodb://localhost:27017")
        self.playerdb = self.client.paikitty.player
        self.chardb = self.client.painfo.characters
        self.characterdb = self.client.paikitty.character
        self.weapondb = self.client.painfo.weapons
        self.artifactdb = self.client.paikitty.artifact
        self.tribedb = self.client.paiglobal.tribe
        self.storagedb = self.client.paikitty.storage
        self.misc = Misc()
        self.element = Element()
        self.mess = Sort()
        self.artgen = Artgenerate()

    @commands.hybrid_command(name="storage", with_add_command=True)
    async def storage(self, ctx, *, filter: str = "None"):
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
            fil_ele, fil_ability, fil_wtype = Filter().cfilter(filter)

            stardust = []
            ids = []
            for x in self.storagedb.find({"uid": user}):
                w = x["character"]
                y = x["id"]
                stardust.append(w)
                ids.append(y)

            composite_stardust = [
                stardust[x : x + 10] for x in range(0, len(stardust), 10)
            ]
            pages = []
            page = 0
            id = 0
            stuff = {}

            for elements in composite_stardust:
                for element in elements:
                    id += 1
                    cquery = self.chardb.find_one({"character": element})
                    ele = cquery["element"]
                    if (
                        cquery["element"] in fil_ele
                        and cquery["ability"] in fil_ability
                    ):
                        if cquery["type"] in fil_wtype:
                            title = f"ID: {id} | {element} {self.element.ele_emo(ele)}"
                            stuff.update({title: f"Global ID: {ids[id-1]}"})

            stuffs = list(stuff.keys())
            composite_embed = [stuffs[x : x + 10] for x in range(0, len(stuffs), 10)]

            for items in composite_embed:
                page += 1
                embed = discord.Embed(
                    title=f"{ctx.author.display_name}'s Storage",
                    colour=discord.Colour.gold(),
                    description="Your Stardusts are shown below:",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                for x in items:
                    embed.add_field(name=x, value=stuff[x], inline=False)
                embed.set_footer(text=f"Page {page} of {len(composite_embed)}")
                embed.set_thumbnail(
                    url="https://cdn.discordapp.com/attachments/925829655125192744/1152772764911030374/image-removebg-preview.png"
                )
                pages.append(embed)

            dex_buttons = Dex_Buttons()
            dex_buttons.data = pages
            dex_buttons.author = ctx.author
            await dex_buttons.send(ctx)

    @commands.hybrid_command(name="activate", with_app_command=True)
    async def activate(self, ctx, stardust: int = 0):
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
        elif not bool(stardust):
            embed = discord.Embed(
                title="Usage Example",
                color=discord.Color.gold(),
                description="**Example:** `/activate {stardust ID}`",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            count = self.storagedb.count_documents({"uid": user})
            if stardust > count:
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="Invalid stardust ID. Check your storage to make sure that the ID you entered exists",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            else:
                full = self.storagedb.find({"uid": user})
                character = full[stardust - 1]["character"]
                query2 = self.characterdb.find_one(
                    {"uid": user, "character": character}
                )
                procede = False

                if not bool(query2):
                    procede = True
                elif query2["cons"] < 6:
                    procede = True
                else:
                    embed = discord.Embed(
                        title="⚠️Command Failed⚠️",
                        color=discord.Color.red(),
                        description=f"{character} is at max constellation",
                    )
                    embed.set_author(
                        name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                    )
                    await ctx.send(embed=embed)

                if procede:
                    cquery = self.chardb.find_one({"character": character})
                    activation = Activate_Button()
                    activation.ctx = ctx
                    activation.character = character
                    activation.id = full[stardust - 1]["_id"]
                    activation.cid = full[stardust - 1]["id"]
                    activation.image = cquery["image"]
                    await activation.send(ctx)

    @commands.hybrid_group(
        name="inventory",
        with_app_command=True,
        aliases=["inv"],
        pass_context=True,
        invoke_without_command=True,
    )
    @commands.cooldown(1, 5, commands.BucketType.user)
    async def inventory(self, ctx, *, filter: str = "None"):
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
            fil_ele, fil_ability, fil_wtype = Filter().cfilter(filter)

            characters = []
            for x in query["characters"]:
                cquery = self.chardb.find_one({"character": x})
                if cquery["element"] in fil_ele and cquery["ability"] in fil_ability:
                    if cquery["type"] in fil_wtype:
                        characters.append(x)

            try:
                composite_characters = [
                    characters[x : x + 10] for x in range(0, len(characters), 10)
                ]
                pages = []
                page = 0
                stuff = {}

                for elements in composite_characters:
                    for element in elements:
                        cquery = self.chardb.find_one({"character": element})
                        id = query["characters"].index(element) + 1
                        query2 = self.characterdb.find_one(
                            {"uid": user, "character": element}
                        )
                        evo = query2["evo"]
                        cons = query2["cons"]
                        level = query2["level"]
                        weapon = query2["weapon"]
                        ele = cquery["element"]
                        cid = query2["id"]

                        title = f"ID: {id} | __{self.misc.promo_rank(evo)}__ {element} {self.element.ele_emo(ele)}"
                        des = f"C{cons} | {weapon} | Level {level} | Global ID: {cid}"

                        stuff.update({title: des})

                stuffs = list(stuff.keys())
                composite_embed = [
                    stuffs[x : x + 10] for x in range(0, len(stuffs), 10)
                ]

                for items in composite_embed:
                    page += 1
                    embed = discord.Embed(
                        title=f"{ctx.author.display_name}'s Inventory",
                        colour=discord.Colour.gold(),
                        description="Your characters are shown below:",
                    )
                    embed.set_author(
                        name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                    )
                    for x in items:
                        embed.add_field(name=x, value=stuff[x], inline=False)
                    embed.set_footer(text=f"Page {page} of {len(composite_embed)}")
                    embed.set_thumbnail(
                        url="https://cdn.discordapp.com/attachments/925829655125192744/1152772764911030374/image-removebg-preview.png"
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
                    description="No characters were found",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)

    @inventory.command(name="sort", with_app_command=True)
    @commands.cooldown(1, 5, commands.BucketType.user)
    async def sort(self, ctx, category: str = None):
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
        elif not bool(category):
            embed = discord.Embed(
                title="Usage Example",
                color=discord.Color.gold(),
                description="**Example:** `/inventory sort {Level/Promotion/Rarity}`",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            group = category.lower()
            characters = query["characters"]
            new = []
            if "level" == group:
                levels = []
                for x in characters:
                    query2 = self.characterdb.find_one({"uid": user, "character": x})
                    level = query2["level"]
                    new.append(x)
                    levels.append(level)
                new = self.mess.sort(levels, new)
                self.playerdb.update_one({"uid": user}, {"$set": {"characters": new}})

                embed = discord.Embed(
                    title="Inventory Sorted",
                    color=discord.Color.gold(),
                    description="Your inventory is now sorted by **Level**",
                )
                embed.set_author(
                    name=ctx.author.display_name,
                    icon_url=ctx.author.display_avatar,
                )
                await ctx.send(embed=embed)

            elif "promotion" == group:
                promos = []
                for x in characters:
                    query2 = self.characterdb.find_one({"uid": user, "character": x})
                    promo = query2["evo"]
                    new.append(x)
                    promos.append(promo)
                new = self.mess.sort(promos, new)
                self.playerdb.update_one({"uid": user}, {"$set": {"characters": new}})

                embed = discord.Embed(
                    title="Inventory Sorted",
                    color=discord.Color.gold(),
                    description="Your inventory is now sorted by **Promotion Rank**",
                )
                embed.set_author(
                    name=ctx.author.display_name,
                    icon_url=ctx.author.display_avatar,
                )
                await ctx.send(embed=embed)

            elif "rarity" == group:
                tiers = []
                for x in characters:
                    cquery = self.chardb.find_one({"character": x})
                    tiers.append(cquery["star"])
                    new.append(x)
                new = self.mess.sort(tiers, new)
                self.playerdb.update_one({"uid": user}, {"$set": {"characters": new}})

                embed = discord.Embed(
                    title="Inventory Sorted",
                    color=discord.Color.gold(),
                    description="Your inventory is now sorted by **Rarity**",
                )
                embed.set_author(
                    name=ctx.author.display_name,
                    icon_url=ctx.author.display_avatar,
                )
                await ctx.send(embed=embed)

            else:
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="We could not sort your inventory by the category you choose. The current categories are sort by are level, promotion, or rarity",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)

    @commands.hybrid_command(name="info", with_app_command=True)
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def info(self, ctx, character: int = 0):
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
            if not bool(character):
                embed = discord.Embed(
                    title="Usage Example",
                    color=discord.Color.gold(),
                    description="**Example:** `/info {character ID}`",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            else:
                if len(query["characters"]) < character or character < 0:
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

                    character_name = query["characters"][character - 1]
                    id = character

                    query2 = self.characterdb.find_one(
                        {"uid": user, "character": character_name}
                    )
                    cquery = self.chardb.find_one({"character": character_name})

                    weapon = query2["weapon"]
                    evo = query2["evo"]
                    c = query2["cons"]
                    exp = query2["exp"]
                    level = query2["level"]
                    global_id = query2["id"]

                    ability = cquery["ability"]
                    ability_des = self.misc.abil_describe(c, ability)
                    ele = cquery["element"]
                    image = cquery["image"]
                    origin = cquery["origin"]

                    if exp == 300000:
                        xp = 5970
                        xp_needed = 5970
                    else:
                        xp = exp - (query2["level"] ** 2 * 30)
                        xp_needed = ((query2["level"] + 1) ** 2 * 30) - (
                            query2["level"] ** 2 * 30
                        )

                    stars = ""
                    for x in range(0, cquery["star"]):
                        stars += "⭐"

                    if weapon == "No Weapon":
                        watk = 0
                    else:
                        wquery = self.weapondb.find_one({"weapon": weapon})
                        watk = (
                            int(wquery["atk"])
                            + (int(wquery["atk"]) * 0.1 * level)
                            + (int(wquery["atk"]) * 0.1 * 150 * (evo - 1))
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
                                    "equip": character_name,
                                }
                            )

                            hp_bonus += query3["hp"]
                            atk_percent += query3["atk"]
                            def_bonus += query3["def"]

                            if query3["element"] == ele:
                                ele_bonus += query3["bonus"]

                    hp = (
                        cquery["hp"]
                        + (cquery["hp"] * 0.1 * level)
                        + (cquery["hp"] * 0.1 * 150 * (evo - 1))
                        + hp_bonus
                    ) * thp
                    atk = (
                        (
                            cquery["atk"]
                            + (cquery["atk"] * 0.1 * level)
                            + watk
                            + (cquery["atk"] * 0.1 * 150 * (evo - 1))
                        )
                        * ele_bonus
                        * atk_percent
                        * tatk
                    )
                    defe = (
                        cquery["def"]
                        + (cquery["def"] * 0.1 * level)
                        + (cquery["def"] * 0.1 * 150 * (evo - 1))
                        + def_bonus
                    ) * tdef
                    spe = (
                        cquery["spe"]
                        + (cquery["spe"] * 0.1 * level)
                        + (cquery["spe"] * 0.1 * 150 * (evo - 1))
                    ) * tspe

                    embed = discord.Embed(
                        title=f"__{self.misc.promo_rank(evo)}__ {character_name} | Level {level}",
                        color=self.element.ele_color(ele),
                    )
                    embed.set_author(
                        name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                    )
                    embed.add_field(
                        name=f"{xp} / {xp_needed} EXP",
                        value=f"**Tier:** {stars}\n**Origin:** {origin}\n**Global ID:** {global_id}\n**Element:** {ele.title()} {self.element.ele_emo(ele)}\n**HP:** {int(hp)}\n**ATK:** {int(atk)}\n**DEF:** {int(defe)}\n**SPEED:** {int(spe)}\n**Constellation:** {c}\n**Weapon:** {weapon}\n\n**__Ability__**\n**{ability}:** {ability_des}",
                    )
                    embed.set_image(url=image)
                    embed.set_footer(text=f"Character ID: {id}")
                    embed.set_thumbnail(
                        url="https://cdn.discordapp.com/attachments/925829655125192744/1152772764911030374/image-removebg-preview.png"
                    )

                    stuff = {}
                    index = -1
                    for x in range(5):
                        index += 1
                        artifact = query2["artifact"][index]
                        if artifact != "Empty":
                            ainfo = self.artgen.lister(artifact, user, character_name)

                            title = f"{artifact} {ainfo[0]}"
                            des = f"**ID:** {ainfo[1]}\n**Crit Rate:** {ainfo[2]}%\n**Crit DMG:** {ainfo[3]}%\n**ATK%:** {ainfo[4]}%\n**DEF:** {ainfo[5]}\n**HP:** {ainfo[6]}\n**Element:** {ainfo[7]}\n**Ele Bonus:** {ainfo[8]}%"

                            stuff.update({title: des})

                    embed2 = discord.Embed(
                        title=f"__{self.misc.promo_rank(evo)}__ {character_name} | Level {level}",
                        color=self.element.ele_color(ele),
                    )
                    embed2.set_author(
                        name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                    )

                    stuffs = list(stuff.keys())
                    for x in range(len(stuffs)):
                        embed2.add_field(
                            name=stuffs[x],
                            value=stuff[stuffs[x]],
                        )
                    embed2.set_footer(text=f"Character ID: {id}")
                    embed2.set_thumbnail(url=image)
                    pages = [embed, embed2]

                    dex_buttons = TwoPage_Buttons()
                    dex_buttons.data = pages
                    dex_buttons.author = ctx.author
                    await dex_buttons.send(ctx)


async def setup(bot):
    await bot.add_cog(InvCog(bot))
