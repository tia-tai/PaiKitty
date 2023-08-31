import os
from typing import Any, Coroutine, List, Optional, Union
import discord
from discord import app_commands
from discord.activity import BaseActivity
from discord.enums import Status
from discord.ext import commands
from discord.ext.commands import errors
from discord.ext.commands.context import Context
from discord.message import Message
from dotenv import load_dotenv
from colorama import Fore
from colorama import init
import time
from easy.comma import Comma
from pymongo import MongoClient

# Automatically reset text color back to normal
init(autoreset=True)

# Load .env file
load_dotenv()

intents = discord.Intents.all()


class PaiKitty(commands.Bot):
    async def get_prefix(self, message: Message):
        try:
            client = MongoClient("mongodb://localhost:27017")
            prefixdb = client.paikitty.prefix
            query = prefixdb.find_one({"guild": message.guild.id})
            if bool(query):
                return query["prefix"]
            return "7"
        except Exception:
            return "7"

    def __init__(self):
        # Setting up prefix
        super().__init__(command_prefix=self.get_prefix, intents=intents)
        self.client = MongoClient("mongodb://localhost:27017")

    async def setup_hook(self):
        # Search cogs folder for .py files
        for filename in os.listdir("./cogs"):
            if filename.endswith(".py"):
                try:
                    await bot.load_extension(f"cogs.{filename[:-3]}")
                    print(f"Loading {filename}:" + Fore.GREEN + " SUCCESS")
                except Exception as e:
                    print(f"Loading {filename}:" + Fore.RED + " FAILURE")
                    print(f"ERROR: {e}")

        # Command Handler
        await self.tree.sync()
        print("Command SYNC Status:" + Fore.BLUE + " COMPLETED")

    async def on_ready(self):
        print(f"{self.user} Status:" + Fore.BLUE + " ONLINE")
        print(f"Guild Count:" + Fore.BLUE + f" {len(self.guilds)} Guilds")

    async def on_command_error(self, ctx: commands.Context, error):
        # Ignore command not found errors and command cool down
        if isinstance(error, commands.CommandNotFound):
            return
        elif isinstance(error, commands.CommandOnCooldown):
            timer = ""
            if time.strftime("%H", time.gmtime(error.retry_after)) != "00":
                timer += time.strftime("%Hh ", time.gmtime(error.retry_after))
            if time.strftime("%M", time.gmtime(error.retry_after)) != "00":
                timer += time.strftime("%Mm ", time.gmtime(error.retry_after))
            if time.strftime("%S", time.gmtime(error.retry_after)) != "00":
                timer += time.strftime("%Ss", time.gmtime(error.retry_after))

            embed = discord.Embed(
                title="⚠️Command Failed⚠️",
                color=discord.Color.red(),
                description=f"This command is on cool down. Try again in **{timer}**",
            )
            embed.set_author(
                name=ctx.author.display_name, icon_url=ctx.author.display_avatar
            )
            await ctx.send(embed=embed)
        else:
            print(error)

    async def on_message(self, message: Message):
        # Checks if the sender is a bot
        if message.author.bot:
            pass
        elif self.user.mentioned_in(message):
            prefixdb = self.client.paikitty.prefix
            prefix = prefixdb.find_one({"guild": message.guild.id})
            if not bool(prefix):
                prefix = "7"
            else:
                prefix = prefix["prefix"]
            embed = discord.Embed(
                title="PaiKitty Supports Slash Commands!",
                color=discord.Color.gold(),
                description=f"Server Prefix: `{prefix}`",
            )
            await message.channel.send(embed=embed)
        else:
            await self.process_commands(message)

    async def on_guild_remove(self, guild):
        prefixdb = self.client.paikitty.prefix
        prefixdb.delete_one({"guild": guild.id})


# BBC for you BBY
bot = PaiKitty()
bot.run(os.getenv("TOKEN"))
