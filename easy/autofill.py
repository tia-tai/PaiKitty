import requests


class AutoFill:
    def character(self, name: str):
        # This function is used to autocomplete longer character names
        characters = {
            "Hu": "Hu Tao",
            "Tao": "Hu Tao",
            "Raiden": "Raiden Shogun",
            "Shogun": "Raiden Shogun",
            "Yae": "Yae Miko",
            "Miko": "Yae Miko",
            "Kuki": "Kuki Shinobu",
            "Shinobu": "Kuki Shinobu",
        }

        if name in characters:
            return characters[name.title()]
        else:
            return name

    def weapon(self, name: str):
        # This funciton is used to autocomplete weapons with - in their name
        weapons = {
            "Freedom-sworn": "Freedom-Sworn",
            "Key Of Khaj-nisut": "Key Of Khaj-Nisut",
            "Luxurious Sea-lord": "Luxurious Sea-Lord",
            "Snow-tombed Starsilver": "Snow-Tombed Starsilver",
            "Primordial Jade Winged-spear": "Primordial Jade Winged-Spear",
            '"the catch"': '"The Catch"',
        }

        if name in weapons:
            return weapons[name]
        else:
            return name

    def check_image(self, url: str):
        image_formats = (
            "image/png",
            "image/jpeg",
            "image/jpg",
            "image/gif",
            "image/tiff",
        )
        if "https://" not in url:
            url = "https://" + url
        try:
            r = requests.get(url)
            if r.status_code == 200:
                r = requests.head(url)
                if r.headers["content-type"] in image_formats:
                    return True
                return False
        except requests.ConnectionError:
            return False
