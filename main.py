#Import knihoven a nástrojů které jsou poitřeba pro komunikaci s discordem
import json # knihovna pro praci se soubory JSON (ukladani a nacitani dat)
import asyncio # knihovna pro asynchronni beh (bot pri cekani na odpoved nezamrzne, ale muze obsluhovat dalsi lidi)
import os # prace se soubory a systemovymi promennymi
import discord # hlavni knihovna pro komunikaci s Discord API
import requests # knihovna pro odesilani HTTP pozadavku (vyuzito pro API pocasi)
from discord.ext import commands # modul z discord.py pro tvorbu prikazu s prefixem
from dotenv import load_dotenv # nacte promenne ze skryteho souboru .env
from models import RunnerProfile # import nasi vlastni tridy RunnerProfile ze souboru models.py

# Načte token discord bota z .env
load_dotenv(override=True) #funkce která otevírá soubory .env
TOKEN = os.getenv("DISCORD_TOKEN") #vytáhne ten token a nahraje ho do proměnné TOKEN v tomhle souboru main.py

# Nastavení oprávnění bota (aby viděl zprávy)
opravneni = discord.Intents.default() #ze třídy discord.Intents se vytvoří promenna opravneni (klido muzem prejmenovat na jinou, ale musime to zmenit i ve zbytku kodu)
opravneni.message_content = True #timhle povolujeme aby discord bot cetl zpravy na discordu aby mohl prave cist potom prikazy (defaultne je pro bota cteni zprav vyple)

# Volání bota polocí prefixu '!'
bot = commands.Bot(command_prefix="!", intents=opravneni, help_command=None) 

SOUBOR_DATA = "bezci.json" # konstanta s nazvem souboru, kam se ukladaji data

def uloz_bezce(): # funkce pro ulozeni seznamu bezcu do souboru JSON
    data = [b.to_dict() for b in bezci] # prevede kazdy objekt RunnerProfile v seznamu na slovnik (dict)
    with open(SOUBOR_DATA, "w", encoding="utf-8") as f: # otevre soubor pro zapis (w) s podporou cestiny
        json.dump(data, f, indent=4, ensure_ascii=False) # zapise data do JSONu s odsazenim 4 mezery pro citelnost

def nacti_bezce() -> list: # funkce nacte data ze souboru a vrati seznam (list) objektu RunnerProfile
    if not os.path.exists(SOUBOR_DATA): # kontrola jestli soubor uz existuje (pokud ne, vrati prazdny seznam)
        return []
    with open(SOUBOR_DATA, "r", encoding="utf-8") as f: # otevre soubor pro cteni (r)
        data = json.load(f) # nacte JSON ze souboru jako seznam slovniku
        return [RunnerProfile.from_dict(polozka) for polozka in data] # ze slovniku vytvori zpet instance tridy RunnerProfile

bezci = nacti_bezce() # seznam  obsahujici instance vsech nactenych bezcu

@bot.event # dekorator rikajici knihovne ze tato funkce reaguje na konkretni udalost na discordu
async def on_ready(): # asynchronni funkce se spusti automaticky ve chvili kdy se bot prihlasi na server
    print(f"Bot je úspěšně přihlášen jako {bot.user}") # vypise potvrzeni do terminalu

@bot.command() # dekorator ktery z funkce udela prikaz na discordu (vola se !ping)
async def ping(ctx): # ctx (context) nese informace o zprave, autorovi a kanalu odkud prikaz prisel
    await ctx.send("Pong! Běžecký bot je připraven.") # await ceka na odeslani odpovedi zpet na discord

@bot.command() # dalsi prikaz (!motivace)
async def motivace(ctx):
    await ctx.send("WHOS GONNA CARRY THE BOATS? YOU ARE!") # posle motivacni hlasku do kanalu
  
@bot.command()  #Vypočítá průměrné tempo na kilometr pokud napiseme zpravu !tempo "cas behu"  "kolik km pobezime"
async def tempo(ctx, cas_minuty: float = None , vzdalenost_km: float = None):
    if cas_minuty is None or vzdalenost_km is None: # Kontrola že jsou zadaný oba údaje
        await ctx.send("❌ Něco ti tam chybí kamaráde! Musíš to napsat takhle: **!tempo <čas v minutách> <vzdálenost v km>**. (např. !tempo 25 5).")
        return

    if vzdalenost_km <= 0 or cas_minuty <= 0:
        await ctx.send("Čas i vzdálenost musí být větší než nula! Přece nepoběžíš do minulosti ne?")
        return  
    sekundy_na_km = (cas_minuty * 60) / vzdalenost_km   # Převedeme celkový čas na sekundy a vydělíme vzdáleností

    minuty, sekundy = divmod(round(sekundy_na_km), 60)  # Funkce divmod rozdělí sekundy na celé minuty a zbývající sekundy, round zaokrouhlí na celá čísla (aby tempo bylo 4:35,2 ale 4:35  )

    await ctx.send(f"Tvoje průměrné tempo je **{minuty}:{sekundy:02d} min/km**!")  # :02d zajistí, že u jednociferných sekund se doplní nula (např. 4:05 místo 4:5)


@tempo.error # dekorator zachytavajici chyby ktere vzniknou pri spusteni prikazu !tempo
async def tempo_error(ctx, error): # odchyti chybu, pokud uzivatel zada text misto cisel
    if isinstance(error, commands.BadArgument): # kontrola jestli jde o chybu spatneho datoveho typu argumentu
        await ctx.send("❌ Musíš tam psát normální čísla! A používat tečku místo čárky pokud píšeš desetinná čísla.. (např. !tempo 24.5 5).")

@bot.group(invoke_without_command=True) # skupina prikazu pod !profile (invoke_without_command=True umozni spustit !profile i bez podprikazu add/remove)
async def profile(ctx, identifikator: str = None): # identifikator je volitelny parametr (vychozi hodnota None)

    # 1. Varianta: Bez parametru -> tvuj vlastni profil podle Discord ID
    if identifikator is None: # pokud uzivatel napsal jen samotne !profile
        for b in bezci: # projde vsechny ulozene instance bezcu v seznamu
            if b.discord_id == ctx.author.id: # porovna discord_id bezce s ID uzivatele ktery prikaz napsal
                await ctx.send(b.get_summary()) # zavola metodu objektu pro vypis profilu a posle na discord
                return # ukonci funkci aby kod nepokracoval dal
        await ctx.send("❌ Nemáš ještě profil! Vytvoř si ho přes `!profile add <strava_id>`.") # hlaska kdyz profil neexistuje
        return

    # 2. Varianta: Hledame presnou shodu podle unikatniho Strava ID (vypise cely profil i s PB)
    for b in bezci:
        if b.strava_id == identifikator: # kontrola shody Strava ID
            await ctx.send(b.get_summary()) # vypise profil a rekordy
            return

    # 3. Varianta: Hledame podle jmena
    nalezeni = [b for b in bezci if b.name.lower() == identifikator.lower()] # list comprehension vyfiltruje vsechny bezce se shodnym jmenem (nerozlisuje mala a velka pismena)

    if len(nalezeni) == 0: # pokud je seznam nalezenych bezcu prazdny
        await ctx.send(f"❌ Běžce se jménem ani Strava ID **{identifikator}** jsem v seznamu nenašel.")
    elif len(nalezeni) == 1: # pokud se nasel prave jeden bezec se stejnym jmenem
        # Je jen jeden -> vypiseme cely profil vcetne PB
        await ctx.send(nalezeni[0].get_summary()) # zavola metodu objektu pro vypis profilu a posle na discord
    else: # pokud existuje vice bezcu se stejnym jmenem
        # Je jich vice -> vypiseme jen prehled bez PB a vyzadame si Strava ID
        zprava = f"⚠️ Běžců se jménem **{identifikator}** je v seznamu více:\n" # pripravi uvodni text zpravy
        for b in nalezeni:
            zprava += f"• **{b.name}** – Strava ID: `{b.strava_id}`\n" # ke zprave postupne pripoji radek pro kazdeho nalezeneho bezce
        zprava += "\nPro zobrazení detailu a rekordů zadej `!profile <strava_id>`."
        await ctx.send(zprava) # odesle vyslednou poskladanou zpravu na discord


@profile.command(name="add") # podprikaz skupiny !profile (vola se !profile add)
async def profile_add(ctx, arg1: str = None, arg2: str = None): # prijima az dva volitelne textove parametry
    if arg1 is None: # kontrola jestli uzivatel zadal aspon jeden parametr
        await ctx.send("❌ Špatné zadání! Použij `!profile add <strava_id>` nebo `!profile add <jmeno> <strava_id>`.")
        return # ukonci funkci pri chybe

    # 1. Varianta: Zadano jen Strava ID (!profile add 486468)
    if arg2 is None: # pokud chybi druhy parametr, bere se arg1 jako Strava ID autora zpravy
        jmeno = ctx.author.display_name # vezme zobrazovane jmeno uzivatele na discordu
        discord_id = ctx.author.id # ulozi unikatni ciselne ID uzivatele na discordu
        strava_id = arg1 # prvni argument je Strava ID

        for b in bezci: # projde seznam existujicich bezcu
            if b.discord_id == discord_id: # kontrola jestli uz tento uzivatel svuj profil nema
                await ctx.send("⚠️ Svůj profil už máš vytvořený!")
                return

    # 2. Varianta: Zadano jmeno i Strava ID (!profile add Jakub 4846)
    else: # pokud byly zadany oba argumenty, pridavame jineho bezce
        jmeno = arg1 # prvni argument je jmeno bezce
        discord_id = None # cizi bezec nema prirazene Discord ID (None)
        strava_id = arg2 # druhy argument je Strava ID

        # Kontrola, aby jmeno nebylo slozene pouze z cislic (napr. "1" nebo "4846")
        if jmeno.isdigit(): # metoda .isdigit() vraci True pokud text tvori jen cislice
            await ctx.send("❌ Jméno běžce nemůže být tvořeno pouze číslem (mohlo by se plést se Strava ID)!")
            return

    # Spolecna kontrola: Strava ID musi byt vzdy jedinecne
    for b in bezci: # projde vsechny ulozene bezce
        if b.strava_id == strava_id: # overi duplicitu Strava ID
            await ctx.send(f"⚠️ Běžec se Strava ID `{strava_id}` (**{b.name}**) už v seznamu existuje!")
            return

    novy_bezec = RunnerProfile( # vytvoreni nove instance (objektu) tridy RunnerProfile
        name=jmeno,
        discord_id=discord_id,
        strava_id=strava_id
    )
    bezci.append(novy_bezec) # prida novy objekt na konec globalniho seznamu bezci
    uloz_bezce() # zapise aktualizovany seznam bezcu do souboru bezci.json
    await ctx.send(f"✅ Profil vytvořen pro **{novy_bezec.name}** (Strava ID: `{novy_bezec.strava_id}`).")


@profile.command(name="remove") # podprikaz skupiny !profile (vola se !profile remove)
async def profile_remove(ctx, cil: str = None): # cil je volitelny parametr (jmeno nebo Strava ID ke smazani)

    cilovy_bezec = None # lokalni promenna do ktere si ulozime nalezeny objekt bezce (zatim prazdna)

    if cil is None: # pokud uzivatel napsal jen !profile remove bez parametru, maze sam sebe
        for b in bezci: # projde seznam vsech ulozenych bezcu
            if b.discord_id == ctx.author.id: # hleda shodu podle Discord ID autora zpravy
                cilovy_bezec = b # ulozi odkaz na nalezeny objekt RunnerProfile
                break # ukonci cyklus for hned po nalezeni (nemusi hledat dal)
        if cilovy_bezec is None: # pokud se v cyklu nikdo nenasel
            await ctx.send("❌ Nemáš žádný vlastní profil, který by šel odstranit.")
            return # ukonci celou funkci

    else: # pokud uzivatel zadal jmeno nebo Strava ID do parametru cil
        for b in bezci: # nejdriv zkusi najit presnou shodu podle Strava ID
            if b.strava_id == cil:
                cilovy_bezec = b
                break # ukonci cyklus

        if cilovy_bezec is None: # pokud se nenasel podle Strava ID, hleda podle jmena
            nalezeni = [b for b in bezci if b.name.lower() == cil.lower()] # vyfiltruje vsechny bezce se stejnym jmenem

            if len(nalezeni) == 0: # nenasel se vubec nikdo
                await ctx.send(f"❌ Běžce se jménem ani Strava ID **{cil}** jsem v seznamu nenašel.")
                return
            elif len(nalezeni) > 1: # naslo se vic lidi se stejnym jmenem (napr. dva Jakubove)
                ids = ", ".join(f"`{b.strava_id}`" for b in nalezeni) # spoji jejich Strava ID carkou do jednoho textu
                await ctx.send(f"⚠️ Běžců se jménem **{cil}** je více! Upřesni, kterého chceš smazat, pomocí Strava ID: {ids}")
                return
            cilovy_bezec = nalezeni[0] # nasel se prave jeden, vezmeme prvni (a jediny) prvek ze seznamu

    def kontrola(zprava): # vnitrni (lokalni) funkce, ktera overuje, jestli odpovida spravny uzivatel ve stejnem kanalu
        return zprava.author == ctx.author and zprava.channel == ctx.channel # vraci True jen kdyz sedi autor i kanal

    await ctx.send( # posle na discord vyzvu k potvrzeni smazani
        f"⚠️ Opravdu chceš smazat profil **{cilovy_bezec.name}** (Strava ID: `{cilovy_bezec.strava_id}`)?\n"
        f"Napiš **ano** nebo **ne** (máš na to 15 sekund)."
    )

    try: # blok try-except zachytava vyjimku, kdyz uzivatel nestihne odpovedet do 15 sekund
        odpoved = await bot.wait_for("message", check=kontrola, timeout=15.0) # asynchronne ceka na dalsi zpravu splnujici funkci kontrola (max 15.0 s - float)
    except asyncio.TimeoutError: # pokud vyprsi casovy limit, zachyti se tato vyjimka a program nespadne
        await ctx.send("⏱️ Čas na potvrzení vypršel, mazání bylo zrušeno.")
        return # ukonci funkci

    text_odpovedi = odpoved.content.lower().strip() # vezme text zpravy, prevede na mala pismena (.lower) a orizne mezery kolem (.strip)

    if text_odpovedi == "ano": # pokud uzivatel smazani potvrdil
        bezci.remove(cilovy_bezec) # odstrani nalezeny objekt bezce ze seznamu v pameti
        uloz_bezce() # ulozi zmenu natrvalo do souboru bezci.json
        await ctx.send(f"🗑️ Profil běžce **{cilovy_bezec.name}** (Strava ID: `{cilovy_bezec.strava_id}`) byl trvale odstraněn.")
    elif text_odpovedi == "ne": # pokud uzivatel napsal ne
        await ctx.send("❌ Mazání bylo zrušeno.")
    else: # pokud napsal cokoliv jineho nez ano nebo ne
        await ctx.send("❓ Neplatná odpověď (očekával jsem **ano** nebo **ne**), mazání bylo zrušeno.")



@bot.command() # dekorator pro samostatny prikaz !profily
async def profily(ctx):
    # Vypise seznam vsech registrovanych bezcu
    if len(bezci) == 0: # kontrola jestli je globalni seznam bezci prazdny
        await ctx.send("Zatím tu není žádný uložený běžec.")
        return # ukonci funkci

    zprava = "**📋 Uložení běžci:**\n" # uvodni nadpis zpravy (datovy typ str)
    for b in bezci: # cyklus projde kazdou instanci bezce v seznamu
        zprava += f"- **{b.name}** (Strava: https://www.strava.com/athletes/{b.strava_id})\n" # k textu zpravy pripoji jmeno a odkaz na Stravu pres f-string

    await ctx.send(zprava) # odesle kompletni seznam na discord


@bot.group() # vytvari skupinu prikazu pod !pb 
async def pb(ctx):
    # Hlavni skupina prikazu pro osobni rekordy (!pb add ..., !pb remove ...)
    if ctx.invoked_subcommand is None: # pokud uzivatel napsal jen samotne !pb bez podprikazu add nebo remove
        await ctx.send("❌ Použij: `!pb add <5k|10k|21k> <čas>` nebo `!pb add <5k|10k|21k> <jmeno_nebo_id> <čas>`")


@pb.command(name="add") # podprikaz skupiny !pb (vola se !pb add)
async def pb_add(ctx, trat: str = None, arg1: str = None, arg2: str = None): # prijima trat a az dva dalsi parametry 
    if trat is None or arg1 is None: # kontrola jestli byly zadany aspon dva parametry (trat a cas)
        await ctx.send("❌ Špatné zadání! Použij `!pb add <5k|10k|21k> <čas>` nebo `!pb add <5k|10k|21k> <jmeno_nebo_id> <čas>`.")
        return # ukonci funkci

    # 1. Varianta: Zadana trat a cas (!pb add 5k 22:30) -> zapisujeme autorovi zpravy
    if arg2 is None: # pokud chybi treti parametr, zapisuje se rekord tomu kdo prikaz napsal
        cas = arg1 # druhy parametr je cas
        cilovy_bezec = None # promenna pro nalezeny objekt bezce
        for b in bezci: # projde seznam ulozenych bezcu
            if b.discord_id == ctx.author.id: # hleda bezce podle Discord ID autora
                cilovy_bezec = b # ulozi odkaz na instanci bezce
                break # ukonci cyklus

        if cilovy_bezec is None: # pokud si autor jeste nevytvoril profil
            await ctx.send("❌ Nemáš ještě vytvořený profil! Použij nejdříve `!profil add <strava_id>`.")
            return

    # 2. Varianta: Zadana trat, identifikator a cas (!pb add 5k Jakub 22:30)
    else: # pokud byly zadany vsechny tri parametry, zapisujeme rekord jinemu bezci
        identifikator = arg1 # druhy parametr je jmeno nebo Strava ID
        cas = arg2 # treti parametr je cas
        cilovy_bezec = None

        # Nejdriv hledame presnou shodu podle unikatniho Strava ID
        for b in bezci:
            if b.strava_id == identifikator:
                cilovy_bezec = b
                break

        # Pokud se to neshoduje se Strava ID, hledame podle jmena
        if cilovy_bezec is None:
            nalezeni = [b for b in bezci if b.name.lower() == identifikator.lower()] # vyfiltruje bezce se stejnym jmenem

            if len(nalezeni) == 0: # nenasel se nikdo
                await ctx.send(f"❌ Běžce se jménem ani Strava ID **{identifikator}** jsem v seznamu nenašel.")
                return
            elif len(nalezeni) > 1: # naslo se vic bezcu se stejnym jmenem
                ids = ", ".join(f"`{b.strava_id}`" for b in nalezeni)
                await ctx.send(f"⚠️ Běžců se jménem **{identifikator}** je více! Zadej místo jména jeho unikátní Strava ID: {ids}")
                return
            cilovy_bezec = nalezeni[0] # nasel se jeden bezec, ulozime si ho

    # Samotny prevod casu a ulozeni pres metodu ve tride RunnerProfile
    try: # blok try-except zachytava vyjimku ValueError z metody update_pb (napr. spatny format casu nebo neznama trat)
        je_to_rekord = cilovy_bezec.update_pb(trat, cas) # zavola metodu na objektu, vrati True kdyz jde o novy rekord, jinak False
        if je_to_rekord: # pokud se rekord opravdu zlepsil
            uloz_bezce() # zapise novy stav do bezci.json
            await ctx.send(f"🎉 NOVÝ REKORD ({trat.lower()})! **{cilovy_bezec.name}** (Strava ID: `{cilovy_bezec.strava_id}`) má nové PB: **{cas}**!")
        else: # pokud zadany cas nebyl rychlejsi nez soucasny rekord
            await ctx.send(f"⏱️ Čas **{cas}** je pomalejší než dosavadní rekord běžce **{cilovy_bezec.name}** na {trat.lower()}.")
    except ValueError as chyba: # odchyti chybu vyhozenou pomoci raise ValueError v models.py a vypise jeji text uzivateli
        await ctx.send(f"❌ Chyba: {chyba}")



@pb.command(name="remove") # podprikaz skupiny !pb 
async def pb_remove(ctx, trat: str = None, identifikator: str = None): # prijima trat a volitelny identifikator bezce

    if trat is None: # kontrola jestli uzivatel zadal aspon trat
        await ctx.send("❌ Zadej trať! Použij `!pb remove <5k|10k|21k>` nebo `!pb remove <5k|10k|21k> <jmeno_nebo_id>`.")
        return # ukonci funkci

    # 1. Varianta: Bez identifikatoru (!pb remove 5k) -> mazeme rekord autorovi zpravy
    if identifikator is None: # pokud nebyl zadan konkretni bezec, hleda se autor zpravy
        cilovy_bezec = None # promenna pro ulozeni odkazu na nalezeny objekt bezce
        for b in bezci: # projde seznam ulozenych bezcu
            if b.discord_id == ctx.author.id: # hleda shodu podle Discord ID autora
                cilovy_bezec = b # ulozi odkaz na instanci bezce
                break # ukonci cyklus hned po nalezeni

        if cilovy_bezec is None: # pokud autor nema zalozeny profil
            await ctx.send("❌ Nemáš ještě vytvořený profil! Použij nejdříve `!profile add <strava_id>`.") # POZOR: v kodu mas tady zase !profil bez e
            return

    # 2. Varianta: S identifikatorem (!pb remove 5k Jakub nebo !pb remove 5k 4846)
    else: # pokud uzivatel zadal jmeno nebo Strava ID
        cilovy_bezec = None

        # Nejdriv hledame presnou shodu podle unikatniho Strava ID
        for b in bezci:
            if b.strava_id == identifikator: # presna shoda Strava ID
                cilovy_bezec = b
                break

        # Pokud se to neshoduje se Strava ID, hledame podle jmena
        if cilovy_bezec is None:
            nalezeni = [b for b in bezci if b.name.lower() == identifikator.lower()] # vyfiltruje bezce se stejnym jmenem

            if len(nalezeni) == 0: # nenasel se nikdo
                await ctx.send(f"❌ Běžce se jménem ani Strava ID **{identifikator}** jsem v seznamu nenašel.")
                return
            elif len(nalezeni) > 1: # naslo se vic bezcu se stejnym jmenem
                ids = ", ".join(f"`{b.strava_id}`" for b in nalezeni) # spoji jejich Strava ID do textu
                await ctx.send(f"⚠️ Běžců se jménem **{identifikator}** je více! Zadej místo jména jeho unikátní Strava ID: {ids}")
                return
            cilovy_bezec = nalezeni[0] # nasel se prave jeden bezec, ulozime prvni prvek seznamu

    # Samotne smazani rekordu pres metodu ve tride RunnerProfile
    try: # zachyti pripadnou vyjimku ValueError z metody remove_pb (kdyz uzivatel zada spatnou trat)
        byl_smazan = cilovy_bezec.remove_pb(trat) # zavola metodu objektu, vrati True kdyz rekord existoval a smazal se, jinak False
        if byl_smazan: # pokud se rekord opravdu vymazal
            uloz_bezce() # zapise zmenu do souboru bezci.json
            await ctx.send(f"🗑️ Rekord na **{trat.lower()}** běžce **{cilovy_bezec.name}** (Strava ID: `{cilovy_bezec.strava_id}`) byl smazán.")
        else: # pokud bezec na teto trati zadny rekord ulozeny nemel
            await ctx.send(f"ℹ️ Běžec **{cilovy_bezec.name}** nemá na trati **{trat.lower()}** žádný uložený rekord.")
    except ValueError as chyba: # odchyti chybu z models.py (napr. neznama trat) a vypise ji uzivateli
        await ctx.send(f"❌ Chyba: {chyba}")


@bot.command() # dekorator pro prikaz !behani
async def behani(ctx, *, mesto: str = "Praha"): # hvezdicka * zajisti ze se cely vice-slovny nazev mesta (napr. Usti nad Labem) ulozi do jedne promenne mesto, vychozi hodnota je Praha

    try: # blok try-except zachyti chybu site nebo nedostupnosti API serveru
        # 1. Ziskani GPS souradnic mesta pres Open-Meteo Geocoding API
        geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={mesto}&count=1&language=cs&format=json" # sestavi URL adresu pro vyhledani mesta
        geo_odpoved = requests.get(geo_url, timeout=5).json() # posle HTTP GET pozadavek (max 5 s) a prevede odpoved z JSONu na slovnik (dict)

        if "results" not in geo_odpoved or len(geo_odpoved["results"]) == 0: # kontrola jestli API vratilo nejaky vysledek
            await ctx.send(f"❌ Město **{mesto}** jsem na mapě nenašel. Zkus napsat název bez překlepů.")
            return # ukonci funkci

        lokace = geo_odpoved["results"][0] # vezme prvni nalezene mesto ze seznamu vysledku (slovnik dict)
        lat = lokace["latitude"] # vytahne zemepisnou sirku (datovy typ float)
        lon = lokace["longitude"] # vytahne zemepisnou delku (datovy typ float)
        nazev_mesta = lokace["name"] # vytahne presny nazev nalezeneho mesta (datovy typ str)

        # 2. Stazeni aktualniho pocasi pro dane souradnice
        weather_url = ( # sestavi URL pro dotaz na aktualni pocasi podle souradnic
            f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
            f"&current=temperature_2m,apparent_temperature,precipitation,wind_speed_10m"
        )
        pocasi_data = requests.get(weather_url, timeout=5).json() # stahne data o pocasi a prevede JSON na Python slovnik
        aktualne = pocasi_data["current"] # vytahne vnoreny slovnik s aktualnimi hodnotami

        teplota = aktualne["temperature_2m"] # realna teplota ve stupnich Celsia (float)
        pocitova = aktualne["apparent_temperature"] # pocitova teplota (float)
        srazky = aktualne["precipitation"] # srazky v mm (float)
        vitr = aktualne["wind_speed_10m"] # rychlost vetru v km/h (float)

        # 3. Vyhodnoceni doporuceni na beh podle pocitove teploty a podminek
        if pocitova < -5: # vetveni if-elif-else podle teplotnich intervalu
            obleceni = "Kamo, je tam fakt kosa.. radši na to ser a dej si doma čajdu. Jeden zameškaný trénink tě nezabije.. běh v takovým mrazu ale může..."
        elif pocitova < 0:
            obleceni = "Brrrr, mrzne! Vezmi si termoprádlo, čepici, rukavice a pozor na náledí ať si nerozbiješ hubu."
        elif pocitova < 8:
            obleceni = "Noo.. je tam chladno. Ideální na dlouhé legíny/kalhoty a lehkou běžeckou bundu nebo mikinu. Lepší víc vrstev než málo."
        elif pocitova < 16:
            obleceni = "Ideálka kamaráde.. skvělé běžecké počasí! Stačí triko s dlouhým rukávem nebo krátké + tenká vrstva. Ruk cuk se zahřeješ a bude ti dobře."
        elif pocitova < 24:
            obleceni = "Už tam začíná být tepleji.. Skvělé na kraťasy a tílko nebo lehké funkční triko."
        elif pocitova < 30:
            obleceni = "Je tam slušný vedro! Hlavně si vem vodu, ale ven klidně bez trička.. jen se namaž ať se nespálíš."
        else:
            obleceni = "Vedro jako na poušti! Běž raději ráno nebo večer.. Pokud ale fakt chceš, tak bacha ať to s tebou nikde ne."

        if srazky > 0: # samostatna podminka pro dest (prida vetu na novy radek)
            obleceni += f"\n Chčije a chčije.. ({srazky} mm) tak bacha ať nešlápneš do louže."
        if vitr > 25: # samostatna podminka pro silny vitr
            obleceni += f"\n Venku je to slušný fičák ({vitr} km/h), bacha ať tě to neodfoukne."

        # 4. Sestaveni zpravy na Discord
        zprava = ( # posklada vyslednou zpravu pomoci f-stringu
            f"🏃 **Běžecká předpověď pro: {nazev_mesta}**\n"
            f"• Teplota: **{teplota} °C** (pocitově **{pocitova} °C**)\n"
            f"• Vítr: **{vitr} km/h** | Srážky: **{srazky} mm**\n\n"
            f"**Doporučení:**\n{obleceni}"
        )
        await ctx.send(zprava) # odesle zpravu na discord

    except requests.RequestException: # zachyti jakoukoliv sitovou chybu knihovny requests (napr. vypadek internetu nebo timeout)
        await ctx.send("❌ Nepodařilo se spojit se serverem s počasím. Zkus to za chvíli znovu.")


@bot.command() # dekorator pro prikaz !zebricek
async def zebricek(ctx, trat: str = None): # prijima trat jako volitelny textovy parametr

    if trat is None: # kontrola jestli uzivatel zadal trat
        await ctx.send("❌ Zadej trať! Použij `!zebricek 5k`, `!zebricek 10k` nebo `!zebricek 21k`.")
        return # ukonci funkci

    trat = trat.lower() # prevede zadany text na mala pismena (aby fungovalo i 5K nebo 10K)

    # 1. Vybereme jen bezce, kteri maji na dane trati rekord, a ulozime si dvojici (cas_v_sekundach, bezec)
    zavodnici = [] # prazdny seznam (list), do ktereho budeme ukladat n-tice (tuple) ve tvaru (cas, objekt_bezce)

    if trat == "5k": # pokud uzivatel chce zebricek na 5 km
        for b in bezci: # projde vsechny ulozene bezce
            if b.pb_5k is not None: # vybere jen ty, kteri uz maji zapsany rekord (neni None)
                zavodnici.append((b.pb_5k, b)) # prida do seznamu dvojici (tuple): cas v sekundach a odkaz na instanci bezce
    elif trat == "10k": # zebricek na 10 km
        for b in bezci:
            if b.pb_10k is not None:
                zavodnici.append((b.pb_10k, b))
    elif trat == "21k": # zebricek na pulmaraton
        for b in bezci:
            if b.pb_21k is not None:
                zavodnici.append((b.pb_21k, b))
    else: # pokud zadal jinou trat nez 5k, 10k nebo 21k
        await ctx.send("❌ Neznámá trať! Povolené jsou pouze: `5k`, `10k`, `21k`.")
        return

    # 2. Kontrola, jestli ma vubec nekdo zapsany cas
    if len(zavodnici) == 0: # pokud nikdo na teto trati rekord nema
        await ctx.send(f"ℹ️ Na trati **{trat}** zatím nemá nikdo zapsaný žádný rekord.")
        return

    # 3. Serazeni podle casu v sekundach (od nejmensiho cisla = nejrychlejsiho bezce)
    zavodnici.sort(key=lambda polozka: polozka[0]) # seradi seznam vzestupne; lambda funkce rika ze se ma radit podle prvniho prvku dvojice (casu na indexu 0)

    # 4. Sestaveni zpravy se stupni vitezu
    medaile = ["🥇", "🥈", "🥉", "🥔", "5️⃣"] # seznam ikonek pro prvnich 5 mist
    zprava = f"🏆 **Žebříček běžců – {trat.upper()}**\n\n" # nadpis zpravy (trat.upper() prevede na velka pismena, napr. 5K)

    for index, (cas_sekundy, bezec) in enumerate(zavodnici): # enumerate vraci zaroven poradi (od 0) i samotnou dvojici (cas, bezec)
        poradi = medaile[index] if index < 5 else f"**{index + 1}.**" # ternarni operator: pro index 0-4 vezme ikonku ze seznamu medaile, pro dalsi vypise cislo poradi
        formatovany_cas = RunnerProfile.format_seconds(cas_sekundy) # zavola statickou metodu tridy RunnerProfile pro prevod sekund zpet na text MM:SS nebo HH:MM:SS
        zprava += f"{poradi} **{bezec.name}** (`{bezec.strava_id}`) – **{formatovany_cas}**\n" # pripoji radek bezce ke zprave

    await ctx.send(zprava) # odesle hotovy zebricek na discord


@bot.command(name="help") # dekorator prepisuje nazev prikazu na !help (misto nazvu funkce napoveda)
async def napoveda(ctx): #Zobrazi prehled vsech prikazu bezeckeho bota.
    embed = discord.Embed( # vytvori instanci tridy Embed z knihovny discord (hezky graficky ramecek do chatu)
        title="🏃 Nápověda – Běžecký Discord Bot", # hlavni nadpis ramecku
        description="Přehled všech dostupných příkazů pro správu profilů, rekordů a počasí:", # popis pod nadpisem
        color=discord.Color.green() # nastavi zeleny prouzek na leve strane ramecku
    )

    embed.add_field( # vola metodu .add_field() na objektu embed pro pridani prvni sekce
        name="👤 Správa profilů",
        value=(
            "`!profil` – zobrazí tvůj profil a osobní rekordy\n" #
            "`!profil <jmeno | strava_id>` – zobrazí profil konkrétního běžce\n"
            "`!profily` – vypíše seznam všech registrovaných běžců\n"
            "`!profil add <strava_id>` – vytvořítvůj vlastní profil\n"
            "`!profil add <jmeno> <strava_id>` – přidá dalšího běžce\n"
            "`!profil remove [jmeno | strava_id]` – smaže profil (vyžaduje potvrzení `ano`/`ne`)"
        ),
        inline=False # sekce bude na celou sirku ramecku (ne vedle sebe)
    )

    embed.add_field( # pridani druhe sekce pro osobni rekordy
        name="⏱️ Osobní rekordy (PB) – tratě `5k`, `10k`, `21k`",
        value=(
            "`!pb add <trat> <cas>` – zapíše nový rekord tobě (formát `MM:SS` nebo `HH:MM:SS`)\n"
            "`!pb add <trat> <jmeno | strava_id> <cas>` – zapíše rekord jinému běžci\n"
            "`!pb remove <trat> [jmeno | strava_id]` – smaže uložený rekord na dané trati"
        ),
        inline=False
    )

    embed.add_field( # pridani treti sekce pro zebricky a pocasi
        name="🏆 Žebříčky & Počasí",
        value=(
            "`!zebricek <5k | 10k | 21k>` – zobrazí pořadí nejrychlejších běžců na trati\n"
            "`!behani [mesto]` – zjistí aktuální počasí (výchozí Praha) a doporučí oblečení"
        ),
        inline=False
    )

    embed.set_footer(text="Tip: Pokud mají dva běžci stejné jméno, použij místo jména jejich unikátní Strava ID.") # spodni paticka ramecku
    await ctx.send(embed=embed) # odesle objekt embed jako zpravu na discord

# Spusteni bota a blokovani terminalu do ktereho nepujde psat - funguje to jako nekonecna smycka ktera drzi ten program 24/7 dokud ho nevypnu pomoci CTRL+C
if __name__ == "__main__": # ochrana: kod uvnitr se spusti jen kdyz spustim primo tento soubor (ne pri jeho importu jinam)
    bot.run(TOKEN) # nastartuje event loop bota a prihlasi ho k Discordu pomoci tajneho tokenu


