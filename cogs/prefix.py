import discord
from discord.ext import commands
from pymongo import MongoClient


class PrefixCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        self.client = MongoClient("mongodb://localhost:27017")
        self.prefixdb = self.client.paikitty.prefix

    @commands.hybrid_command(name="prefix", with_app_command=True)
    @commands.has_permissions(administrator=True)
    async def prefix(self, ctx, prefix: str = None):
        if not bool(prefix):
            embed = discord.Embed(
                title="Usage Example",
                color=discord.Color.gold(),
                description="**Example:** `/prefix {prefix}`",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            guild = ctx.guild.id
            if prefix == "7":
                self.prefixdb.delete_one({"guild": guild})
            else:
                query = self.prefixdb.find_one({"guild": guild})
                if bool(query):
                    self.prefixdb.update_one(
                        {"guild": guild}, {"$set": {"prefix": prefix}}
                    )
                else:
                    insert_prefix = {"guild": guild, "prefix": prefix}
                    self.prefixdb.insert_one(insert_prefix)

            embed = discord.Embed(
                title=f"Prefix Set To `{prefix}`", color=discord.Color.gold()
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(PrefixCog(bot))
