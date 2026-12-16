from models import RunnerProfile


def test_vytvoreni_profilu():
    bezec = RunnerProfile(name="Matyáš", strava_id="12345", discord_id=987654321)
    assert bezec.name == "Matyáš", "Jméno běžce nesouhlasí"
    assert bezec.strava_id == "12345", "Strava ID nesouhlasí"
    assert bezec.pb_5k is None, "Nový profil musí mít prázdné PB"


def test_prevod_a_format_casu():
    assert RunnerProfile.prevod_na_sekundy("21:30") == 1290
    assert RunnerProfile.prevod_na_sekundy("1:38:05") == 5885
    assert RunnerProfile.format_seconds(1290) == "21:30"
    assert RunnerProfile.format_seconds(5885) == "1:38:05"
    assert RunnerProfile.format_seconds(None) == "Zatím žádný rekord"

    # Ověření, že neplatný čas vyhodí chybu ValueError
    try:
        RunnerProfile.prevod_na_sekundy("21:75")
        assert False, "Měla nastat chyba ValueError pro neplatné sekundy"
    except ValueError:
        pass


def test_update_pb():
    bezec = RunnerProfile(name="Matyáš", strava_id="12345", discord_id=None)

    # První zápis musí projít
    assert bezec.update_pb("5k", "22:00") is True
    assert bezec.pb_5k == 1320

    # Pomalejší čas se nesmí uložit
    assert bezec.update_pb("5k", "23:15") is False
    assert bezec.pb_5k == 1320

    # Rychlejší čas musí přepsat dosavadní rekord
    assert bezec.update_pb("5k", "20:50") is True
    assert bezec.pb_5k == 1250


def test_remove_pb():
    bezec = RunnerProfile(name="Matyáš", strava_id="12345", discord_id=None)

    # Smazání prázdného rekordu vrátí False
    assert bezec.remove_pb("10k") is False

    # Zápis a následné smazání vrátí True a nastaví None
    bezec.update_pb("10k", "44:10")
    assert bezec.remove_pb("10k") is True
    assert bezec.pb_10k is None


def test_json_serializace():
    bezec = RunnerProfile(name="Matyáš", strava_id="12345", discord_id=987654321)  
    bezec.update_pb("5k", "21:00")
    bezec.update_pb("21k", "1:47:00")

    slovnik = bezec.to_dict()
    obnoveny = RunnerProfile.from_dict(slovnik)

    assert obnoveny.name == "Matyáš"
    assert obnoveny.strava_id == "12345"
    assert obnoveny.discord_id == 987654321
    assert obnoveny.pb_5k == 1260
    assert obnoveny.pb_10k is None
    assert obnoveny.pb_21k == 6420



if __name__ == "__main__":
    test_vytvoreni_profilu()
    test_prevod_a_format_casu()
    test_update_pb()
    test_remove_pb()
    test_json_serializace()
    print("Všechny testy proběhly úspěšně!")
