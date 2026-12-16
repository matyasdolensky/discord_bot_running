# Běžecký Discord Bot

Discord bot napsany v Pythonu pro spravu bezeckych profilu, sledovani osobnich rekordu (5 km, 10 km, pulmaraton), generovani zebricku a zjisteni aktualniho bezeckeho pocasi.

# Co bot umí
* Sprava profilu: Vytvareni a mazani profilu bezcu (s potvrzenim ano / ne pred smazanim) provazanych se Strava ID.
* Osobni rekordy (PB): Zapis a mazani rekordu na tratich 5k, 10k a 21k s automatickym prevodem casu (MM:SS nebo HH:MM:SS) a kontrolou, zda jde skutecne o novy rekord.
* Trvale ukladani dat: Automaticke ukladani do souboru bezci.json, takze data zustavaji zachovana i po vypnuti nebo restartu bota.
* Zebricky: Automaticke serazeni bezcu od nejrychlejsiho podle jednotlivych trati.
* Bezecka predpoved pocasi: Napojeni na verejne REST API Open-Meteo pro zjisteni teploty, pocitove teploty, vetru a srazek v libovolnem meste vcetne doporuceni obleceni.

---

# Struktura 
* main.py - hlavni soubor bota, obsluha prikazu na Discordu, prace se souborem bezci.json a volani pocasi z API.
* models.py - datovy model (RunnerProfile), prevody casu, validace rekordu a prevod do JSON formatu.
* test_models.py - zakladni jednotkove testy datoveho modelu pomoci assert.
* bezci.json - lokalni databaze profilu a rekordu (vytvori se automaticky pri prvnim ulozeni).
* requirements.txt - seznam externich knihoven, ktere je nutne nainstalovat.
* .env - konfiguracni soubor s tajnym discord tokenem (vytvari se rucne, nenahrava se na GitHub).

---

# Prostredi a pozadavky
* Projekt byl vyvijen a testovan na operacnim systemu Windows 11 s verzi Python 3.14.8 (mel by ale fungovat na libovolnem Pythonu 3.10 a novejsim).
* Pouzite hlavni knihovny (presne verze jsou v requirements.txt):
    * discord.py - komunikace s discord API
    * python-dotenv - nacitani tajneho tokenu ze souboru .env
    * requests - stahovani dat o pocasi z Open-Meteo API

---

# Prehled prikazu na Discordu
!help - Zobrazi prehled vsech dostupnych prikazu primo na Discordu.
!profil - Zobrazi tvuj vlastni profil a osobni rekordy.
!profil  - Zobrazi profil konkretniho bezce.
!profily - Vypise seznam vsech registrovanych bezcu.
!profil add <strava_id> - Vytvori tvuj vlastni profil (pod tvym Discord jmenem).
!profil add  <strava_id> - Prida dalsiho bezce do seznamu.
!profil remove [jmeno nebo strava_id] - Odstrani profil (vyzaduje potvrzeni ano / ne).
!pb add   - Zapise tvuj novy osobni rekord (5k, 10k nebo 21k, napr. !pb add 5k 21:30).
!pb add    - Zapise osobni rekord jinemu bezci.
!pb remove  [jmeno nebo strava_id] - Smaze ulozeny rekord na zvolene trati.
!zebricek <5k | 10k | 21k> - Zobrazi zebricek nejrychlejsich bezcu na dane trati.
!behani [mesto] - Zjisti aktualni pocasi (vychozi Praha) a doporuci obleceni na beh.

--- 

# Postup instalace a spusteni od nuly

# 1. Cast: Vytvoreni bota na Discordu a ziskani tokenu
* Aby mohl program komunikovat s Discordem, musis si nejprve na strankach Discordu zaregistrovat vlastniho bota a ziskat k nemu pristupovy klic (Token).

1. Zalození applikace:
* Otevri v prohlizeci https://discord.com/developers/applications a prihlas se svym beznym discord uctem.
* Vpravo nahore klikni na modre tlacitko New Application.
* Zadej nazev (napr. Bezecky Bot), zaskrtni souhlas s podminkami a klikni na Create.

2. Ziskani tajneho Tokenu a zapnuti prav pro cteni zprav:
* V levem menu klikni na zalozku Bot.
* V casti Token klikni na Reset Token (a potvrd Yes, do it!).
* Objevi se dlouhy retezec znaku - klikni na Copy a uloz si ho treba do Poznamkoveho bloku. **Nikomu tento token neposilej**.
* Sjed na stejne strance nize do sekce Privileged Gateway Intents.
* Zapni prepinac **Message Content Intent**. Bez tohoto opravneni bot nemuze cist zpravy a nebudou mu fungovat prikazy zacinajici vykricnikem.
* Dole na strance klikni na tlacitko save changes.

2. Pozvani bota na tvuj discord server:
* V levem menu klikni na OAuth2 a vyber URL Generator.
* V horni tabulce Scopes zaskrtni policko bot.
* Nize se objevi nova tabulka Bot Permissions - v ni zaskrtni tato 3 opravneni:
    * Send Messages
    * Embed Links
    * Read Message History
* Sjed uplne dolu, zkopiruj vygenerovany odkaz a vloz ho do noveho okna prohlizece.
* Vyber discord server, kam chces bota pridat, klikni na pokracovat a autorizovat. Bot se nyni objevi v seznamu clenu na tvem serveru. Zatim bude offline

# 2. Cast: Stazeni projektu
* Ujisti se, ze mas nainstalovany python (pri instalaci na windows nezapomen zaskrtnout add python to path).
* Stahni si tento projekt z githubu:
* Pres git: Otevri PowerShell a zadej:
    * git clone https://github.com/matyasdolensky/discord_bot_running
    * cd discord_bot_running
* Bez Gitu: Na GitHubu klikni na tlacitko Code -> Download ZIP, rozbal archiv do libovolne slozky a otevri ji (napr. ve VS Code).

# 3. Cast: Virtualni prostredi a instalace knihoven
1. Otevri terminal primo ve slozce discord_bot_running (ve VS Code horni menu Terminal -> New Terminal).
2. vytvor virtualni prostředi ktere vytvori izolovanou slozku jen pro tento projekt, aby se jeho knihovny nepletly s ostatnimi programy v pocitaci. Zadej postupne tyto dva prikazy:
    * python -m venv venv
    * .\venv\Scripts\activate
(Poznamka: Pokud PowerShell vypise cervenou chybu o zakazanem spousteni skriptu, spust nejdrive prikaz: 
    Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned 
pote znovu .\venv\Scripts\activate. Po uspesne aktivaci se na zacatku radku v terminalu objevi (venv).)
2. Nainstaluj vsechny knihovny uvedene v requirements.txt:
    * python -m pip install -r requirements.txt

# Cast 4: Vlozeni tokenu a spusteni bota
1. Vytvoreni souboru .env:
* V hlavni slozce projektu (hned vedle souboru main.py) vytvor novy soubor s presnym nazvem .env (zacina teckou, nema zadnou dalsi priponu jako .txt).
* Otevri ho a vloz do nej nasledujici radek (misto textu za rovnikem vloz svuj zkopirovany token z Casti 1):
    * DISCORD_TOKEN=sem_vloz_svuj_tajny_token
* Soubor uloz.
2. Spusteni bota:
* V terminalu (se stale aktivnim (venv)) spust hlavni soubor:
    * python main.py
* Pokud je vse nastaveno spravne, v terminalu se vypise hlaska o uspesnem prihlaseni a bot na tvem Discord serveru zezelena (je online).
* Bota kdykoli vypnes stisknutim Ctrl + C v terminalu.

# Spusteni testu
* Projekt obsahuje zakladni jednotkove testy v souboru test_models.py, ktere overuji prevody casu, zapisovani rekordu i ukladani do JSONu. Spustis je prikazem:
    * python test_models.py
* Pokud vse funguje spravne, vypise se hlaska, ze vsechny testy probehly uspesne.