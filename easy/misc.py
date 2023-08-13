class Misc:
    def promo_rank(self, rank: int):
        promotion = {1: "Genesis", 2: "Zenith", 3: "Terminus"}

        return promotion[rank]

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

    def abil_describe(self, c: int, ability: str):
        # Function used to set up the ability description
        abilities = {
            "Asclepius\u2019s Blessing": f"Heals {20+(c*5)}% of your max HP every 2 round",
            "Morax\u2019s Blessing": f"Increase Painoms earned from battle",
            "Fervor": f"Increase ATK by {10+(c*5)}% of your max ATK at the start of the battle, and heal 5% of your max HP every 3 rounds",
            "Analytical Eyes": f"Increase damage on critical hits by {50+(c*8)}%",
            "Weapon Mastery": f"Increase ATK by {100+(c*5)}% of your max ATK every 3 rounds",
            "Arrow Rain": f"Deals elemental damage equal to {200+(c*5)}% of your ATK split into 4 attacks every 6 rounds",
            "Elemental Shield": f"A barrier that can absorb enemy attacks equal to {20+(c*5)}% of your max HP, this barrier is set at the start of the battle and activates every 4 rounds",
            "Ocean\u2019s Pulse": f"Heals your HP equal to {50+(c*5)}% of the damage you did to your enemy",
            "Split Shot": f"Perform 2 consecutive strikes every 3 rounds",
            "Crippling Chill": f"Decrease enemy's ATK by {10+(c*5)}% every 3 rounds",
            "Archon\u2019s Might": f"Deals damage equal to {40+(c*5)}% of your max HP every 3 rounds",
            "Dvalin\u2019s Wings": f"Increase evasion chances by {5+(c*5)}% every 4 rounds",
            "Eternity Seeker": f"Increase ATK by {150+(c*20)}% of your max ATK every 3 rounds for 1 round before restoring to the original ATK",
            "Yaksha\u2019s Madness": f"At the start of the battle increase your ATK by {100+(c*15)}%. Every round your ATK will decrease by 5%.",
            "Adaptive Armor": f"After being attacked, your element will change to be the same as the enemy's.",
            "Elemental Strike": f"Deal {10+(c*5)}% of your original ATK as damage every 3 rounds",
        }

        return abilities[ability]
