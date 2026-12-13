"""Crea le bollette trimestrali dei soci dai consumi misurati e dai prezzi mensili dell'Excel.

Richiede che rendiconti.py abbia già creato data/consumi-soci-mensili.csv.
Le bollette non contengono crediti: il rimborso CER è un calcolo interno di Buby (rendiconti.py).
"""

import csv
import json
from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from zoneinfo import ZoneInfo

from openpyxl import load_workbook

RADICE = Path(__file__).resolve().parents[1]
DATI = RADICE / "data"
ARCHIVI = RADICE / "script-genera-dataset/output"
FUSO_ITALIA = ZoneInfo("Europe/Rome")
# I trimestri di calendario iniziano a gennaio, aprile, luglio e ottobre.
MESI_INIZIO_TRIMESTRE = (1, 4, 7, 10)
# La bolletta di un trimestre viene emessa il 15 del mese successivo al trimestre.
GIORNO_EMISSIONE = 15
# Gli importi hanno due decimali (centesimi di euro), i kWh tre.
CENTESIMO = Decimal("0.01")
MILLESIMO_KWH = Decimal("0.001")


def arrotonda(valore, passo):
    return valore.quantize(passo, rounding=ROUND_HALF_UP)


def mese(inizio, distanza):
    anno, indice = divmod(inizio.month - 1 + distanza, 12)
    return date(inizio.year + anno, indice + 1, 1)


def inizio_mese_italiano(primo_giorno):
    # Il mese inizia a mezzanotte del primo giorno, in ora italiana.
    return datetime(primo_giorno.year, primo_giorno.month, 1, tzinfo=FUSO_ITALIA)


def mesi_coperti_dallo_storico():
    # Un mese conta solo se tutto il suo intervallo cade dentro lo storico.
    # Un mese parziale darebbe una bolletta che non corrisponde a un periodo intero
    # di consumo: per questo i mesi all'inizio e alla fine dello storico restano esclusi.
    manifesto = json.loads((ARCHIVI / "manifesto.json").read_text())
    inizio_storico = datetime.fromisoformat(manifesto["inizio"])
    fine_storico = datetime.fromisoformat(manifesto["fine"])
    inizio_locale = inizio_storico.astimezone(FUSO_ITALIA)
    primo = date(inizio_locale.year, inizio_locale.month, 1)
    coperti = set()
    while inizio_mese_italiano(primo) < fine_storico:
        inizio = inizio_mese_italiano(primo)
        fine = inizio_mese_italiano(mese(primo, 1))
        if inizio >= inizio_storico and fine <= fine_storico:
            coperti.add(primo)
        primo = mese(primo, 1)
    return coperti


def trimestri_completi(mesi_coperti):
    # Un trimestre si emette solo se tutti e tre i suoi mesi sono coperti dallo storico.
    return sorted(primo for primo in mesi_coperti
                  if primo.month in MESI_INIZIO_TRIMESTRE
                  and all(mese(primo, i) in mesi_coperti for i in range(3)))


def leggi_consumi():
    # Somma i prelievi di tutti i POD di un socio, per mese: "YYYY-MM" -> socio -> kWh.
    consumi = {}
    with (DATI / "consumi-soci-mensili.csv").open(encoding="utf-8", newline="") as file:
        for riga in csv.DictReader(file):
            socio = consumi.setdefault(riga["id_socio"], {})
            socio[riga["mese"]] = socio.get(riga["mese"], Decimal("0")) + Decimal(riga["prelievo_kwh"])
    return consumi


def leggi_prezzi():
    # Per ogni mese: prezzo dell'energia in euro per kWh e quota fissa in euro.
    libro = load_workbook(DATI / "Buby_Green_Dataset_Completo.xlsx", read_only=True, data_only=True)
    try:
        valori = libro["tariffe_mensili"].values
        intestazione = next(valori)
        prezzi = {}
        for riga in valori:
            colonne = dict(zip(intestazione, riga, strict=True))
            prezzi[colonne["periodo"]] = (Decimal(str(colonne["prezzo_energia_eur_kwh"])),
                                          Decimal(str(colonne["quota_fissa_eur"])))
        return prezzi
    finally:
        libro.close()


def prezzo_del_mese(prezzi, primo_giorno):
    periodo = f"{primo_giorno:%Y-%m}"
    if periodo not in prezzi:
        raise ValueError(f"Il foglio tariffe_mensili non contiene il mese {periodo}")
    return prezzi[periodo]


def bolletta_trimestre(socio, primo, consumi, prezzi):
    mesi = []
    for distanza in range(3):
        mese_corrente = mese(primo, distanza)
        periodo = f"{mese_corrente:%Y-%m}"
        kwh = arrotonda(consumi.get(periodo, Decimal("0")), MILLESIMO_KWH)
        prezzo, quota = prezzo_del_mese(prezzi, mese_corrente)
        energia = arrotonda(kwh * prezzo, CENTESIMO)
        mesi.append({
            "periodo": periodo,
            "consumo_fatturato_kwh": kwh,
            "prezzo_energia_eur_kwh": prezzo,
            "importo_energia_eur": energia,
            "quota_fissa_eur": quota,
            "importo_totale_eur": energia + quota,
        })
    consumo = sum(m["consumo_fatturato_kwh"] for m in mesi)
    energia = sum(m["importo_energia_eur"] for m in mesi)
    quota = sum(m["quota_fissa_eur"] for m in mesi)
    return {
        "dal": primo.isoformat(),
        "fine_esclusa": mese(primo, 3).isoformat(),
        "valuta": "EUR",
        "data_emissione": mese(primo, 3).replace(day=GIORNO_EMISSIONE).isoformat(),
        "consumo_fatturato_kwh": float(consumo),
        "importo_energia_eur": float(energia),
        "quota_fissa_eur": float(quota),
        "importo_finale_eur": float(energia + quota),
        "mesi": [{chiave: float(valore) if isinstance(valore, Decimal) else valore
                  for chiave, valore in m.items()} for m in mesi],
    }


def main():
    trimestri = trimestri_completi(mesi_coperti_dallo_storico())
    consumi = leggi_consumi()
    prezzi = leggi_prezzi()
    soci = sorted(consumi)
    with TemporaryDirectory(dir=DATI) as tmp:
        percorso = Path(tmp) / "bollette-soci-trimestrali.csv"
        with percorso.open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["id", "id_socio", "bolletta"])
            for socio in soci:
                for primo in trimestri:
                    documento = bolletta_trimestre(socio, primo, consumi[socio], prezzi)
                    writer.writerow([f"BOL-{socio}-{primo:%Y-%m}", socio,
                                     json.dumps(documento, allow_nan=False)])
        percorso.replace(DATI / percorso.name)
    print(f"Create {len(soci) * len(trimestri)} bollette trimestrali "
          f"per {len(soci)} soci in {len(trimestri)} trimestri")


if __name__ == "__main__":
    main()
