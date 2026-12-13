"""Dati iniziali, profili giornalieri e piccoli strumenti condivisi."""

import json
from datetime import date, datetime, timedelta, timezone
from functools import lru_cache
from math import cos, exp, pi, sin
from pathlib import Path
from random import Random
from time import sleep
from zoneinfo import ZoneInfo

from astral import Observer
from astral.sun import sun
from openpyxl import load_workbook

from invio import invia_misure


RADICE = Path(__file__).parent
ROMA = ZoneInfo("Europe/Rome")
COORDINATE = {
    "Torino": (45.07, 7.69),
    "Asti": (44.90, 8.21),
    "Cuneo": (44.39, 7.55),
    "Alessandria": (44.91, 8.62),
}


def leggi_json(percorso):
    return json.loads(percorso.read_text(encoding="utf-8"))


def scrivi_json(percorso, dati):
    # Prima scriviamo un file temporaneo, poi sostituiamo quello precedente.
    temporaneo = percorso.with_suffix(".tmp")
    temporaneo.write_text(json.dumps(dati, indent=2), encoding="utf-8")
    temporaneo.replace(percorso)


def carica_dati(percorso="/data/Buby_Green_Dataset_Completo.xlsx"):
    config = leggi_json(RADICE / "config.json")
    libro = load_workbook(percorso, read_only=True, data_only=True)
    tabelle = {}
    for nome in ("impianti", "soci"):
        righe = libro[nome].values
        colonne = next(righe)
        tabelle[nome] = [dict(zip(colonne, riga)) for riga in righe if riga[0]]
    libro.close()
    return config, tabelle["impianti"], tabelle["soci"]


def timestamp(istante):
    return istante.isoformat(timespec="seconds").replace("+00:00", "Z")


def inizio_quarto_corrente(passo_secondi):
    # Arrotondiamo per difetto al multiplo del passo: gli intervalli restano allineati all'orologio (:00, :15, :30, :45 UTC).
    adesso = datetime.now(timezone.utc)
    return datetime.fromtimestamp(int(adesso.timestamp()) // passo_secondi * passo_secondi, timezone.utc)


def prepara_stato(nome, config):
    cartella = Path("/stato") / nome
    cartella.mkdir(parents=True, exist_ok=True)
    seme = Path("/storico") / f"stato-{nome}.json"
    if (cartella / "stato.json").exists():
        stato = leggi_json(cartella / "stato.json")
    elif seme.exists():
        # Lo storico può terminare in un momento qualsiasi: il simulatore riparte da lì.
        stato = leggi_json(seme)
    else:
        stato = {"fine": timestamp(inizio_quarto_corrente(config["passo_secondi"])), "contatori": {}}
    return cartella, stato


def prossimo_intervallo(stato, config):
    inizio = datetime.fromisoformat(stato["fine"].replace("Z", "+00:00"))
    return inizio, inizio + timedelta(seconds=config["passo_secondi"])


def attendi_fino_a(istante):
    # Un intervallo si pubblica solo quando è davvero concluso. Se il simulatore è rimasto
    # indietro (es. dopo l'importazione dello storico) questa funzione ritorna subito
    # e recupera gli intervalli mancanti.
    while True:
        attesa = (istante - datetime.now(timezone.utc)).total_seconds()
        if attesa <= 0:
            return
        sleep(attesa)


def salva_misure(cartella, stato, fine, messaggi):
    invia_misure(cartella.name, messaggi)
    stato["fine"] = timestamp(fine)
    scrivi_json(cartella / "stato.json", stato)
    print(f"{timestamp(fine)}: pubblicate {len(messaggi)} misure {cartella.name} su Kafka", flush=True)


def campioni(inizio, fine):
    # Stimiamo l'energia con la potenza al centro di ogni minuto.
    istante = inizio
    while istante < fine:
        durata = min(60, (fine - istante).total_seconds())
        yield istante + timedelta(seconds=durata / 2), durata / 3600
        istante += timedelta(seconds=durata)


@lru_cache(maxsize=32)
def giornata(provincia, data):
    latitudine, longitudine = COORDINATE[provincia]
    orari = sun(Observer(latitudine, longitudine), date=data, tzinfo=ROMA)
    # Lo stesso luogo e giorno devono avere lo stesso meteo nei due container.
    meteo = Random(f"{provincia}-{data}").uniform(0.45, 1.0)
    return orari["sunrise"], orari["sunset"], meteo


def potenza_fv(istante, kwp, provincia, rendimento=0.8, limite_kw=None):
    if kwp == 0:
        return 0.0
    locale = istante.astimezone(ROMA)
    alba, tramonto, meteo = giornata(provincia, locale.date())
    if not alba < locale < tramonto:
        return 0.0

    frazione = (locale - alba).total_seconds() / (tramonto - alba).total_seconds()
    curva = sin(pi * frazione) ** 1.4
    stagione = 0.75 + 0.25 * cos(2 * pi * (locale.timetuple().tm_yday - 172) / 365)
    # kWp × 1000 dà watt; rendimento, meteo e stagione riducono la produzione.
    watt = kwp * 1000 * rendimento * curva * stagione * meteo
    limite_w = (limite_kw if limite_kw is not None else kwp) * 1000
    return min(watt, limite_w)


def potenza_impianto(istante, impianto, config):
    numero = config["inverter_per_impianto"][impianto["id_impianto"]]
    return potenza_fv(
        istante, impianto["potenza_kwp"], impianto["provincia"],
        impianto["performance_ratio"], limite_kw=numero * 100,
    )


# Festività nazionali fisse (mese, giorno); a queste si aggiunge Pasquetta.
FESTIVI_FISSI = ((1, 1), (1, 6), (4, 25), (5, 1), (6, 2), (8, 15), (11, 1), (12, 8), (12, 25), (12, 26))


def pasqua(anno):
    # Algoritmo gregoriano anonimo (Meeus/Jones/Butcher).
    a = anno % 19
    b, c = divmod(anno, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    mese, giorno = divmod(h + l - 7 * m + 114, 31)
    return date(anno, mese, giorno + 1)


@lru_cache(maxsize=16)
def festivi(anno):
    return frozenset({date(anno, m, g) for m, g in FESTIVI_FISSI} | {pasqua(anno) + timedelta(days=1)})


def festivo(giorno):
    # Domenica o festività nazionale.
    return giorno.weekday() == 6 or giorno in festivi(giorno.year)


def campana(ora, centro, larghezza):
    return exp(-((ora - centro) / larghezza) ** 2)


def gradino(ora, inizio, fine, ripidita=3.0):
    # Vale circa 1 tra inizio e fine, con salita e discesa morbide (orario di lavoro).
    return 1 / (1 + exp(-ripidita * (ora - inizio))) / (1 + exp(-ripidita * (fine - ora)))


def stagione_consumo(giorno_anno, ampiezza):
    # Massimo a metà gennaio (riscaldamento, luce), minimo a metà luglio.
    return 1 + ampiezza * cos(2 * pi * (giorno_anno - 15) / 365)


@lru_cache(maxsize=8192)
def quota_consumo(istante, tipologia):
    # Frazione della potenza contrattuale assorbita; i profili seguono l'ora italiana.
    locale = istante.astimezone(ROMA)
    ora = locale.hour + locale.minute / 60 + locale.second / 3600
    giorno = locale.date()
    doy = locale.timetuple().tm_yday
    estate = locale.month in (6, 7, 8)

    if tipologia == "famiglia":
        if giorno.weekday() >= 5 or festivo(giorno):
            # Weekend e festivi: si è a casa, con picco serale.
            quota = 0.06 + 0.12 * campana(ora, 9, 1.5) + 0.15 * campana(ora, 13, 1.2) + 0.33 * campana(ora, 20, 2)
        else:
            # Feriali: colazione prima di uscire, cena la sera.
            quota = 0.06 + 0.15 * campana(ora, 7.25, 1) + 0.06 * campana(ora, 13, 1.2) + 0.35 * campana(ora, 20, 2)
        quota *= stagione_consumo(doy, 0.15)
        if estate:
            # Condizionatore nel pomeriggio.
            quota += 0.06 * campana(ora, 16, 2.5)
    elif tipologia == "impresa":
        base = 0.10  # frigoriferi, server, illuminazione di sicurezza
        lavoro = 0.45 * gradino(ora, 8, 18) - 0.12 * campana(ora, 13.5, 0.6)  # pausa pranzo
        if festivo(giorno):
            lavoro = 0
        elif giorno.weekday() == 5:
            lavoro = 0.45 * 0.5 * gradino(ora, 8, 13)
        if locale.month == 8 and 10 <= locale.day <= 24:
            lavoro *= 0.1  # ferie di agosto
        quota = (base + max(lavoro, 0)) * stagione_consumo(doy, 0.10)
        if estate:
            quota += 0.08 * gradino(ora, 8, 18) * (0 if festivo(giorno) else 1)
    elif tipologia == "ente":
        base = 0.08
        lavoro = 0.50 * gradino(ora, 7.5, 17) - 0.10 * campana(ora, 13, 0.6)
        if festivo(giorno) or giorno.weekday() == 5:
            lavoro = 0
        if locale.month == 8 or (locale.month == 12 and locale.day >= 24) or (locale.month == 1 and locale.day <= 6):
            lavoro *= 0.3  # chiusure estive e natalizie
        quota = (base + max(lavoro, 0)) * stagione_consumo(doy, 0.10)
    else:
        raise ValueError(f"Tipologia sconosciuta: {tipologia}")

    return quota


@lru_cache(maxsize=512)
def variazione_socio(codice):
    # Ogni socio consuma un po' più o meno degli altri e sposta le abitudini di qualche quarto d'ora.
    caso = Random(codice)
    return caso.uniform(0.8, 1.2), timedelta(minutes=15 * caso.randint(-2, 2))


@lru_cache(maxsize=4096)
def variazione_giorno(codice, giorno):
    # Ogni giorno è diverso dal precedente, ma lo stesso socio e giorno danno sempre lo stesso valore.
    return Random(f"{codice}-{giorno}").uniform(0.85, 1.15)


def potenza_consumo(istante, socio):
    fattore, spostamento = variazione_socio(socio["id_socio"])
    # Lo spostamento è un multiplo di 15 minuti: la cache di quota_consumo resta piccola.
    quota = quota_consumo(istante - spostamento, socio["tipologia"])
    giorno = istante.astimezone(ROMA).date()
    limite_w = socio["potenza_contrattuale_kw"] * 1000
    return min(limite_w, limite_w * quota * fattore * variazione_giorno(socio["id_socio"], giorno))
