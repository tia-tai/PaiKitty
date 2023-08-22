import discord
from discord.ext import commands
from pymongo import MongoClient
from easy.interaction import Delete_Buttons
from easy.comma import Comma
from easy.interaction import Create_Button
from easy.interaction import Join_Button


class TribeCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        self.client = MongoClient("mongodb://localhost:27017")
        self.playerdb = self.client.paikitty.player
        self.tribedb = self.client.paikitty.tribe
        self.coma = Comma()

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
                value=f"**Tribe:** Level {level}\n**Painom Bonus:** Level {painom} (+{3*painom}%)\n**Crystal Bonus:** Level {crystal} (+{3*crystal}%)\n\n**:drop_of_blood: HP Bonus:** Level {hp} (+{2*hp}%)\n**:crossed_swords: ATK Bonus:** Level {atk} (+{2*atk}%)\n**:shield: DEF Bonus:** Level {defi} (+{2*defi}%)\n**:dash: SPEED Bonus:** Level {spe} (+{2*spe}%)",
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
                    value=f"**Tribe:** Level {level}\n**Painom Bonus:** Level {painom} (+{3*painom}%)\n**Crystal Bonus:** Level {crystal} (+{3*crystal}%)\n\n**:drop_of_blood: HP Bonus:** Level {hp} (+{2*hp}%)\n**:crossed_swords: ATK Bonus:** Level {atk} (+{2*atk}%)\n**:shield: DEF Bonus:** Level {defi} (+{2*defi}%)\n**:dash: SPEED Bonus:** Level {spe} (+{2*spe}%)",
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


async def setup(bot):
    await bot.add_cog(TribeCog(bot))
