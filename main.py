import os
import time
import discord
from discord.ext import commands
from discord.message import Message
from dotenv import load_dotenv
from pymongo import MongoClient
from colorama import Fore, init

init(autoreset=True)
load_dotenv()


class PaiKitty(commands.Bot):
    async def get_prefix(self, message: Message):
        try:
            query = self.prefixdb.find_one({"guild": message.guild.id})
            return query["prefix"]
        except AttributeError:
            return "7"
        except TypeError:
            return "7"

    def __init__(self):
        self.client = MongoClient("mongodb://localhost:27017")
        self.prefixdb = self.client.paikitty.prefix

        super().__init__(command_prefix=self.get_prefix, intents=discord.Intents.all())

    async def setup_hook(self):
        for filename in os.listdir("./cogs"):
            if filename.endswith(".py"):
                try:
                    await bot.load_extension(f"cogs.{filename[:-3]}")
                    print(f"Loading {filename}:" + Fore.GREEN + " SUCCESS")
                except Exception as e:
                    print(f"Loading {filename}:" + Fore.RED + " FAILURE")
                    print(f"ERROR: {e}")

        await self.tree.sync()
        print("Command SYNC Status:" + Fore.BLUE + " COMPLETED")
        print(f"{self.user} Status:" + Fore.BLUE + " ONLINE")

    # async def on_command_error(self, ctx: commands.Context, error):
    #     # Ignore command not found errors and command cool down
    #     if isinstance(error, commands.CommandNotFound):
    #         return
    #     elif isinstance(error, commands.CommandOnCooldown):
    #         timer = ""
    #         if time.strftime("%H", time.gmtime(error.retry_after)) != "00":
    #             timer += time.strftime("%Hh ", time.gmtime(error.retry_after))
    #         if time.strftime("%M", time.gmtime(error.retry_after)) != "00":
    #             timer += time.strftime("%Mm ", time.gmtime(error.retry_after))
    #         if time.strftime("%S", time.gmtime(error.retry_after)) != "00":
    #             timer += time.strftime("%Ss", time.gmtime(error.retry_after))

    #         embed = discord.Embed(
    #             title="⚠️Command Failed⚠️",
    #             color=discord.Color.red(),
    #             description=f"This command is on cool down. Try again in **{timer}**",
    #         )
    #         embed.set_author(
    #             name=ctx.author.display_name, icon_url=ctx.author.display_avatar
    #         )
    #         await ctx.send(embed=embed)
    #     else:
    #         print(error)

    async def on_message(self, message: Message):
        # Checks if the sender is a bot
        if message.author.bot:
            pass
        elif self.user.mentioned_in(message):
            try:
                prefix = self.prefixdb.find_one({"guild": message.guild.id})
                prefix = prefix["prefix"]
            except TypeError:
                prefix = "7"
            except AttributeError:
                prefix = "7"
            embed = discord.Embed(
                title="PaiKitty Supports Slash Commands!",
                color=discord.Color.gold(),
                description=f"Server Prefix: `{prefix}`",
            )
            await message.channel.send(embed=embed)
        else:
            await self.process_commands(message)

    async def on_guild_remove(self, guild):
        self.prefixdb.delete_one({"guild": guild.id})


bot = PaiKitty()
bot.run(os.getenv("TOKEN"))
