import discord
from pymongo import MongoClient
import random
from bson import Timestamp
import datetime
import pytz


class Dex_Buttons(discord.ui.View):
    # Buttons for navigating through dex
    page: int = 0

    async def send(self, ctx):
        # First message, the page is 0, so start and previous buttons are disabled
        self.start_button.disabled = True
        self.prev_button.disabled = True
        if len(self.data) == 1:
            self.next_button.disabled = True
            self.end_button.disabled = True
        self.message = await ctx.send(embed=self.data[0], view=self)

    async def edit_msg(self, data):
        await self.message.edit(embed=data, view=self)

    # This function makes sure that only the author can use the button
    async def interaction_check(self, interaction: discord.Interaction):
        return interaction.user.id == self.author.id

    @discord.ui.button(style=discord.ButtonStyle.secondary, emoji="⏪")
    async def start_button(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ):
        await interaction.response.defer()
        self.page = 0
        button.disabled = True
        self.prev_button.disabled = True
        if self.page < len(self.data) - 1:
            self.next_button.disabled = False
            self.end_button.disabled = False
        await self.edit_msg(self.data[self.page])

    @discord.ui.button(style=discord.ButtonStyle.secondary, emoji="◀️")
    async def prev_button(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ):
        await interaction.response.defer()
        self.page -= 1
        if self.page == 0:
            button.disabled = True
            self.start_button.disabled = True

        if self.page < len(self.data) - 1:
            self.next_button.disabled = False
            self.end_button.disabled = False
        await self.edit_msg(self.data[self.page])

    @discord.ui.button(style=discord.ButtonStyle.secondary, emoji="▶️")
    async def next_button(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ):
        await interaction.response.defer()
        self.page += 1
        if self.page > 0:
            self.prev_button.disabled = False
            self.start_button.disabled = False

        if self.page == len(self.data) - 1:
            button.disabled = True
            self.end_button.disabled = True
        await self.edit_msg(self.data[self.page])

    @discord.ui.button(style=discord.ButtonStyle.secondary, emoji="⏩")
    async def end_button(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ):
        await interaction.response.defer()
        self.page = len(self.data) - 1
        button.disabled = True
        self.next_button.disabled = True
        if self.page > 0:
            self.prev_button.disabled = False
            self.start_button.disabled = False
        await self.edit_msg(self.data[self.page])

    @discord.ui.button(style=discord.ButtonStyle.danger, emoji="🗑️")
    async def trash_button(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ):
        await self.message.delete()


class TwoPage_Buttons(discord.ui.View):
    # Used to navigate smaller paginations and wishes
    page: int = 0

    async def send(self, ctx):
        self.prev_button.disabled = True
        self.message = await ctx.send(embed=self.data[0], view=self)

    async def edit_msg(self, data):
        await self.message.edit(embed=data, view=self)

    async def interaction_check(self, interaction: discord.Interaction):
        return interaction.user.id == self.author.id

    @discord.ui.button(style=discord.ButtonStyle.secondary, emoji="◀️")
    async def prev_button(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ):
        await interaction.response.defer()
        self.page -= 1
        if self.page == 0:
            button.disabled = True

        if self.page < len(self.data) - 1:
            self.next_button.disabled = False
        await self.edit_msg(self.data[self.page])

    @discord.ui.button(style=discord.ButtonStyle.secondary, emoji="▶️")
    async def next_button(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ):
        await interaction.response.defer()
        self.page += 1
        if self.page > 0:
            self.prev_button.disabled = False

        if self.page == len(self.data) - 1:
            button.disabled = True
        await self.edit_msg(self.data[self.page])

    @discord.ui.button(style=discord.ButtonStyle.danger, emoji="🗑️")
    async def trash_button(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ):
        await self.message.delete()


class Promote_Button(discord.ui.View):
    # Used this to confirm promotions

    def shark(self, *, shard: str):
        # Function used to convert string of shard to an image
        shards = {
            "Pyro Spirit Crystal": {
                "image": "https://cdn.discordapp.com/attachments/925823271113474159/1130300872954486835/D7MpY4TqzovKAAAAAElFTkSuQmCC.png"
            },
            "Dendro Spirit Crystal": {
                "image": "https://cdn.discordapp.com/attachments/925823271113474159/1130300731883257956/c1qgKUhFat9fIwxxhhjjAUFEXHYZewmcEkDY4wxtoa5XC5lZGRETU5O1hGRxwczxhhjjDHGGGOMMcYYY4wxxhhjjDHGGGOMMcYYY4wxxhhjjDHGGGOMMcYYY4wxxhhjjDHGGGOMMcYYY4wxxhhjjDHGGGOMMcYYY4wxxhhjjDHGGGOMMcYYY4wxxhhjjDHGGGOMMcYYY4wxxhhjjDHGGGOMMcYYY4wxxhhjjDHGGGOMMcYYY4wxxhhjjDHGGGOMMcYYY4wxxhhjjDHGGGOMMcYYY4wxxhhjjDHGGGOMMcYYY4wxxhhjjDHGGGOMMcYYY4wxxhj7tf8fSvwZ9s03yRIAAAAASUVORK5CYII.png"
            },
            "Hydro Spirit Crystal": {
                "image": "https://cdn.discordapp.com/attachments/925823271113474159/1130300797444436019/wGfLF9xBYs9DAAAAABJRU5ErkJggg.png"
            },
            "Electro Spirit Crystal": {
                "image": "https://cdn.discordapp.com/attachments/925823271113474159/1130300553105260654/ziEukyfoI0QAAAAABJRU5ErkJggg.png"
            },
            "Anemo Spirit Crystal": {
                "image": "https://cdn.discordapp.com/attachments/925823271113474159/1130300496792518756/VqjaG19hwDgAAgLmJsAt8PzS8AwAwg4XtC46IeMYYjg8GAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHzhfwVhz47d88CAAAAAElFTkSuQmCC.png"
            },
            "Geo Spirit Crystal": {
                "image": "https://cdn.discordapp.com/attachments/925823271113474159/1130300609652858880/w8HFR6fD6EQAAAABJRU5ErkJggg.png"
            },
            "Cryo Spirit Crystal": {
                "image": "https://cdn.discordapp.com/attachments/925823271113474159/1130300672085069955/WjhaAAAAAASUVORK5CYII.png"
            },
            "Shado Spirit Crystal": {
                "image": "https://cdn.discordapp.com/attachments/925823271113474159/1130300312192819320/cNfNHgKRY8AAAAASUVORK5CYII.png"
            },
            "Photo Spirit Crystal": {
                "image": "https://cdn.discordapp.com/attachments/925823271113474159/1130300397282660502/x9LCuCseLmyNQAAAABJRU5ErkJggg.png"
            },
        }

        image = shards[shard.title()]["image"]

        return image

    def ele_crystal(self, ele):
        # Converts element to an emoji of the crystal
        crystal = {
            "pyro": "<:pyrorel:1130646389290963044>",
            "cryo": "<:cryorel:1130646275122024518>",
            "hydro": "<:hydrorel:1130646352620175400>",
            "geo": "<:georel:1130646198668247130>",
            "electro": "<:electrorel:1130646174135758888>",
            "dendro": "<:dendrorel:1130646321850761296>",
            "shado": "<:shadowrel:1130646107244998676>",
            "photo": "<:photorel:1130646132301758484>",
            "anemo": "<:anemorel:1130646153025814548>",
        }

        return crystal[ele.lower()]

    # Promo_rank function used to convert the number to the name of the promotion rank
    def promo_rank(self, rank: int):
        promotion = {1: "Genesis", 2: "Zenith", 3: "Terminus"}

        return promotion[rank]

    async def send(self, ctx):
        self.client = MongoClient("mongodb://localhost:27017")

        self.playerdb = self.client.paikitty.player
        self.chardb = self.client.painfo.characters
        self.pouchdb = self.client.paikitty.pouch
        self.characterdb = self.client.paikitty.character

        self.cquery = self.chardb.find_one({"character": self.card})
        self.element = self.cquery["element"]
        self.img = self.cquery["image"]

        embed = discord.Embed(
            title="Promotion",
            color=discord.Color.gold(),
            description=f"Are you sure you want to promote **__{self.promo_rank(self.evo)}__ {self.card}**?",
        )
        embed.add_field(
            name="Requirement",
            value=f"**__{self.cost}__ Painoms**\n**__{self.material}__ {self.level} {self.crystal.title()} {self.ele_crystal(self.element)}**",
        )
        embed.set_thumbnail(url=self.img)
        embed.set_author(
            name=ctx.author.display_name, icon_url=ctx.author.display_avatar
        )
        self.message = await ctx.send(embed=embed, view=self)

    async def interaction_check(self, interaction: discord.Interaction):
        return interaction.user.id == self.author.id

    @discord.ui.button(label="Promote", style=discord.ButtonStyle.secondary)
    async def promote_button(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ):
        await interaction.response.defer()
        self.pouchdb.update_one(
            {"uid": self.user},
            {"$set": {f"{self.crystal}.{self.l}": int(self.pouch - self.material)}},
        )
        self.playerdb.update_one(
            {"uid": self.user}, {"$set": {"painom": int(self.painom - self.cost)}}
        )
        self.characterdb.update_one(
            {"uid": self.user, "character": self.card},
            {"$set": {"evo": int(self.evo + 1), "level": 0, "exp": 0}},
        )
        await self.message.edit(
            content=f"**{self.card}** has been promoted to **__{self.promo_rank(self.evo + 1)}__**",
            embed=None,
            view=None,
        )

    @discord.ui.button(label="Cancel", style=discord.ButtonStyle.danger)
    async def cancel_button(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ):
        await interaction.response.defer()
        await self.message.delete()


class Delete_Buttons(discord.ui.View):
    # Used to delete embeds

    async def send(self, ctx):
        self.message = await ctx.send(embed=self.data, view=self)

    async def interaction_check(self, interaction: discord.Interaction):
        return interaction.user.id == self.author.id

    @discord.ui.button(style=discord.ButtonStyle.danger, emoji="🗑️")
    async def trash_button(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ):
        await self.message.delete()


class Create_Button(discord.ui.View):
    # Used this to confirm the creation of a tribe

    async def send(self, ctx):
        self.client = MongoClient("mongodb://localhost:27017")

        self.playerdb = self.client.paikitty.player
        self.tribedb = self.client.paiglobal.tribe

        embed = discord.Embed(
            title="Tribe Creation",
            color=discord.Color.gold(),
            description=f"Are you sure you want to create **{self.name}** Tribe for __100,000__ Painoms?",
        )
        embed.set_author(
            name=ctx.author.display_name, icon_url=ctx.author.display_avatar
        )
        self.message = await ctx.send(embed=embed, view=self)

    async def interaction_check(self, interaction: discord.Interaction):
        return interaction.user.id == self.ctx.author.id

    @discord.ui.button(label="Create", style=discord.ButtonStyle.secondary)
    async def create_button(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ):
        await interaction.response.defer()
        self.playerdb.update_one(
            {"uid": self.ctx.author.id},
            {"$set": {"painom": self.bal - 100000, "tribe": self.name}},
        )
        tribe_insert = {
            "tribe": self.name,
            "image": "https://media.discordapp.net/attachments/1123068558457458781/1143324868071399446/xvdUEKSTaZqlMfhBfgOa--1--whced.png",
            "description": "",
            "chief": self.ctx.author.id,
            "members": [self.ctx.author.id],
            "bal": 0,
            "level": 0,
            "painom": 0,
            "crystal": 0,
            "hp": 0,
            "atk": 0,
            "def": 0,
            "spe": 0,
            "mana": 0,
            "max mana": 10000,
        }
        self.tribedb.insert_one(tribe_insert)
        await self.message.edit(
            content=f"**{self.name}** Tribe has successfully been founded by **{self.ctx.author.display_name}**",
            embed=None,
            view=None,
        )

    @discord.ui.button(label="Cancel", style=discord.ButtonStyle.danger)
    async def cancel_button(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ):
        await interaction.response.defer()
        await self.message.delete()


class Join_Button(discord.ui.View):
    # Used this to confirm the invitation of a tribe

    async def send(self, ctx):
        self.client = MongoClient("mongodb://localhost:27017")

        self.playerdb = self.client.paikitty.player
        self.tribedb = self.client.paiglobal.tribe

        embed = discord.Embed(
            title="Tribe Invitation",
            color=discord.Color.gold(),
            description=f"{self.member.mention}, do you accept the invitation to join **{self.name}** Tribe?",
        )
        embed.set_author(
            name=ctx.author.display_name, icon_url=ctx.author.display_avatar
        )
        self.message = await ctx.send(embed=embed, view=self)

    async def interaction_check(self, interaction: discord.Interaction):
        return interaction.user.id == self.member.id

    @discord.ui.button(label="Accept", style=discord.ButtonStyle.secondary)
    async def accept_button(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ):
        await interaction.response.defer()
        self.playerdb.update_one(
            {"uid": self.member.id},
            {"$set": {"tribe": self.name}},
        )
        self.tribedb.update_one(
            {"tribe": self.name}, {"$push": {"members": self.member.id}}
        )
        await self.message.edit(
            content=f"Congrats! **{self.member.display_name}** is now a member of **{self.name}** Tribe",
            embed=None,
            view=None,
        )

    @discord.ui.button(label="Decline", style=discord.ButtonStyle.danger)
    async def decline_button(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ):
        await interaction.response.defer()
        await self.message.edit(
            content="Invitation was declined",
            embed=None,
            view=None,
        )


class Leave_Button(discord.ui.View):
    # Used this to confirm the leaving a tribe

    async def send(self, ctx):
        self.client = MongoClient("mongodb://localhost:27017")

        self.playerdb = self.client.paikitty.player
        self.tribedb = self.client.paiglobal.tribe

        embed = discord.Embed(
            title="Leaving?",
            color=discord.Color.gold(),
            description=f"**{self.ctx.author.display_name}**, are you sure you want to leave **{self.name}** Tribe?",
        )
        embed.set_author(
            name=ctx.author.display_name, icon_url=ctx.author.display_avatar
        )
        self.message = await ctx.send(embed=embed, view=self)

    async def interaction_check(self, interaction: discord.Interaction):
        return interaction.user.id == self.ctx.author.id

    @discord.ui.button(label="Leave", style=discord.ButtonStyle.danger)
    async def leave_button(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ):
        await interaction.response.defer()
        self.playerdb.update_one(
            {"uid": self.ctx.author.id},
            {"$set": {"tribe": None}},
        )
        query = self.tribedb.find_one({"tribe": self.name})
        if query["chief"] == self.ctx.author.id:
            if len(query["members"]) > 1:
                self.tribedb.update_one(
                    {"tribe": self.name}, {"$set": {"chief": query["members"][1]}}
                )
                self.tribedb.update_one(
                    {"tribe": self.name}, {"$pull": {"members": self.ctx.author.id}}
                )
            else:
                self.tribedb.delete_one({"tribe": self.name})
        else:
            self.tribedb.update_one(
                {"tribe": self.name}, {"$pull": {"members": self.ctx.author.id}}
            )
        await self.message.edit(
            content=f"You have left **{self.name}** Tribe",
            embed=None,
            view=None,
        )

    @discord.ui.button(label="Cancel", style=discord.ButtonStyle.secondary)
    async def decline_button(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ):
        await interaction.response.defer()
        await self.message.delete()


class Kick_Button(discord.ui.View):
    # Used this to confirm the leaving a tribe

    async def send(self, ctx):
        self.client = MongoClient("mongodb://localhost:27017")

        self.playerdb = self.client.paikitty.player
        self.tribedb = self.client.paiglobal.tribe

        embed = discord.Embed(
            title="Kick User?",
            color=discord.Color.gold(),
            description=f"**{self.ctx.author.display_name}**, are you sure you want to kick **{self.member.display_name}**?",
        )
        embed.set_author(
            name=ctx.author.display_name, icon_url=ctx.author.display_avatar
        )
        self.message = await ctx.send(embed=embed, view=self)

    async def interaction_check(self, interaction: discord.Interaction):
        return interaction.user.id == self.ctx.author.id

    @discord.ui.button(label="Kick", style=discord.ButtonStyle.danger)
    async def kick_button(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ):
        await interaction.response.defer()
        self.playerdb.update_one(
            {"uid": self.member.id},
            {"$set": {"tribe": None}},
        )
        self.tribedb.update_one(
            {"tribe": self.name}, {"$pull": {"members": self.member.id}}
        )
        await self.message.edit(
            content=f"You have kicked **{self.member.display_name}** from your tribe",
            embed=None,
            view=None,
        )

    @discord.ui.button(label="Cancel", style=discord.ButtonStyle.secondary)
    async def decline_button(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ):
        await interaction.response.defer()
        await self.message.delete()


class Tribeup_Button(discord.ui.View):
    # Used this to confirm the leaving a tribe

    async def send(self, ctx):
        self.client = MongoClient("mongodb://localhost:27017")

        self.tribedb = self.client.paiglobal.tribe

        self.upgrades = {
            "level": "Tribe",
            "painom": "Painom Bonus",
            "crystal": "Crystal Bonus",
            "hp": "HP Bonus",
            "atk": "ATK Bonus",
            "def": "DEF Bonus",
            "spe": "SPEED Bonus",
        }

        embed = discord.Embed(
            title="Tribe Upgrade",
            color=discord.Color.gold(),
            description=f"Are you sure you want to upgrade **{self.upgrades[self.stat]}** to Level __{self.level}__ for __{self.cost}__ Painoms?",
        )
        embed.set_author(
            name=ctx.author.display_name, icon_url=ctx.author.display_avatar
        )
        self.message = await ctx.send(embed=embed, view=self)

    async def interaction_check(self, interaction: discord.Interaction):
        return interaction.user.id == self.ctx.author.id

    @discord.ui.button(label="Upgrade", style=discord.ButtonStyle.danger)
    async def upgrade_button(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ):
        await interaction.response.defer()

        self.tribedb.update_one(
            {"tribe": self.name},
            {"$set": {self.stat: self.level, "bal": self.bal - self.cost}},
        )
        if self.stat == "level":
            self.tribedb.update_one(
                {"tribe": self.name},
                {"$set": {"max mana": 10000 + (self.level * 2500)}},
            )
        await self.message.edit(
            content=f"You have successfully upgraded **{self.upgrades[self.stat]}** to Level __{self.level}__",
            embed=None,
            view=None,
        )

    @discord.ui.button(label="Cancel", style=discord.ButtonStyle.secondary)
    async def decline_button(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ):
        await interaction.response.defer()
        await self.message.edit(
            content="Upgrade was not completed",
            embed=None,
            view=None,
        )


class Transfer_Button(discord.ui.View):
    # Used this to confirm the leaving a tribe

    async def send(self, ctx):
        self.client = MongoClient("mongodb://localhost:27017")

        self.tribedb = self.client.paiglobal.tribe

        embed = discord.Embed(
            title="Transfer Title?",
            color=discord.Color.gold(),
            description=f"**{self.ctx.author.display_name}**, are you sure you want to transfer your **Chief** title to **{self.member.display_name}**?",
        )
        embed.set_author(
            name=ctx.author.display_name, icon_url=ctx.author.display_avatar
        )
        self.message = await ctx.send(embed=embed, view=self)

    async def interaction_check(self, interaction: discord.Interaction):
        return interaction.user.id == self.ctx.author.id

    @discord.ui.button(label="Transfer", style=discord.ButtonStyle.danger)
    async def transfer_button(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ):
        await interaction.response.defer()
        self.tribedb.update_one(
            {"tribe": self.name}, {"$set": {"chief": self.member.id}}
        )
        await self.message.edit(
            content=f"**{self.member.display_name}** is now the tribe chief",
            embed=None,
            view=None,
        )

    @discord.ui.button(label="Cancel", style=discord.ButtonStyle.secondary)
    async def decline_button(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ):
        await interaction.response.defer()
        await self.message.delete()


class Activate_Button(discord.ui.View):
    # Used this to confirm the activation of a stardust

    async def send(self, ctx):
        self.client = MongoClient("mongodb://localhost:27017")

        self.playerdb = self.client.paikitty.player
        self.storagedb = self.client.paikitty.storage
        self.chardb = self.client.painfo.characters
        self.characterdb = self.client.paikitty.character

        embed = discord.Embed(
            title="Activation",
            color=discord.Color.gold(),
            description=f"Are you sure you want to activate the **{self.character}** Stardust?",
        )
        embed.set_author(
            name=ctx.author.display_name, icon_url=ctx.author.display_avatar
        )
        embed.set_thumbnail(url=self.image)
        self.message = await ctx.send(embed=embed, view=self)

    async def interaction_check(self, interaction: discord.Interaction):
        return interaction.user.id == self.ctx.author.id

    @discord.ui.button(label="Activate", style=discord.ButtonStyle.secondary)
    async def activate_button(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ):
        await interaction.response.defer()
        query = self.playerdb.find_one({"uid": self.ctx.author.id})
        if self.character not in query["characters"]:
            self.playerdb.update_one(
                {"uid": self.ctx.author.id},
                {"$push": {"characters": self.character}},
            )

            character_insert = {
                "uid": self.ctx.author.id,
                "id": self.cid,
                "character": self.character,
                "exp": 0,
                "level": 0,
                "cons": 0,
                "weapon": "No Weapon",
                "evo": 1,
                "artifact": ["Empty", "Empty", "Empty", "Empty", "Empty"],
            }
            self.characterdb.insert_one(character_insert)
        else:
            query2 = self.characterdb.find_one(
                {"uid": self.ctx.author.id, "character": self.character}
            )
            self.characterdb.update_one(
                {"uid": self.ctx.author.id, "character": self.character},
                {"$set": {"cons": query2["cons"] + 1}},
            )

        self.storagedb.delete_one({"_id": self.id})

        await self.message.edit(
            content=f"**{self.character}** Stardust has been successfully activated",
            embed=None,
            view=None,
        )

    @discord.ui.button(label="Cancel", style=discord.ButtonStyle.danger)
    async def cancel_button(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ):
        await interaction.response.defer()
        await self.message.delete()


class Sell_Button(discord.ui.View):
    # Used this to confirm the creation of a tribe

    async def send(self, ctx):
        self.client = MongoClient("mongodb://localhost:27017")

        self.marketdb = self.client.paiglobal.market
        self.storagedb = self.client.paikitty.storage

        embed = discord.Embed(
            title="Market Sell",
            color=discord.Color.gold(),
            description=f"Are you sure you want to sell **{self.name}** Stardust for __{self.price}__ Painoms?",
        )
        embed.set_author(
            name=ctx.author.display_name, icon_url=ctx.author.display_avatar
        )
        embed.set_thumbnail(url=self.image)
        self.message = await ctx.send(embed=embed, view=self)

    async def interaction_check(self, interaction: discord.Interaction):
        return interaction.user.id == self.ctx.author.id

    @discord.ui.button(label="Sell", style=discord.ButtonStyle.secondary)
    async def sell_button(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ):
        await interaction.response.defer()
        self.storagedb.delete_one({"id": self.id})

        market_insert = {
            "uid": self.ctx.author.id,
            "id": self.id,
            "character": self.name,
            "price": self.price,
        }
        self.marketdb.insert_one(market_insert)
        await self.message.edit(
            content=f"**{self.name}** Stardust ({self.id}) has successfully ben posted on the global market for __**{self.price}**__",
            embed=None,
            view=None,
        )

    @discord.ui.button(label="Cancel", style=discord.ButtonStyle.danger)
    async def cancel_button(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ):
        await interaction.response.defer()
        await self.message.delete()


class Buy_Button(discord.ui.View):
    # Used this to confirm the creation of a tribe

    async def send(self, ctx):
        self.client = MongoClient("mongodb://localhost:27017")

        self.marketdb = self.client.paiglobal.market
        self.storagedb = self.client.paikitty.storage
        self.playerdb = self.client.paikitty.player

        embed = discord.Embed(
            title="Market Buy",
            color=discord.Color.gold(),
            description=f"Are you sure you want to buy **{self.name}** Stardust for __{self.price}__ Painoms?",
        )
        embed.set_author(
            name=ctx.author.display_name, icon_url=ctx.author.display_avatar
        )
        embed.set_thumbnail(url=self.image)
        self.message = await ctx.send(embed=embed, view=self)

    async def interaction_check(self, interaction: discord.Interaction):
        return interaction.user.id == self.ctx.author.id

    @discord.ui.button(label="Buy", style=discord.ButtonStyle.secondary)
    async def buy_button(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ):
        await interaction.response.defer()
        query = self.marketdb.find_one({"id": self.id})
        if bool(query):
            character_insert = {
                "uid": self.ctx.author.id,
                "id": self.id,
                "character": self.name,
            }

            self.storagedb.insert_one(character_insert)

            self.marketdb.delete_one({"id": self.id})

            self.playerdb.update_one(
                {"uid": self.ctx.author.id}, {"$set": {"painom": self.bal - self.price}}
            )

            self.playerdb.update_one(
                {"uid": self.seller.id},
                {"$set": {"painom": self.sellerbal + int(self.price * 0.95)}},
            )

            await self.message.edit(
                content=f"You successfully bought **{self.name}** Stardust ({self.id}) for __**{self.price}**__ Painom",
                embed=None,
                view=None,
            )
            await self.seller.send(
                f"Someone bought your **{self.name}** Stardust ({self.id}). You earned __**{int(self.price*0.95)}**__ Painom"
            )
        else:
            await self.message.edit(
                content="It seems this stardust has already been bought by another traveler",
                embed=None,
                view=None,
            )

    @discord.ui.button(label="Cancel", style=discord.ButtonStyle.danger)
    async def cancel_button(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ):
        await interaction.response.defer()
        await self.message.delete()


class Trade_Button(discord.ui.View):
    # Used this to confirm the creation of a tribe

    async def send(self, ctx):
        self.client = MongoClient("mongodb://localhost:27017")

        self.tradedb = self.client.paiglobal.trade

        embed = discord.Embed(
            title="Trade Request",
            color=discord.Color.gold(),
            description=f"{self.member.mention}, do you accept **{self.ctx.author.display_name}'s** trade request?",
        )
        embed.set_author(
            name=ctx.author.display_name, icon_url=ctx.author.display_avatar
        )
        self.message = await ctx.send(embed=embed, view=self)

    async def interaction_check(self, interaction: discord.Interaction):
        return interaction.user.id == self.member.id

    @discord.ui.button(label="Accept", style=discord.ButtonStyle.secondary)
    async def accept_button(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ):
        tquery = self.tradedb.find_one({"p1": self.ctx.author.id})
        tquery2 = self.tradedb.find_one({"p1": self.member.id})
        tquery3 = self.tradedb.find_one({"p2": self.ctx.author.id})
        tquery4 = self.tradedb.find_one({"p2": self.member.id})
        if (
            not bool(tquery)
            or not bool(tquery2)
            or not bool(tquery3)
            or not bool(tquery4)
        ):
            timestamp = Timestamp(
                int(datetime.datetime.now(tz=pytz.timezone("US/Eastern")).timestamp()),
                1,
            )
            trade_insert = {
                "p1": self.ctx.author.id,
                "p2": self.member.id,
                "start": timestamp,
                "p1_offer": {},
                "p2_offer": {},
                "check1": False,
                "check2": False,
                "message": self.message.id,
            }

            self.tradedb.insert_one(trade_insert)

            embed = discord.Embed(title="Trade", color=discord.Color.gold())
            embed.add_field(
                name=f"{self.ctx.author.display_name}'s Offer",
                value="``` \n \n \n \n```",
            )
            embed.add_field(
                name=f"{self.member.display_name}'s Offer", value="``` \n \n \n \n```"
            )
            embed.set_thumbnail(
                url="https://cdn.discordapp.com/attachments/925829655125192744/1152772764911030374/image-removebg-preview.png"
            )
            embed.set_author(
                name=self.ctx.author.display_name,
                icon_url=self.ctx.author.display_avatar,
            )

            await self.message.edit(
                content=None,
                embed=embed,
                view=None,
            )
        else:
            await self.message.edit(
                content=f"**{self.ctx.author.display_name}** is already in a trade",
                embed=None,
                view=None,
            )

    @discord.ui.button(label="Decline", style=discord.ButtonStyle.danger)
    async def cancel_button(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ):
        await interaction.response.defer()
        await self.message.delete()
