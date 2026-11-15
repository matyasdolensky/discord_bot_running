#Import knihoven a nástrojů které jsou poitřeba pro komunikaci s discordem
import os
import discord
from discord.ext import commands
from dotenv import load_dotenv

# Načte token discord bota z .env
load_dotenv() #funkce která otevírá soubory .env
TOKEN = os.getenv("DISCORD_TOKEN") #vytáhne ten token a nahraje ho do proměnné TOKEN v tomhle souboru main.py

# Nastavení oprávnění bota (aby viděl obsah zpráv)
opravneni = discord.Intents.default() #ze třídy discord.Intents se vytvoří promenna opravneni (klido muzem prejmenovat na jinou, ale musime to zmenit i ve zbytku kodu)
opravneni.message_content = True #timhle povolujeme aby discord bot cetl zpravy na discordu aby mohl prave cist potom prikazy (defaultne je pro bota cteni zprav vyple)

# Volání bota polocí prefixu '!'
bot = commands.Bot(command_prefix="!", intents=opravneni)

@bot.event #takzvaný dekorator ktery rika knihovne ze se stane nejaka udalost (event) tak aby spustil tuto funkci
async def on_ready(): #fuknce se musi jmenovat on_ready protoze tak se jmenuje v knihovne pro discord a fuknce se spousti v moment kdy se bot uspesne pripoji na discord
    print(f"Bot je úspěšně přihlášen jako {bot.user}")
    await ctx.send("✅️ Jsem zpátky on-line!")

@bot.command() #dekodator ktery udava nejaky command. ze pokud napiseme ! a jmeno toho commandu tak se spusti
async def ping(ctx): #definovani jmena commandu..  ted pokud napiseme !ping tak se spusti tento prikaz
    await ctx.send("Pong! Běžecký bot je připraven.")

@bot.command()
async def mamjitbehat(ctx):
    await ctx.send("Rozhodne! Better short run than no run kamarade! ")
  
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




# Spuštění bota a blokování terminálu do kterého nepujde psat - funguje to jako nekonecna smyčka která drží ten program 24/7 dokud ho nevypnu pomocí CTRL+C
if __name__ == "__main__":
    bot.run(TOKEN)