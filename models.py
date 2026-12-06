import json
import os

class RunnerProfile: #Třída běžce a jeho osobní rekordy 


    def __init__(
        #Definování všech atributů bězce
        self, 
        name: str,
        discord_id: int,  
        strava_id: str = None, 
        pb_5k: int = None,
        pb_10k: int = None,
        pb_21k: int = None
        ):

        self.name = name
        self.strava_id = strava_id
        self.discord_id = discord_id
        self.pb_5k = pb_5k
        self.pb_10k = pb_10k
        self.pb_21k = pb_21k
    
    def update_pb(self, distance: str, time_str: str) -> bool:

        new_seconds = self.prevod_na_sekundy(time_str)
        distance = distance.lower()

        if distance == "5k":
            if self.pb_5k is None or new_seconds < self.pb_5k:
                self.pb_5k = new_seconds
                return True
            return False

        elif distance == "10k":
            if self.pb_10k is None or new_seconds < self.pb_10k:
                self.pb_10k = new_seconds
                return True
            return False

        elif distance == "21k":
            if self.pb_21k is None or new_seconds < self.pb_21k:
                self.pb_21k = new_seconds
                return True
            return False

        else:
            raise ValueError("Neznámá trať! Povolené jsou pouze: 5k, 10k, 21k.")

    def remove_pb(self, distance: str) -> bool:
    
        #Smaže rekord (nastaví na None) pro zadanou trať ('5k', '10k', '21k').
        #Vrátí True, pokud tam nějaký rekord byl, nebo False, pokud už byl prázdný.
       
        distance = distance.lower()

        if distance == "5k":
            if self.pb_5k is None:
                return False
            self.pb_5k = None
            return True

        elif distance == "10k":
            if self.pb_10k is None:
                return False
            self.pb_10k = None
            return True

        elif distance == "21k":
            if self.pb_21k is None:
                return False
            self.pb_21k = None
            return True

        else:
            raise ValueError("Neznámá trať! Povolené jsou pouze: 5k, 10k, 21k.")
        

    @staticmethod #nepotrebuje vedet o jakou tridu jde, protože jen převádí čas z formátu MM:SS na sekundy
    def prevod_na_sekundy(time_str: str) -> int:
        #Převadi text z formáti 'MM:SS' (např. '23:30') na celkový počet sekund (1410), aby se to následne lepe ukladalo a porovnavalo

        time_parts = time_str.strip().split(":")
        if len(time_parts) == 2: #vyvolava se pokud zadany cas ma 2 casti - minuty a sekundy
            # Formát MM:SS
            minutes = int(time_parts[0])
            seconds = int(time_parts[1])
        elif len(time_parts) == 3: #vyvolava se poud ze zadany cas ma 3 casti - hodiny, minuty a sekundy
            # Formát HH:MM:SS
            hours = int(time_parts[0])
            minutes = int(time_parts[1])
            seconds = int(time_parts[2])
            minutes += hours * 60
        else:
            raise ValueError("Čas musí být ve formátu MM:SS (např. 23:30) nebo HH:MM:SS (např. 01:23:30).") #Pokud je formát špatný, vyhodí chybu ValueError.

        if minutes < 0 or seconds < 0 or seconds >= 60:
            raise ValueError("Neplatné minuty nebo sekundy (sekundy musí být 0–59).")
            
        return minutes * 60 + seconds


    @staticmethod
    def format_seconds(total_seconds: int) -> str:
        #slouzi pak při volani rekordu zpet aby se v žebricku zobrazili v normalnim formatu a ne v sekundach (napr. 1410 -> 23:30)
        if total_seconds is None:
            return "Zatím žádný rekord"

        hours, remainder = divmod(total_seconds, 3600)
        minutes, seconds = divmod(remainder, 60)

        if hours > 0:
            return f"{hours}:{minutes:02d}:{seconds:02d}" #02d ze se doplni nula pokud je to jednociferne (napr. 05:09 misto 5:9)
        return f"{minutes}:{seconds:02d}"


    def to_dict(self) -> dict: #Převede objekt běžce na slovník a ulozi ho do soiuboru json aby se pri zavreni programu nesmazal
        return {
            "name": self.name,
            "strava_id": self.strava_id,
            "discord_id": self.discord_id,
            "pb_5k": self.pb_5k,
            "pb_10k": self.pb_10k,
            "pb_21k": self.pb_21k
        }

    @classmethod  #Vytvoří objekt RunnerProfile z načteného JSON, aby se mohl vyvolat a znovu pouzit v programu
    def from_dict(cls, data: dict):
        return cls(
            name=data["name"],
            strava_id=data.get("strava_id"),
            discord_id=data.get("discord_id"),
            pb_5k=data.get("pb_5k"),
            pb_10k=data.get("pb_10k"),
            pb_21k=data.get("pb_21k")
        )

    def get_summary(self) -> str: #Vypíše všechny uložené informace o běžci. Používá se v příkazu !profile
        pb5 = self.format_seconds(self.pb_5k)
        pb10 = self.format_seconds(self.pb_10k)
        pb21 = self.format_seconds(self.pb_21k)
        
        return (
            f"🏃 **Profil běžce: {self.name}**\n"
            f"• Strava ID: `{self.strava_id}`\n"
            f"• Strava: https://www.strava.com/athletes/{self.strava_id}\n"
            f"• 5 km PB: **{pb5}**\n"
            f"• 10 km PB: **{pb10}**\n"
            f"• Půlmaraton PB: **{pb21}**"
        )