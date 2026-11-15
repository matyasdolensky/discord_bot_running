import json
import os

class RunnerProfile: #Třída běžce a jeho osobní rekordy 


    def __init__(
        #Definování všech atributů bězce
        self, 
        name: str, 
        strava_id: str, 
        discord_id: int = None, 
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
    
    def new_pb_5k(self, new_time: int) -> bool: # aktualizace rekordu na 5k. pokud je novy cas lepsi tak ho ulozi a vrati true

        if new_time <= 0: # pojistka toho ze se neulozi negativni cas nebo nula
            return False

        if self.pb_5k is None or new_time < self.pb_5k: # Pokud běžec ještě žádný rekord nemá, nebo je nový čas menší
            self.pb_5k = new_time
            return True

        return False

    @staticmethod #nepotrebuje vedet o jakou tridu jde, protože jen převádí čas z formátu MM:SS na sekundy
    def prevod_na_sekundy(time_str: str) -> int:
        #Převadi text z formáti 'MM:SS' (např. '23:30') na celkový počet sekund (1410), aby se to následne lepe ukladalo a porovnavalo

        time_parts = time_str.strip().split(":")
        if len(time_parts) != 2:
            raise ValueError("Čas musí být ve formátu MM:SS (např. 23:30).")         #Pokud je formát špatný, vyhodí chybu ValueError.
        
        minutes = int(time_parts[0])
        seconds = int(time_parts[1])
        
        if minutes < 0 or seconds < 0 or seconds >= 60:
            raise ValueError("Neplatné minuty nebo sekundy (sekundy musí být 0–59).")
            
        return minutes * 60 + seconds


    def formatovani_pb_5k(self) -> str: #Převede uložený rekord ze sekund na čitelný formát MM:SS. 
        
        if self.pb_5k is None:
            return "Zatím nic"

        minutes, seconds = divmod(self.pb_5k, 60)
        return f"{minutes}:{seconds:02d}"

    def to_dict(self) -> dict: #Převede objekt běžce na slovník (pro uložení do souboru JSON).
        return {
            "name": self.name,
            "strava_id": self.strava_id,
            "discord_id": self.discord_id,
            "pb_5k": self.pb_5k,
            "pb_10k": self.pb_10k,
            "pb_21k": self.pb_21k
        }

    @classmethod  #Vytvoří objekt RunnerProfile ze slovníku načteného ze souboru JSON.
    def from_dict(cls, data: dict):
        return cls(
            name=data["name"],
            strava_id=data["strava_id"],
            discord_id=data.get("discord_id"),
            pb_5k=data.get("pb_5k"),
            pb_10k=data.get("pb_10k"),
            pb_21k=data.get("pb_21k")
        )
