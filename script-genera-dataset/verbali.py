"""Genera i verbali dimostrativi delle ultime sei assemblee bimestrali."""

import argparse
import csv
import json
from datetime import date, datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from zoneinfo import ZoneInfo

DATI = Path(__file__).resolve().parents[1] / "data"

# Ogni mese di convocazione ha un argomento ricorrente e una delibera di esempio.
SEDUTE = (
    ("Comunicazioni ai soci", "I soci chiedono un calendario unico delle comunicazioni.",
     "Pubblicare le date delle assemblee nell’area personale."),
    ("Lettura delle bollette", "Si esaminano le domande sulle voci della bolletta e sul calcolo dei rimborsi Buby.",
     "Preparare un esempio commentato di bolletta trimestrale."),
    ("Energia condivisa", "I soci discutono come leggere i kWh condivisi nel rendiconto.",
     "Aggiungere una spiegazione del calcolo al prossimo rendiconto."),
    ("Segnalazioni dei soci", "Si discutono le difficoltà nel descrivere una lettura mancante.",
     "Indicare nel modulo come specificare il periodo interessato."),
    ("Recapiti di registrazione", "Alcuni soci chiedono come aggiornare email e telefono.",
     "Inviare le istruzioni per verificare i recapiti del proprio profilo."),
    ("Consultazione dei verbali", "Si esamina la richiesta di consultare le decisioni delle sedute precedenti.",
     "Rendere i verbali consultabili in ordine di data nell’area soci."),
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--al", type=date.fromisoformat, default=datetime.now(ZoneInfo("Europe/Rome")).date(),
                        help="data di riferimento inclusa (AAAA-MM-GG)")
    riferimento = parser.parse_args().al
    sedute = [date(anno, mese, 15) for anno in (riferimento.year - 1, riferimento.year)
              for mese in range(1, 12, 2)]
    ultime = [seduta for seduta in sedute if seduta <= riferimento][-6:]

    with TemporaryDirectory(dir=DATI) as cartella:
        percorso = Path(cartella) / "verbali-assemblee.csv"
        with percorso.open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(("id_verbale", "verbale"))
            for seduta in ultime:
                argomento, discussione, delibera = SEDUTE[(seduta.month - 1) // 2]
                verbale = {"data": seduta.isoformat(), "titolo": argomento,
                           "ordine_del_giorno": [argomento], "discussione": discussione,
                           "delibere": [delibera]}
                writer.writerow((f"VER-DEMO-{seduta.isoformat()}", json.dumps(verbale, ensure_ascii=False)))
        percorso.replace(DATI / percorso.name)
    print(f"Generati sei verbali dal {ultime[0]} al {ultime[-1]}")


if __name__ == "__main__":
    main()
