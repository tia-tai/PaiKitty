class Misc:
    def promo_rank(self, rank: int):
        promotion = {1: "Genesis", 2: "Zenith", 3: "Terminus"}

        return promotion[rank]

    def shark(self, shard: str):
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

    def abil_describe(self, c: int, ability: str):
        # Function used to set up the ability description
        abilities = {
            "Afterburner": f"At the start of the battle, increase your ATK by __{75+(c*16)}%__. Every round, your ATK will decrease by __{5-(c*0.65)}%__.",
            "Rejuvenation": f"Every 3 rounds, you will recover __{14+(c*7)}%__ of your MAX HP.",
            "Svalinn": f"At the start of the battle, you will generate a shield with durability equal to __{14+(c*6)}%__ of your MAX HP. Every 4 rounds, your shield regenerates durability equal to __{14+(c*6)}%__ of your MAX HP.",
            "Purification": f"Every 6 rounds, remove all status effects affecting you.",
            "Ignition": f"Every 3 rounds, you have a __{18+(c*9)}%__ chance to **Burn** your enemy for 2 rounds. Burn will deal 6% of your enemy's MAX HP every round and halves their ATK.",
            "Frostbite": f"Every 3 rounds, you have a __{18+(c*9)}%__ chance to **Freeze** your enemy for 2 rounds. Freeze halves the speed and defense of your enemy.",
            "Supercharge": f"Every 5 rounds, increase your ATK by __{100+(c*25)}%__. When the round ends, your attack returns to normal.",
            "Endeavor": f"Every 4 rounds, increase your ATK by __{20+(c*10)}%__, but decrease your HP by __{20-(c*2)}%__.",
            "Nuke": f"Every 5 rounds, you deal __{40+(c*10)}%__ of your MAX HP as damage.",
            "Firework": f"Every 6 rounds, you set up projectiles, dealing __{14+(c*6)}%__ of your ATK as damage for the next 4 rounds.",
            "Eclipse": f"Every 5 rounds, you get to inflict **Blindness** onto your enemy for 2 rounds. Blindness decreases the enemy's accuracy by __{28+(c*4)}%__.",
        }

        return abilities[ability]
