import discord


class Element:
    def ele_emo(self, ele):
        # Converts element to an emoji of the element
        emoji = {
            "pyro": "🔥",
            "cryo": "🧊",
            "hydro": "💦",
            "geo": "⛰️",
            "electro": "⚡",
            "dendro": "🍂",
            "shado": "👻",
            "photo": "☀️",
            "anemo": "🌪️",
        }

        return emoji[ele.lower()]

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

    def ele_background(self, ele):
        # Converts element to a raid/domain battle background
        background = {
            "pyro": "https://cdn.discordapp.com/attachments/1123068558457458781/1130145043827671230/nLDQRyP8XHWpp53lvfOQAAAAASUVORK5CYII.png",
            "cryo": "https://cdn.discordapp.com/attachments/1123068558457458781/1130147311297769582/OH8qnVuHaUl5QacsfZrzkZ5DQNmOUgL0WkbLL9W35zuN6GtHROjaJY08NXKsJrWBX5GeWVrnpv0bZez66qiEnvMAAAAASUVORK5CYII.png",
            "hydro": "https://cdn.discordapp.com/attachments/1123068558457458781/1130145624977850539/LHJn77ogAAAABJRU5ErkJggg.png",
            "geo": "https://cdn.discordapp.com/attachments/1123068558457458781/1130150361156558908/LO16g6cDIiABgjmJRxVQ0UANBMyN94CIQIZmQOaCPxKBqmyh4mBooAAB0FBNDAiI2MyZMgZIiLfIscDPpu3m5nBFMyDxFWdbYPIBGXL7lE0H8BVNzRsAgoeccAAAAASUVORK5CYII.png",
            "electro": "https://cdn.discordapp.com/attachments/1123068558457458781/1130148173835423897/D3t67q5Jw9o8xRd9aFp5jHZlG5FbCOFzl3qKMXuRSbhY455QmW51hVXa0435cEPERs27ZiSSmllEKt6zoiUoC2badpSimVgxQ1QkTFC8gzlnn2HJQ9MPMwDLfbrfw97VUUCjyUxtImgVcmkrLAzCKckRYA1TNFvZHdz0iPAAAAABJRU5ErkJggg.png",
            "dendro": "https://cdn.discordapp.com/attachments/1123068558457458781/1130146554825674782/d2qM3N9QvftRwtuD8sdmMqCtYdFlDq3BEbf4TkNcJV9er97f14PN4TUNRvKvZ4OP8vDC0B4QnXIxAAAAAASUVORK5CYII.png",
            "shado": "https://cdn.discordapp.com/attachments/1123068558457458781/1130152488117469224/wUkGaqMVtNLAAAAABJRU5ErkJggg.png",
            "photo": "https://cdn.discordapp.com/attachments/1123068558457458781/1130151849761185802/DwtOFV4PkoU8yhjPhg2UJdQHxLYru1PLoTvKVA4RoVkwhosjrfwAv8yGiPwOJAAAAABJRU5ErkJggg.png",
            "anemo": "https://cdn.discordapp.com/attachments/1123068558457458781/1130151129326551121/w9HJP8kP0OjvwAAAABJRU5ErkJggg.png",
        }

        return background[ele.lower()]

    def ele_color(self, ele):
        # Converts element to discord embed color
        color = {
            "pyro": discord.Color.from_rgb(220, 20, 60),
            "cryo": discord.Color.from_rgb(176, 224, 230),
            "hydro": discord.Color.from_rgb(0, 255, 255),
            "geo": discord.Color.from_rgb(160, 82, 45),
            "electro": discord.Color.from_rgb(255, 215, 0),
            "dendro": discord.Color.from_rgb(46, 139, 87),
            "shado": discord.Color.from_rgb(0, 0, 0),
            "photo": discord.Color.from_rgb(255, 255, 255),
            "anemo": discord.Color.from_rgb(192, 192, 192),
        }

        return color[ele.lower()]

    def ele_multiplier(self, ele: str, ele2: str):
        elements = {
            "pyro": ["dendro", "cryo"],
            "electro": ["hydro", "anemo"],
            "hydro": ["pyro"],
            "cryo": ["dendro", "geo"],
            "anemo": ["geo"],
            "geo": ["pyro", "electro"],
            "dendro": ["geo", "hydro"],
            "photo": ["shado"],
            "shado": ["photo"],
        }

        if ele2 in elements[ele]:
            if ele not in elements[ele2]:
                multiplier = 1.5
                multiplier2 = 0.7
            else:
                multiplier = 1.5
                multiplier2 = 1.5
        elif ele in elements[ele2]:
            if ele2 not in elements[ele]:
                multiplier = 0.7
                multiplier2 = 1.5
            else:
                multiplier = 1.5
                multiplier2 = 1.5
        else:
            multiplier = 1
            multiplier2 = 1

        return multiplier, multiplier2

    def team_ele_multiplier(self, ele: list, ele2: str):
        elements = {
            "pyro": ["dendro", "cryo"],
            "electro": ["hydro", "anemo"],
            "hydro": ["pyro"],
            "cryo": ["dendro", "geo"],
            "anemo": ["geo"],
            "geo": ["pyro", "electro"],
            "dendro": ["geo", "hydro"],
            "photo": ["shado"],
            "shado": ["photo"],
        }

        multiplier = 1
        multiplier2 = 1

        for element in elements:
            if ele2 in elements[element]:
                if element not in elements[ele2]:
                    multiplier += 0.125
                    multiplier2 -= 0.075
                else:
                    multiplier += 0.125
                    multiplier2 += 0.125
            elif element in elements[ele2]:
                if ele2 not in elements[element]:
                    multiplier -= 0.075
                    multiplier2 += 0.125
                else:
                    multiplier += 0.125
                    multiplier2 += 0.125
            else:
                multiplier += 0
                multiplier2 += 0

        return multiplier, multiplier2
