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
    
    def new_pb_5k(self, new_time: int) -> bool: # aktualizace rekordu na 5k. pokud je novy cas lepsi tak ho ulozi a vrati true, ten bool a znamena ze funkce vrati True nebo False

        if new_time <= 0: # pojistka toho ze se neulozi negativni cas nebo nula
            return False

        if self.pb_5k is None or new_time < self.pb_5k: # Pokud běžec ještě žádný rekord nemá, nebo je nový čas menší
            self.pb_5k = new_time
            return True

        return False

    def new_pb_10k(self, new_time: int) -> bool: # aktualizace rekordu na 10k. pokud je novy cas lepsi tak ho ulozi a vrati true

        if new_time <= 0: # pojistka toho ze se neulozi negativni cas nebo nula
            return False

        if self.pb_10k is None or new_time < self.pb_10k: # Pokud běžec ještě žádný rekord nemá, nebo je nový čas menší
            self.pb_10k = new_time
            return True

        return False    

    def new_pb_21k(self, new_time: int) -> bool: # aktualizace rekordu na 21k. pokud je novy cas lepsi tak ho ulozi a vrati true

        if new_time <= 0: # pojistka toho ze se neulozi negativni cas nebo nula
            return False

        if self.pb_21k is None or new_time < self.pb_21k: # Pokud běžec ještě žádný rekord nemá, nebo je nový čas menší
            self.pb_21k = new_time
            return True

        return False   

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
            strava_id=data["strava_id"],
            discord_id=data.get("discord_id"),
            pb_5k=data.get("pb_5k"),
            pb_10k=data.get("pb_10k"),
            pb_21k=data.get("pb_21k")
        )

    def get_summary(self) -> str: #Vypíše všechny uložené informace o běžci. Používá se v příkazu !profil
        pb5 = self.format_seconds(self.pb_5k)
        pb10 = self.format_seconds(self.pb_10k)
        pb21 = self.format_seconds(self.pb_21k)
        
        return (
            f"🏃 **Profil běžce: {self.name}**\n"
            f"• Strava ID: `{self.strava_id}`\n"
            f"• 5 km PB: **{pb5}**\n"
            f"• 10 km PB: **{pb10}**\n"
            f"• Půlmaraton PB: **{pb21}**"
        )