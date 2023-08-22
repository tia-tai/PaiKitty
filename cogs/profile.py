import discord
from discord.ext import commands
from easy.comma import Comma
from pymongo import MongoClient


class ProfileCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        self.client = MongoClient("mongodb://localhost:27017")
        self.playerdb = self.client.paikitty.player
        self.chardb = self.client.paikitty.characters
        self.regdb = self.client.paikitty.region

    @commands.hybrid_command(name="profile", with_app_command=True, aliases=["p"])
    @commands.cooldown(1, 2, commands.BucketType.user)
    async def profile(self, ctx, member: discord.Member = None):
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
            # Checks if the user included a Member in their command
            if bool(member):
                user = member.id
            query2 = self.playerdb.find_one({"uid": user})
            member = await self.bot.fetch_user(user)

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
            else:
                coma = Comma()

                painom = query2["painom"]
                paigem = query2["paigem"]
                wish = query2["wish"]
                lucky = query2["lucky"]
                exp = query2["exp"]
                level = query2["level"]
                max = query2["max_location"]

                # Get the actual name of the region
                if max == 1.1300000000000001:
                    max = 1.13
                loc = ""
                query3 = self.regdb.find_one({"region": int(max)})
                location = query3["name"].split()
                for x in location:
                    loca = list(x)
                    if "(" not in loca:
                        if ")" not in loca:
                            loc += f"{x} "
                # This is for max exp
                if exp == 500000:
                    xp = 9950
                    xp_needed = 9950
                else:
                    xp = exp - (level**2 * 50)
                    xp_needed = ((level + 1) ** 2 * 50) - (level**2 * 50)
                selected = query2["selected"]
                cquery = self.chardb.find_one({"character": selected})
                image = cquery["image"]
                completed = query2["completed_raids"]
                tribe = query2["tribe"]

                embed = discord.Embed(
                    title=member.display_name, color=discord.Color.gold()
                )
                embed.add_field(
                    name=f"Level {level}", value=f"{xp} / {xp_needed} EXP", inline=False
                )
                embed.add_field(name="Painom 🪙", value=coma.comma(painom))
                embed.add_field(name="Wish :comet:", value=coma.comma(wish))
                embed.add_field(name="Location", value=loc)
                embed.add_field(name="Paigem :gem:", value=coma.comma(paigem))
                embed.add_field(name="Lucky Wish :dizzy:", value=coma.comma(lucky))
                embed.add_field(name="Selected", value=f"{selected}")
                embed.add_field(
                    name="Raids Defeated :trophy:", value=coma.comma(completed)
                )
                embed.add_field(name="Tribe :moyai:", value=tribe)
                embed.set_author(
                    name=ctx.author.display_name, icon_url=ctx.author.display_avatar
                )
                embed.set_thumbnail(url=member.display_avatar)
                embed.set_footer(text=f"UID: {user}")
                embed.set_image(url=image)
                await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(ProfileCog(bot))
