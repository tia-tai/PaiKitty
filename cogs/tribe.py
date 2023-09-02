import discord
from discord.ext import commands
from pymongo import MongoClient
from easy.interaction import Delete_Buttons
from easy.comma import Comma
from easy.interaction import Create_Button
from easy.interaction import Join_Button
from easy.interaction import Leave_Button
from easy.interaction import Kick_Button
from easy.interaction import Delete_Buttons
from easy.interaction import Tribeup_Button
from easy.interaction import Transfer_Button
from easy.autofill import AutoFill
from easy.interaction import TwoPage_Buttons


class TribeCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        self.client = MongoClient("mongodb://localhost:27017")
        self.playerdb = self.client.paikitty.player
        self.tribedb = self.client.paiglobal.tribe
        self.coma = Comma()
        self.upgrades = ["tribe", "painom", "crystal", "atk", "hp", "def", "speed"]

    @commands.hybrid_group(name="tribe", with_app_command=True)
    async def tribe(self, ctx):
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
        elif not bool(query["tribe"]):
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="You are not currently with a tribe",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            tribe_name = query["tribe"]
            query2 = self.tribedb.find_one({"tribe": tribe_name})
            image = query2["image"]
            description = query2["description"]
            chief = await self.bot.fetch_user(query2["chief"])
            bal = query2["bal"]
            members = len(query2["members"])
            level = query2["level"]
            max_mem = 10 + (level * 2)
            painom = query2["painom"]
            crystal = query2["crystal"]
            hp = query2["hp"]
            atk = query2["atk"]
            defi = query2["def"]
            spe = query2["spe"]
            mana = query2["mana"]
            max_mana = query2["max mana"]

            embed = discord.Embed(
                title=tribe_name, color=discord.Color.gold(), description=description
            )
            embed.add_field(
                name="__Tribe Info__",
                value=f"**:crown: Chief:** {chief.display_name} ({chief.id})\n**:busts_in_silhouette: Members:** {members} / {max_mem}\n**:bucket: Mana:** {self.coma.comma(mana)} / {self.coma.comma(max_mana)}\n**🪙 Treasury:** {self.coma.comma(bal)}",
                inline=False,
            )
            embed.add_field(
                name="__Tribe Levels__",
                value=f"**Tribe:** Level {level}\n**Painom Bonus:** Level {painom} (+{5*painom}%)\n**Crystal Bonus:** Level {crystal} (+{5*crystal}%)\n\n**:drop_of_blood: HP Bonus:** Level {hp} (+{2*hp}%)\n**:crossed_swords: ATK Bonus:** Level {atk} (+{2*atk}%)\n**:shield: DEF Bonus:** Level {defi} (+{2*defi}%)\n**:dash: SPEED Bonus:** Level {spe} (+{2*spe}%)",
                inline=False,
            )
            embed.set_image(url=image)
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)

    @tribe.command(name="create", with_app_command=True)
    async def create(self, ctx, *, name: str = None):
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
                description="**Example:** `/tribe create {tribe name}`",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            query2 = self.tribedb.find_one({"tribe": name})
            if bool(query["tribe"]):
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="You are already in a tribe. You must leave before you can create a new tribe",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            elif bool(query2):
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="The tribe name you choose is already in use",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            elif query["painom"] < 100000:
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="Creating a tribe costs 100,000 Painoms. You don't have enough Painoms",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            else:
                creation = Create_Button()
                creation.ctx = ctx
                creation.bal = query["painom"]
                creation.name = name
                await creation.send(ctx)

    @tribe.command(name="view", with_app_command=True)
    async def view(self, ctx, member: discord.Member = None):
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
            if not bool(member):
                member = ctx.author
            query2 = self.playerdb.find_one({"uid": member.id})
            if not bool(query2):
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description=f"**{member.display_name}** doesn't appear to have started their adventure yet in the PaiVerse.",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            elif not bool(query2["tribe"]):
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="The player you are viewing isn't in a tribe",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            else:
                tribe_name = query2["tribe"]
                query3 = self.tribedb.find_one({"tribe": tribe_name})
                image = query3["image"]
                description = query3["description"]
                chief = await self.bot.fetch_user(query3["chief"])
                bal = query3["bal"]
                members = len(query3["members"])
                level = query3["level"]
                max_mem = 10 + (level * 2)
                painom = query3["painom"]
                crystal = query3["crystal"]
                hp = query3["hp"]
                atk = query3["atk"]
                defi = query3["def"]
                spe = query3["spe"]
                mana = query3["mana"]
                max_mana = query3["max mana"]

                embed = discord.Embed(
                    title=tribe_name,
                    color=discord.Color.gold(),
                    description=description,
                )
                embed.add_field(
                    name="__Tribe Info__",
                    value=f"**:crown: Chief:** {chief.display_name} ({chief.id})\n**:busts_in_silhouette: Members:** {members} / {max_mem}\n**:bucket: Mana:** {self.coma.comma(mana)} / {self.coma.comma(max_mana)}\n**🪙 Treasury:** {self.coma.comma(bal)}",
                    inline=False,
                )
                embed.add_field(
                    name="__Tribe Levels__",
                    value=f"**Tribe:** Level {level}\n**Painom Bonus:** Level {painom} (+{5*painom}%)\n**Crystal Bonus:** Level {crystal} (+{5*crystal}%)\n\n**:drop_of_blood: HP Bonus:** Level {hp} (+{2*hp}%)\n**:crossed_swords: ATK Bonus:** Level {atk} (+{2*atk}%)\n**:shield: DEF Bonus:** Level {defi} (+{2*defi}%)\n**:dash: SPEED Bonus:** Level {spe} (+{2*spe}%)",
                    inline=False,
                )
                embed.set_image(url=image)
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)

    @tribe.command(name="request", with_app_command=True)
    async def request(self, ctx, *, name: str = None):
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
                description="**Example:** `/tribe request {tribe name}`",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        elif bool(query["tribe"]):
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="You are already in a tribe",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            query2 = self.tribedb.find_one({"tribe": name})
            if not bool(query2):
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="The tribe name you entered does no exist. Remember tribe names are case sensitive",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            elif len(query2["members"]) == 10 + (query2["level"] * 2):
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="The tribe you are requesting for is at max members",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            else:
                owner = await self.bot.fetch_user(query2["chief"])
                server_name = ctx.guild.name
                await owner.send(
                    f"**{ctx.author.display_name} ({user})** is requesting to join you tribe from **{server_name}** Server"
                )
                await ctx.send(f"Request sent to **{owner.display_name}**")

    @tribe.command(name="invite", with_app_command=True)
    async def invite(self, ctx, member: discord.Member = None):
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
        elif not bool(member):
            embed = discord.Embed(
                title="Usage Example",
                color=discord.Color.gold(),
                description="**Example:** `/tribe invite {user}`",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        elif not bool(query["tribe"]):
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="You are not in a tribe",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            query2 = self.tribedb.find_one({"tribe": query["tribe"]})
            if user != query2["chief"]:
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="Only the tribe chief can invite new members",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            elif len(query2["members"]) == 10 + (query2["level"] * 2):
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="Your tribe is full, you can not invite anymore members",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            else:
                join_button = Join_Button()
                join_button.name = query["tribe"]
                join_button.member = member
                join_button.ctx = ctx
                await join_button.send(ctx)

    @tribe.command(name="donate", with_app_command=True)
    async def donate(self, ctx, amount: int = 0):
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
        elif not bool(amount):
            embed = discord.Embed(
                title="Usage Example",
                color=discord.Color.gold(),
                description="**Example:** `/tribe donate {amount}`",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        elif not bool(query["tribe"]):
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="You are not in a tribe",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        elif amount < 0:
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="The donation amount must be greater than 0",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        elif amount > query["painom"]:
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="The donation amount is greater than the painom in your balance",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            self.playerdb.update_one(
                {"uid": user}, {"$set": {"painom": query["painom"] - amount}}
            )
            query2 = self.tribedb.find_one({"tribe": query["tribe"]})
            self.tribedb.update_one(
                {"tribe": query["tribe"]}, {"$set": {"bal": query2["bal"] + amount}}
            )

            embed = discord.Embed(
                title="Success!",
                color=discord.Color.gold(),
                description=f"You have successfully donated **__{self.coma.comma(amount)}__** Painom to your clan",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)

    @tribe.command(name="leave", with_app_command=True)
    async def leave(self, ctx):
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
        elif not bool(query["tribe"]):
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="You are not in a tribe",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            leaf = Leave_Button()
            leaf.ctx = ctx
            leaf.name = query["tribe"]
            await leaf.send(ctx)

    @tribe.command(name="kick", with_app_command=True)
    async def kick(self, ctx, member: discord.Member):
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
        elif not bool(member):
            embed = discord.Embed(
                title="Usage Example",
                color=discord.Color.gold(),
                description="**Example:** `/tribe kick {user}`",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        elif not bool(query["tribe"]):
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="You are not in a tribe",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            query2 = self.tribedb.find_one({"tribe": query["tribe"]})
            if query2["chief"] != user:
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="Only the tribe chief can kick members",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            elif member.id == ctx.author.id:
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="You can't kick yourself from the tribe",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            elif member.id not in query2["members"]:
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="The user you entered is not a member of your tribe",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            else:
                kic = Kick_Button()
                kic.ctx = ctx
                kic.member = member
                kic.name = query["tribe"]
                await kic.send(ctx)

    @tribe.command(name="upgrade", with_app_command=True, aliases=["up"])
    async def upgrade(self, ctx, stat: str = None):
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
        elif not bool(query["tribe"]):
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="You are not in a tribe",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        elif not bool(stat):
            tribe_name = query["tribe"]
            query2 = self.tribedb.find_one({"tribe": tribe_name})
            chief = query2["chief"]
            level = query2["level"]
            painom = query2["painom"]
            crystal = query2["crystal"]
            hp = query2["hp"]
            atk = query2["atk"]
            defi = query2["def"]
            spe = query2["spe"]
            image = query2["image"]

            if chief != user:
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="Only the tribe chief can upgrade the tribe",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            else:
                embed = discord.Embed(
                    title="Tribe Upgrades",
                    color=discord.Color.gold(),
                    description="Below are the clan upgrade options:",
                )
                embed.add_field(
                    name=f"Tribe Level __{level}__",
                    value=f"Upgrade Cost: __{self.coma.comma(500000*(2**level))}__",
                    inline=False,
                )
                embed.add_field(
                    name=f"Painom Bonus Level __{painom}__",
                    value=f"Upgrade Cost: __{self.coma.comma(500000*(2**painom))}__",
                    inline=False,
                )
                embed.add_field(
                    name=f"Crystal Bonus Level __{crystal}__",
                    value=f"Upgrade Cost: __{self.coma.comma(500000*(2**crystal))}__",
                    inline=False,
                )
                embed.add_field(
                    name=f":drop_of_blood: HP Bonus Level __{hp}__",
                    value=f"Upgrade Cost: __{self.coma.comma(500000*(2**hp))}__",
                    inline=False,
                )
                embed.add_field(
                    name=f":crossed_swords: ATK Bonus Level __{atk}__",
                    value=f"Upgrade Cost: __{self.coma.comma(500000*(2**atk))}__",
                    inline=False,
                )
                embed.add_field(
                    name=f":shield: DEF Bonus Level __{defi}__",
                    value=f"Upgrade Cost: __{self.coma.comma(500000*(2**defi))}__",
                    inline=False,
                )
                embed.add_field(
                    name=f":dash: SPEED Bonus Level __{spe}__",
                    value=f"Upgrade Cost: __{self.coma.comma(500000*(2**spe))}__",
                    inline=False,
                )

                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                embed.set_thumbnail(url=image)
                embed.set_footer(
                    text="Use command /tribe upgrade {option} to upgrade the tribe's levels"
                )

                delete = Delete_Buttons()
                delete.data = embed
                delete.author = ctx.author
                await delete.send(ctx)
        elif stat not in self.upgrades:
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="The upgrade options are tribe, painom, crystal, hp, atk, def, or speed",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            tribe_name = query["tribe"]
            query2 = self.tribedb.find_one({"tribe": tribe_name})
            chief = query2["chief"]
            bal = query2["bal"]

            stat = stat.lower()
            if stat == "speed":
                stat = "spe"
            if stat == "tribe":
                stat = "level"
            level = query2[stat] + 1

            if chief != user:
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="Only the tribe chief can upgrade the tribe",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            elif bal < 500000 * (2 ** (level - 1)):
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="You don't have enough painom in your tribe balance to afford this upgrade",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            else:
                up = Tribeup_Button()
                up.stat = stat
                up.level = level
                up.ctx = ctx
                up.cost = 500000 * (2 ** (level - 1))
                up.name = tribe_name
                up.bal = bal
                await up.send(ctx)

    @tribe.command(name="transfer", with_app_command=True)
    async def transfer(self, ctx, member: discord.Member):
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
        elif not bool(member):
            embed = discord.Embed(
                title="Usage Example",
                color=discord.Color.gold(),
                description="**Example:** `/tribe transfer {user}`",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        elif not bool(query["tribe"]):
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="You are not in a tribe",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            query2 = self.tribedb.find_one({"tribe": query["tribe"]})
            if query2["chief"] != user:
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="Only the tribe chief can transfer their chief title to another member",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            elif member.id == ctx.author.id:
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="You are already the tribe chief",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            elif member.id not in query2["members"]:
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="The user you entered is not a member of your tribe",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            else:
                kic = Transfer_Button()
                kic.ctx = ctx
                kic.member = member
                kic.name = query["tribe"]
                await kic.send(ctx)

    @tribe.command(name="edit", with_app_command=True)
    async def edit(self, ctx, *, new: str = None):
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
        elif not bool(new):
            embed = discord.Embed(
                title="Usage Example",
                color=discord.Color.gold(),
                description="**Example:** `/tribe edit {new description}`",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        elif not bool(query["tribe"]):
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="You are not in a tribe",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            name = query["tribe"]
            query2 = self.tribedb.find_one({"tribe": name})

            if query2["chief"] != ctx.author.id:
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="Only the tribe chief can edit the tribe's description",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            else:
                self.tribedb.update_one({"tribe": name}, {"$set": {"description": new}})

                embed = discord.Embed(
                    title="Success!",
                    color=discord.Color.gold(),
                    description="Your tribe's description was successfully changed",
                )
                embed.set_thumbnail(url=query2["image"])
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)

    @tribe.command(name="image", with_app_command=True)
    async def image(self, ctx, url: str = None):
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
        elif not bool(url):
            embed = discord.Embed(
                title="Usage Example",
                color=discord.Color.gold(),
                description="**Example:** `/tribe image {url}`",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        elif not bool(query["tribe"]):
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="You are not in a tribe",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            name = query["tribe"]
            query2 = self.tribedb.find_one({"tribe": name})

            if query2["chief"] != ctx.author.id:
                embed = discord.Embed(
                    title="⚠️Command Failed⚠️",
                    color=discord.Color.red(),
                    description="Only the tribe chief can set the tribe's image",
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                await ctx.send(embed=embed)
            else:
                status = AutoFill().check_image(url)
                if not bool(status):
                    embed = discord.Embed(
                        title="⚠️Command Failed⚠️",
                        color=discord.Color.red(),
                        description="The url you entered was not an image",
                    )
                    embed.set_author(
                        name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                    )
                    await ctx.send(embed=embed)
                else:
                    self.tribedb.update_one({"tribe": name}, {"$set": {"image": url}})
                    query2 = self.tribedb.find_one({"tribe": name})

                    embed = discord.Embed(
                        title="Success!",
                        color=discord.Color.gold(),
                        description="Your tribe's image was successfully changed",
                    )
                    embed.set_thumbnail(url=query2["image"])
                    embed.set_author(
                        name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                    )
                    await ctx.send(embed=embed)

    @tribe.command(name="members", with_app_command=True)
    async def members(self, ctx):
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
        elif not bool(query["tribe"]):
            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description="You are not in a tribe",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            name = query["tribe"]
            query2 = self.tribedb.find_one({"tribe": name})

            members = query2["members"]
            image = query2["image"]

            composite_members = [
                members[x : x + 20] for x in range(0, len(members), 20)
            ]
            pages = []
            page = 0
            description = "The members of the tribe are listed below:\n"

            for elements in composite_members:
                page += 1
                for element in elements:
                    member = await self.bot.fetch_user(element)
                    description += f"\n**{member.display_name}** ({element})"

                embed = discord.Embed(
                    title=name, color=discord.Color.gold(), description=description
                )
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                embed.set_footer(text=f"Page {page} of {len(composite_members)}")
                embed.set_thumbnail(url=image)
                pages.append(embed)

            listing = TwoPage_Buttons()
            listing.data = pages
            listing.author = ctx.author
            await listing.send(ctx)


async def setup(bot):
    await bot.add_cog(TribeCog(bot))
