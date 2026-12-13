"""Crea avvisi di manutenzione sintetici e la lista dei soci destinatari."""

import csv
import json
import random
from datetime import datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from zoneinfo import ZoneInfo

from openpyxl import load_workbook

DATI = Path(__file__).resolve().parents[1] / "data"
ROMA = ZoneInfo("Europe/Rome")


def main():
    libro = load_workbook(DATI / "Buby_Green_Dataset_Completo.xlsx", read_only=True, data_only=True)
    try:
        righe = libro["soci"].values
        colonne = next(righe)
        soci = [dict(zip(colonne, riga, strict=True)) for riga in righe]
    finally:
        libro.close()
    soci.sort(key=lambda s: s["id_socio"])
    estratti = random.Random(18).sample(soci, 5)
    with TemporaryDirectory(dir=DATI) as cartella:
        avvisi = Path(cartella) / "comunicazione-guasti.csv"
        with avvisi.open("w", newline="", encoding="utf-8") as file:
            messaggi = csv.writer(file)
            messaggi.writerow(("id_comunicazione", "comunicazione", "destinatari"))
            for numero, socio in enumerate([None, *estratti]):
                codice = f"COM-DEMO-{numero + 1:03d}"
                if socio is None:
                    inizio = datetime(2026, 11, 21, 0, tzinfo=ROMA)
                    tipo = "aggiornamento_piattaforma"
                    testo = ("Il 21/11/2026, dalle 00:00 alle 03:00, la piattaforma Buby Green "
                             "sarà indisponibile per un aggiornamento programmato.")
                    riceventi = soci
                else:
                    inizio = datetime(2026, 11, 22, 14, tzinfo=ROMA) + timedelta(days=numero * 2)
                    impianto = socio["id_impianto"]
                    tipo = "lavori_impianto"
                    testo = (f"Il {inizio:%d/%m/%Y}, dalle 14:00 alle 17:00, i servizi Buby Green "
                             f"relativi al tuo impianto {impianto} saranno sospesi per lavori programmati.")
                    riceventi = [socio]
                documento = {"mittente": "Buby Green", "tipo": tipo, "testo": testo,
                             "inviata_il": "2026-11-18T09:00:00+01:00",
                             "inizio": inizio.isoformat(), "fine": (inizio + timedelta(hours=3)).isoformat()}
                if socio is not None:
                    documento["id_impianto"] = socio["id_impianto"]
                messaggi.writerow((codice, json.dumps(documento, ensure_ascii=False),
                                   json.dumps([r["id_socio"] for r in riceventi])))
        avvisi.replace(DATI / avvisi.name)
    print(f"Create una comunicazione per {len(soci)} soci e {len(estratti)} individuali")


if __name__ == "__main__":
    main()
