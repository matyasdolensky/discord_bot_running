#Import knihoven a nástrojů které jsou poitřeba pro komunikaci s discordem
import json
import asyncio
import os
import discord
import requests
from discord.ext import commands
from dotenv import load_dotenv
from models import RunnerProfile  # Import třídy RunnerProfile z models.py

# Načte token discord bota z .env
load_dotenv() #funkce která otevírá soubory .env
TOKEN = os.getenv("DISCORD_TOKEN") #vytáhne ten token a nahraje ho do proměnné TOKEN v tomhle souboru main.py

# Nastavení oprávnění bota (aby viděl zprávy)
opravneni = discord.Intents.default() #ze třídy discord.Intents se vytvoří promenna opravneni (klido muzem prejmenovat na jinou, ale musime to zmenit i ve zbytku kodu)
opravneni.message_content = True #timhle povolujeme aby discord bot cetl zpravy na discordu aby mohl prave cist potom prikazy (defaultne je pro bota cteni zprav vyple)

# Volání bota polocí prefixu '!'
bot = commands.Bot(command_prefix="!", intents=opravneni, help_command=None) 

SOUBOR_DATA = "bezci.json"

def uloz_bezce():
    data = [b.to_dict() for b in bezci]
    with open(SOUBOR_DATA, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

def nacti_bezce() -> list:
    if not os.path.exists(SOUBOR_DATA):
        return []
    with open(SOUBOR_DATA, "r", encoding="utf-8") as f:
        data = json.load(f)
        return [RunnerProfile.from_dict(polozka) for polozka in data]

bezci = nacti_bezce()

@bot.event #takzvaný dekorator ktery rika knihovne ze se stane nejaka udalost (event) tak aby spustil tuto funkci
async def on_ready(): #fuknce se musi jmenovat on_ready protoze tak se jmenuje v knihovne pro discord a fuknce se spousti v moment kdy se bot uspesne pripoji na discord
    print(f"Bot je úspěšně přihlášen jako {bot.user}")

@bot.command() #dekodator ktery udava nejaky command. ze pokud napiseme ! a jmeno toho commandu tak se spusti
async def ping(ctx): #definovani jmena commandu..  ted pokud napiseme !ping tak se spusti tento prikaz
    await ctx.send("Pong! Běžecký bot je připraven.")

@bot.command()
async def motivace(ctx):
    await ctx.send("WHOS GONNA CARRY THE BOATS? YOU ARE!")
  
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

@tempo.error
async def tempo_error(ctx, error):   #Odchytí chybu, pokud uživatel zadá text místo čísel.
    if isinstance(error, commands.BadArgument):
        await ctx.send("❌ Musíš tam psát normální čísla! A používat tečku místo čárky pokud píšeš desetinná čísla.. (např. !tempo 24.5 5).")

@bot.group(invoke_without_command=True)
async def profile(ctx, identifikator: str = None):

    # 1. Varianta: Bez parametru -> tvůj vlastní profil podle Discord ID
    if identifikator is None:
        for b in bezci:
            if b.discord_id == ctx.author.id:
                await ctx.send(b.get_summary())
                return
        await ctx.send("❌ Nemáš ještě profil! Vytvoř si ho přes `!profile add <strava_id>`.")
        return

    # 2. Varianta: Hledáme přesnou shodu podle unikátního Strava ID (vypíše celý profil i s PB)
    for b in bezci:
        if b.strava_id == identifikator:
            await ctx.send(b.get_summary())
            return

    # 3. Varianta: Hledáme podle jména
    nalezeni = [b for b in bezci if b.name.lower() == identifikator.lower()]

    if len(nalezeni) == 0:
        await ctx.send(f"❌ Běžce se jménem ani Strava ID **{identifikator}** jsem v seznamu nenašel.")
    elif len(nalezeni) == 1:
        # Je jen jeden -> vypíšeme celý profil včetně PB
        await ctx.send(nalezeni[0].get_summary())
    else:
        # Je jich více -> vypíšeme jen přehled bez PB a vyžádáme si Strava ID
        zprava = f"⚠️ Běžců se jménem **{identifikator}** je v seznamu více:\n"
        for b in nalezeni:
            zprava += f"• **{b.name}** — Strava ID: `{b.strava_id}`\n"
        zprava += "\nPro zobrazení detailu a rekordů zadej `!profile <strava_id>`."
        await ctx.send(zprava)


@profile.command(name="add")
async def profile_add(ctx, arg1: str = None, arg2: str = None):
    if arg1 is None:
        await ctx.send("❌ Špatné zadání! Použij `!profile add <strava_id>` nebo `!profile add <jmeno> <strava_id>`.")
        return

    # 1. Varianta: Zadáno jen Strava ID (!profile add 486468)
    if arg2 is None:
        jmeno = ctx.author.display_name
        discord_id = ctx.author.id
        strava_id = arg1

        for b in bezci:
            if b.discord_id == discord_id:
                await ctx.send("⚠️ Svůj profil už máš vytvořený!")
                return

    # 2. Varianta: Zadáno jméno i Strava ID (!profile add Jakub 4846)
    else:
        jmeno = arg1
        discord_id = None
        strava_id = arg2

        # Kontrola, aby jméno nebylo složené pouze z číslic (např. "1" nebo "4846")
        if jmeno.isdigit():
            await ctx.send("❌ Jméno běžce nemůže být tvořeno pouze číslem (mohlo by se plést se Strava ID)!")
            return

    # Společná kontrola: Strava ID musí být vždy jedinečné
    for b in bezci:
        if b.strava_id == strava_id:
            await ctx.send(f"⚠️ Běžec se Strava ID `{strava_id}` (**{b.name}**) už v seznamu existuje!")
            return

    novy_bezec = RunnerProfile(
        name=jmeno,
        discord_id=discord_id,
        strava_id=strava_id
    )
    bezci.append(novy_bezec)
    uloz_bezce()
    await ctx.send(f"✅ Profil vytvořen pro **{novy_bezec.name}** (Strava ID: `{novy_bezec.strava_id}`).")


@profile.command(name="remove")
async def profile_remove(ctx, cil: str = None):

    cilovy_bezec = None
    
    if cil is None:
        for b in bezci:
            if b.discord_id == ctx.author.id:
                cilovy_bezec = b
                break
        if cilovy_bezec is None:
            await ctx.send("❌ Nemáš žádný vlastní profil, který by šel odstranit.")
            return

    else:
        for b in bezci:
            if b.strava_id == cil:
                cilovy_bezec = b
                break

        if cilovy_bezec is None:
            nalezeni = [b for b in bezci if b.name.lower() == cil.lower()]

            if len(nalezeni) == 0:
                await ctx.send(f"❌ Běžce se jménem ani Strava ID **{cil}** jsem v seznamu nenašel.")
                return
            elif len(nalezeni) > 1:
                ids = ", ".join(f"`{b.strava_id}`" for b in nalezeni)
                await ctx.send(f"⚠️ Běžců se jménem **{cil}** je více! Upřesni, kterého chceš smazat, pomocí Strava ID: {ids}")
                return
            cilovy_bezec = nalezeni[0]

    def kontrola(zprava):
        return zprava.author == ctx.author and zprava.channel == ctx.channel

    await ctx.send(
        f"⚠️ Opravdu chceš smazat profil **{cilovy_bezec.name}** (Strava ID: `{cilovy_bezec.strava_id}`)?\n"
        f"Napiš **ano** nebo **ne** (máš na to 15 sekund)."
    )

    try:
        odpoved = await bot.wait_for("message", check=kontrola, timeout=15.0)
    except asyncio.TimeoutError:
        await ctx.send("⏱️ Čas na potvrzení vypršel, mazání bylo zrušeno.")
        return

    text_odpovedi = odpoved.content.lower().strip()

    if text_odpovedi == "ano":
        bezci.remove(cilovy_bezec)
        uloz_bezce()
        await ctx.send(f"🗑️ Profil běžce **{cilovy_bezec.name}** (Strava ID: `{cilovy_bezec.strava_id}`) byl trvale odstraněn.")
    elif text_odpovedi == "ne":
        await ctx.send("❎ Mazání bylo zrušeno.")
    else:
        await ctx.send("❓ Neplatná odpověď (očekával jsem **ano** nebo **ne**), mazání bylo zrušeno.")


@bot.command()
async def profily(ctx):
    # Vypíše seznam všech registrovaných běžců
    if len(bezci) == 0:
        await ctx.send("Zatím tu není žádný uložený běžec.")
        return

    zprava = "**📋 Uložení běžci:**\n"
    for b in bezci:
        zprava += f"- **{b.name}** (Strava: https://www.strava.com/athletes/{b.strava_id})\n"

    await ctx.send(zprava)


@bot.group()
async def pb(ctx):
    #Hlavní skupina příkazů pro osobní rekordy (!pb add ..., později !pb remove ...)
    if ctx.invoked_subcommand is None:
        await ctx.send("❌ Použij: `!pb add <5k|10k|21k> <čas>` nebo `!pb add <5k|10k|21k> <jmeno_nebo_id> <čas>`")


@pb.command(name="add")
async def pb_add(ctx, trat: str = None, arg1: str = None, arg2: str = None):
    if trat is None or arg1 is None:
        await ctx.send("❌ Špatné zadání! Použij `!pb add <5k|10k|21k> <čas>` nebo `!pb add <5k|10k|21k> <jmeno_nebo_id> <čas>`.")
        return

    # 1. Varianta: Zadána trať a čas (!pb add 5k 22:30) -> zapisujeme autorovi zprávy
    if arg2 is None:
        cas = arg1
        cilovy_bezec = None
        for b in bezci:
            if b.discord_id == ctx.author.id:
                cilovy_bezec = b
                break

        if cilovy_bezec is None:
            await ctx.send("❌ Nemáš ještě vytvořený profil! Použij nejdříve `!profil add <strava_id>`.")
            return

    # 2. Varianta: Zadána trať, identifikátor a čas (!pb add 5k Jakub 22:30)
    else:
        identifikator = arg1
        cas = arg2
        cilovy_bezec = None

        # Nejdřív hledáme přesnou shodu podle unikátního Strava ID
        for b in bezci:
            if b.strava_id == identifikator:
                cilovy_bezec = b
                break

        # Pokud se to neshoduje se Strava ID, hledáme podle jména
        if cilovy_bezec is None:
            nalezeni = [b for b in bezci if b.name.lower() == identifikator.lower()]

            if len(nalezeni) == 0:
                await ctx.send(f"❌ Běžce se jménem ani Strava ID **{identifikator}** jsem v seznamu nenašel.")
                return
            elif len(nalezeni) > 1:
                ids = ", ".join(f"`{b.strava_id}`" for b in nalezeni)
                await ctx.send(f"⚠️ Běžců se jménem **{identifikator}** je více! Zadej místo jména jeho unikátní Strava ID: {ids}")
                return
            cilovy_bezec = nalezeni[0]

    # Samotný převod času a uložení přes metodu ve třídě RunnerProfile
    try:
        je_to_rekord = cilovy_bezec.update_pb(trat, cas)
        if je_to_rekord:
            uloz_bezce()
            await ctx.send(f"🎉 NOVÝ REKORD ({trat.lower()})! **{cilovy_bezec.name}** (Strava ID: `{cilovy_bezec.strava_id}`) má nové PB: **{cas}**!")
        else:
            await ctx.send(f"⏱️ Čas **{cas}** je pomalejší než dosavadní rekord běžce **{cilovy_bezec.name}** na {trat.lower()}.")
    except ValueError as chyba:
        await ctx.send(f"❌ Chyba: {chyba}")


@pb.command(name="remove")
async def pb_remove(ctx, trat: str = None, identifikator: str = None):

    if trat is None:
        await ctx.send("❌ Zadej trať! Použij `!pb remove <5k|10k|21k>` nebo `!pb remove <5k|10k|21k> <jmeno_nebo_id>`.")
        return

    # 1. Varianta: Bez identifikátoru (!pb remove 5k) -> mažeme rekord autorovi zprávy
    if identifikator is None:
        cilovy_bezec = None
        for b in bezci:
            if b.discord_id == ctx.author.id:
                cilovy_bezec = b
                break

        if cilovy_bezec is None:
            await ctx.send("❌ Nemáš ještě vytvořený profil! Použij nejdříve `!profil add <strava_id>`.")
            return

    # 2. Varianta: S identifikátorem (!pb remove 5k Jakub nebo !pb remove 5k 4846)
    else:
        cilovy_bezec = None

        # Nejdřív hledáme přesnou shodu podle unikátního Strava ID
        for b in bezci:
            if b.strava_id == identifikator:
                cilovy_bezec = b
                break

        # Pokud se to neshoduje se Strava ID, hledáme podle jména
        if cilovy_bezec is None:
            nalezeni = [b for b in bezci if b.name.lower() == identifikator.lower()]

            if len(nalezeni) == 0:
                await ctx.send(f"❌ Běžce se jménem ani Strava ID **{identifikator}** jsem v seznamu nenašel.")
                return
            elif len(nalezeni) > 1:
                ids = ", ".join(f"`{b.strava_id}`" for b in nalezeni)
                await ctx.send(f"⚠️ Běžců se jménem **{identifikator}** je více! Zadej místo jména jeho unikátní Strava ID: {ids}")
                return
            cilovy_bezec = nalezeni[0]

    # Samotné smazání rekordu přes metodu ve třídě RunnerProfile
    try:
        byl_smazan = cilovy_bezec.remove_pb(trat)
        if byl_smazan:
            uloz_bezce()
            await ctx.send(f"🗑️ Rekord na **{trat.lower()}** běžce **{cilovy_bezec.name}** (Strava ID: `{cilovy_bezec.strava_id}`) byl smazán.")
        else:
            await ctx.send(f"ℹ️ Běžec **{cilovy_bezec.name}** nemá na trati **{trat.lower()}** žádný uložený rekord.")
    except ValueError as chyba:
        await ctx.send(f"❌ Chyba: {chyba}")

@bot.command()
async def behani(ctx, *, mesto: str = "Praha"):

    try:
        # 1. Získání GPS souřadnic města přes Open-Meteo Geocoding API
        geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={mesto}&count=1&language=cs&format=json"
        geo_odpoved = requests.get(geo_url, timeout=5).json()

        if "results" not in geo_odpoved or len(geo_odpoved["results"]) == 0:
            await ctx.send(f"❌ Město **{mesto}** jsem na mapě nenašel. Zkus napsat název bez překlepů.")
            return

        lokace = geo_odpoved["results"][0]
        lat = lokace["latitude"]
        lon = lokace["longitude"]
        nazev_mesta = lokace["name"]

        # 2. Stažení aktuálního počasí pro dané souřadnice
        weather_url = (
            f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
            f"&current=temperature_2m,apparent_temperature,precipitation,wind_speed_10m"
        )
        pocasi_data = requests.get(weather_url, timeout=5).json()
        aktualne = pocasi_data["current"]

        teplota = aktualne["temperature_2m"]
        pocitova = aktualne["apparent_temperature"]
        srazky = aktualne["precipitation"]
        vitr = aktualne["wind_speed_10m"]

        # 3. Vyhodnocení doporučení na běh podle pocitové teploty a podmínek
        if pocitova < -5:
            obleceni = "Kamo, je tam fakt kosa.. radši na to ser a dej si doma čajdu. Jeden zameškaný trénink tě nezabije.. běh v takovym mrazu ale může..."
        elif pocitova < 0:
            obleceni = "Brrr, mrzne! Vezmi si termoprádlo, čepici, rukavice a pozor na náledí ať si nerozbiješ hubu."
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

        if srazky > 0:
            obleceni += f"\n Chčije a chčije.. ({srazky} mm) tak bacha ať nešlápneš do louže."
        if vitr > 25:
            obleceni += f"\n Venku je to slušný fičák ({vitr} km/h), bacha ať tě to neodfoukne."

        # 4. Sestavení zprávy na Discord
        zprava = (
            f"🏃‍♂️ **Běžecká předpověď pro: {nazev_mesta}**\n"
            f"• Teplota: **{teplota} °C** (pocitově **{pocitova} °C**)\n"
            f"• Vítr: **{vitr} km/h** | Srážky: **{srazky} mm**\n\n"
            f"**Doporučení:**\n{obleceni}"
        )
        await ctx.send(zprava)

    except requests.RequestException:
        await ctx.send("❌ Nepodařilo se spojit se serverem s počasím. Zkus to za chvíli znovu.")

@bot.command()
async def zebricek(ctx, trat: str = None):

    if trat is None:
        await ctx.send("❌ Zadej trať! Použij `!zebricek 5k`, `!zebricek 10k` nebo `!zebricek 21k`.")
        return

    trat = trat.lower()

    # 1. Vybereme jen běžce, kteří mají na dané trati rekord, a uložíme si dvojici (čas_v_sekundách, běžec)
    zavodnici = []

    if trat == "5k":
        for b in bezci:
            if b.pb_5k is not None:
                zavodnici.append((b.pb_5k, b))
    elif trat == "10k":
        for b in bezci:
            if b.pb_10k is not None:
                zavodnici.append((b.pb_10k, b))
    elif trat == "21k":
        for b in bezci:
            if b.pb_21k is not None:
                zavodnici.append((b.pb_21k, b))
    else:
        await ctx.send("❌ Neznámá trať! Povolené jsou pouze: `5k`, `10k`, `21k`.")
        return

    # 2. Kontrola, jestli má vůbec někdo zapsaný čas
    if len(zavodnici) == 0:
        await ctx.send(f"ℹ️ Na trati **{trat}** zatím nemá nikdo zapsaný žádný rekord.")
        return

    # 3. Seřazení podle času v sekundách (od nejmenšího čísla = nejrychlejšího běžce)
    zavodnici.sort(key=lambda polozka: polozka[0])

    # 4. Sestavení zprávy se stupni vítězů
    medaile = ["🥇", "🥈", "🥉","🥔","5️⃣"]
    zprava = f"🏆 **Žebříček běžců — {trat.upper()}**\n\n"

    for index, (cas_sekundy, bezec) in enumerate(zavodnici):
        poradi = medaile[index] if index < 5 else f"**{index + 1}.**"
        formatovany_cas = RunnerProfile.format_seconds(cas_sekundy)
        zprava += f"{poradi} **{bezec.name}** (`{bezec.strava_id}`) — **{formatovany_cas}**\n"

    await ctx.send(zprava)

@bot.command(name="help")
async def napoveda(ctx):
    """Zobrazí přehled všech příkazů běžeckého bota."""
    embed = discord.Embed(
        title="🏃‍♂️ Nápověda — Běžecký Discord Bot",
        description="Přehled všech dostupných příkazů pro správu profilů, rekordů a počasí:",
        color=discord.Color.green()
    )

    embed.add_field(
        name="👤 Správa profilů",
        value=(
            "`!profil` — zobrazí tvůj profil a osobní rekordy\n"
            "`!profil <jmeno | strava_id>` — zobrazí profil konkrétního běžce\n"
            "`!profily` — vypíše seznam všech registrovaných běžců\n"
            "`!profil add <strava_id>` — vytvoří tvůj vlastní profil\n"
            "`!profil add <jmeno> <strava_id>` — přidá dalšího běžce\n"
            "`!profil remove [jmeno | strava_id]` — smaže profil (vyžaduje potvrzení `ano`/`ne`)"
        ),
        inline=False
    )

    embed.add_field(
        name="⏱️ Osobní rekordy (PB) — tratě `5k`, `10k`, `21k`",
        value=(
            "`!pb add <trat> <cas>` — zapíše nový rekord tobě (formát `MM:SS` nebo `HH:MM:SS`)\n"
            "`!pb add <trat> <jmeno | strava_id> <cas>` — zapíše rekord jinému běžci\n"
            "`!pb remove <trat> [jmeno | strava_id]` — smaže uložený rekord na dané trati"
        ),
        inline=False
    )

    embed.add_field(
        name="🏆 Žebříčky & Počasí",
        value=(
            "`!zebricek <5k | 10k | 21k>` — zobrazí pořadí nejrychlejších běžců na trati\n"
            "`!behani [mesto]` — zjistí aktuální počasí (výchozí Praha) a doporučí oblečení"
        ),
        inline=False
    )

    embed.set_footer(text="Tip: Pokud mají dva běžci stejné jméno, použij místo jména jejich unikátní Strava ID.")
    await ctx.send(embed=embed)

# Spuštění bota a blokování terminálu do kterého nepujde psat - funguje to jako nekonecna smyčka která drží ten program 24/7 dokud ho nevypnu pomocí CTRL+C
if __name__ == "__main__":
    bot.run(TOKEN)


