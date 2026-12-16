import json # vestavena knihovna pro praci s JSON (tady uz se primo nepouziva, ukladani resi main.py)
import os # vestavena knihovna pro praci se soubory (stejne jako json - muzes je klidne smazat, ale nevadi)

class RunnerProfile: # definice tridy (sablony) pro objekt bezce a jeho osobni rekordy

    def __init__( # konstruktor tridy - spusti se automaticky pri vytvoreni nove instance (objektu)
        self, # odkaz na konkretni vytvarenou instanci bezce
        name: str, # jmeno bezce (datovy typ str - textovy retezec)
        discord_id: int, # unikatni ciselne ID na discordu (datovy typ int - cele cislo, nebo None)
        strava_id: str = None, # unikatni ID na Strave (ukladame jako str, muze byt None)
        pb_5k: int = None, # osobni rekord na 5 km ulozeny v sekundach jako cele cislo (int)
        pb_10k: int = None, # osobni rekord na 10 km v sekundach (int)
        pb_21k: int = None # osobni rekord na pulmaraton v sekundach (int)
    ):
        self.name = name # ulozi predane jmeno jako atribut konkretni instance
        self.strava_id = strava_id # ulozi Strava ID do atributu instance
        self.discord_id = discord_id # ulozi Discord ID do atributu instance
        self.pb_5k = pb_5k 
        self.pb_10k = pb_10k 
        self.pb_21k = pb_21k 

    def update_pb(self, distance: str, time_str: str) -> bool: # metoda tridy pro aktualizaci rekordu (vraci True/False podle toho, jestli padl rekord)
        new_seconds = self.prevod_na_sekundy(time_str) # zavola statickou metodu a prevede textovy cas (napr. "21:30") na sekundy (int)
        distance = distance.lower() # prevede nazev trate na mala pismena (aby fungovalo i "5K")

        if distance == "5k": # pokud jde o trat 5 km
            if self.pb_5k is None or new_seconds < self.pb_5k: # zapise se jen kdyz bezec jeste rekord nema (None) nebo je novy cas mensi (rychlejsi)
                self.pb_5k = new_seconds # prepise atribut instance novym rekordem v sekundach
                return True # vrati True = padl novy rekord
            return False # vrati False = novy cas byl pomalejsi nez stavajici rekord

        elif distance == "10k": # stejna logika pro 10 km
            if self.pb_10k is None or new_seconds < self.pb_10k:
                self.pb_10k = new_seconds
                return True
            return False

        elif distance == "21k": # stejna logika pro pulmaraton (21 km)
            if self.pb_21k is None or new_seconds < self.pb_21k:
                self.pb_21k = new_seconds
                return True
            return False

        else: # pokud uzivatel zadal jinou trat nez 5k, 10k nebo 21k
            raise ValueError("Neznámá trať! Povolené jsou pouze: 5k, 10k, 21k.") # vyhodi vyjimku ValueError, kterou pak odchyti main.py[cite: 35]


    def remove_pb(self, distance: str) -> bool: # metoda instance pro smazani rekordu (vraci True kdyz se smazal, False kdyz tam zadny nebyl)

        # Smaze rekord (nastavi na None) pro zadanou trat ('5k', '10k', '21k').
        # Vrati True, pokud tam nejaky rekord byl, nebo False, pokud uz byl prazdny.

        distance = distance.lower() # prevede nazev trate na mala pismena

        if distance == "5k": # pokud jde o 5 km
            if self.pb_5k is None: # pokud uz je rekord prazdny, neni co mazat
                return False # vrati False
            self.pb_5k = None # vynuluje atribut instance zpet na None
            return True # vrati True = smazani probehlo

        elif distance == "10k": # stejna logika pro 10 km
            if self.pb_10k is None:
                return False
            self.pb_10k = None
            return True

        elif distance == "21k": # stejna logika pro 21 km
            if self.pb_21k is None:
                return False
            self.pb_21k = None
            return True

        else: # pokud uzivatel zadal neplatnou trat
            raise ValueError("Neznámá trať! Povolené jsou pouze: 5k, 10k, 21k.") # vyhodi vyjimku ValueError


    @staticmethod # nepotrebuje vedet o jakou instanci ani tridu jde (nema self ani cls), jen prevadi cas na sekundy
    def prevod_na_sekundy(time_str: str) -> int: # prijima cas jako text (str) a vraci pocet sekund jako cele cislo (int)
        # Prevadi text z formatu 'MM:SS' (napr. '23:30') na celkovy pocet sekund (1410), aby se to nasledne lepe ukladalo a porovnavalo

        time_parts = time_str.strip().split(":") # orizne mezery (.strip) a rozseka text podle dvojtecky (.split) do seznamu (list)
        if len(time_parts) == 2: # vyvolava se pokud zadany cas ma 2 casti - minuty a sekundy
            # Format MM:SS
            minutes = int(time_parts[0]) # pretypuje prvni prvek seznamu (text) na cele cislo (int)
            seconds = int(time_parts[1]) # pretypuje druhy prvek seznamu na cele cislo (int)
        elif len(time_parts) == 3: # vyvolava se pokud zadany cas ma 3 casti - hodiny, minuty a sekundy
            # Format HH:MM:SS
            hours = int(time_parts[0]) # pretypuje hodiny na cele cislo (int)
            minutes = int(time_parts[1]) # pretypuje minuty na cele cislo (int)
            seconds = int(time_parts[2]) # pretypuje sekundy na cele cislo (int)
            minutes += hours * 60 # pricte hodiny prevedene na minuty k promenne minutes
        else: # pokud ma cas jiny pocet casti nez 2 nebo 3 (napr. chybi dvojtecka)
            raise ValueError("Čas musí být ve formátu MM:SS (např. 23:30) nebo HH:MM:SS (např. 01:23:30).") # pokud je format spatny, vyhodi chybu ValueError

        if minutes < 0 or seconds < 0 or seconds >= 60: # kontrola logicke platnosti casu (zadna zaporna cisla a sekundy max 59)
            raise ValueError("Neplatné minuty nebo sekundy (sekundy musí být 0–59).") # vyhodi vyjimku pri nesmyslnem case

        return minutes * 60 + seconds # vrati celkovy pocet sekund (datovy typ int)



    @staticmethod # staticka metoda - nepotrebuje pristup k instanci (self) ani tride (cls)
    def format_seconds(total_seconds: int) -> str: # prijima sekundy (int) nebo None a vraci citelny cas (str)
        # slouzi pak pri volani rekordu zpet aby se v zebricku zobrazili v normalnim formatu a ne v sekundach (napr. 1410 -> 23:30)
        if total_seconds is None: # pokud bezec na teto trati jeste nema zadny rekord
            return "Zatím žádný rekord" # vrati informativni text

        hours, remainder = divmod(total_seconds, 3600) # divmod najednou spocita celociselny podil (hodiny) a zbytek po deleni (zbyvajici sekundy)
        minutes, seconds = divmod(remainder, 60) # ze zbytku vypocita cele minuty a konecne sekundy

        if hours > 0: # pokud cas trval aspon hodinu (napr. u pulmaratonu)
            return f"{hours}:{minutes:02d}:{seconds:02d}" # :02d doplni nulu na zacatek pokud je cislo jednociferne (napr. 05:09 misto 5:9)
        return f"{minutes}:{seconds:02d}" # pro casy pod hodinu vrati format MM:SS


    def to_dict(self) -> dict: # prevede instanci bezce na slovnik (dict) - serializace pro ulozeni do JSON
        return { # vrati slovnik kde klice (str) odpovidaji nazvum atributu objektu
            "name": self.name,
            "strava_id": self.strava_id,
            "discord_id": self.discord_id,
            "pb_5k": self.pb_5k,
            "pb_10k": self.pb_10k,
            "pb_21k": self.pb_21k
        }

    @classmethod # tridni metoda - misto instance (self) dostava jako prvni parametr samotnou tridu (cls)
    def from_dict(cls, data: dict): # alternativni konstruktor: vytvori novou instanci RunnerProfile ze slovniku z JSONu (deserializace)
        return cls( # zavola konstruktor tridy cls(...) a vrati novy objekt RunnerProfile
            name=data["name"], # povinny klic ze slovniku (kdyby chybel, vyhodi KeyError)
            strava_id=data.get("strava_id"), # metoda .get() bezpecne vytahne hodnotu ze slovniku (kdyby klic chybel, vrati None misto chyby)
            discord_id=data.get("discord_id"),
            pb_5k=data.get("pb_5k"),
            pb_10k=data.get("pb_10k"),
            pb_21k=data.get("pb_21k")
        )

    def get_summary(self) -> str: # metoda instance ktera posklada prehledny textovy vypis profilu a rekordu pro !profile
        pb5 = self.format_seconds(self.pb_5k) # zavola statickou metodu pres self pro naformatovani casu na 5k
        pb10 = self.format_seconds(self.pb_10k) # naformatuje cas na 10k
        pb21 = self.format_seconds(self.pb_21k) # naformatuje cas na pulmaraton

        return ( # vrati naformatovany vice-radkovy f-string
            f"🏃 **Profil běžce: {self.name}**\n"
            f"• Strava ID: `{self.strava_id}`\n"
            f"• Strava: https://www.strava.com/athletes/{self.strava_id}\n"
            f"• 5 km PB: **{pb5}**\n"
            f"• 10 km PB: **{pb10}**\n"
            f"• Půlmaraton PB: **{pb21}**"
        )
