import os
import discord
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv
from colorama import Fore
from colorama import init

# Automatically reset text color back to normal
init(autoreset=True)

# Load .env file
load_dotenv()

intents = discord.Intents.all()


class PaiKitty(commands.Bot):
    def __init__(self):
        # Setting up prefix
        super().__init__(command_prefix="7", intents=intents)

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
        print(f"{self.user} Status:" + Fore.BLUE + " ONLINE")


# BBC for you BBY
bot = PaiKitty()
bot.run(os.getenv("TOKEN"))
