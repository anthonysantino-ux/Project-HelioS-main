"""Genera segnalazioni dimostrative a partire dall'anagrafica locale dei soci."""

import csv
import json
import random
from pathlib import Path
from tempfile import TemporaryDirectory

DATI = Path(__file__).resolve().parents[1] / "data"
ESEMPI = (
    ("bollette", "Copia della bolletta", "Potete inviarmi una copia della mia ultima bolletta trimestrale?"),
    ("bollette", "Pagamento ancora aperto", "Ho pagato con bonifico ma la bolletta risulta ancora da pagare."),
    ("bollette", "Rimborso Buby", "Vorrei capire come avete calcolato il mio rimborso Buby."),
    ("bollette", "Periodo fatturato", "Quali mesi comprende il totale che vedo nell’ultima bolletta?"),
    ("bollette", "Quota fissa", "Vorrei il dettaglio delle quote fisse addebitate nel trimestre."),
    ("consumi", "Lettura mancante", "Nel grafico dei miei consumi manca la lettura di ieri."),
    ("consumi", "Picco di prelievo", "Vedo un picco di notte mentre i locali erano chiusi. Potete verificare?"),
    ("consumi", "Confronto con il contatore", "Il totale mensile è diverso da quello che ho letto sul contatore."),
    ("consumi", "Cambio contatore", "Mi hanno sostituito il contatore. Devo comunicarvi la lettura finale?"),
    ("rendiconti", "Quota condivisa", "Come viene calcolata la percentuale di energia condivisa che vedo nel riepilogo?"),
    ("rendiconti", "Beneficio mensile", "Dove trovo il dettaglio del beneficio stimato per il mese scorso?"),
    ("rendiconti", "Rendiconto mancante", "Nella mia area personale vedo i consumi ma manca il rendiconto dello stesso mese."),
    ("rendiconti", "Energia condivisa a zero", "Il mio ultimo rendiconto indica zero kWh condivisi. Potete controllare?"),
    ("anagrafica", "Cambio di telefono", "Vorrei aggiornare il recapito telefonico associato alla mia iscrizione."),
    ("anagrafica", "Modifica email", "Come posso cambiare la casella email su cui ricevo le comunicazioni?"),
    ("anagrafica", "Correzione del nome", "Ho trovato un refuso nel nome del mio profilo. Come posso correggerlo?"),
    ("anagrafica", "Verifica del POD", "Potete verificare quale POD è associato alla mia utenza?"),
    ("area_personale", "Grafico vuoto", "Quando seleziono il mese scorso il grafico resta vuoto."),
    ("area_personale", "Download interrotto", "Il download della bolletta si interrompe prima di completarsi."),
    ("area_personale", "Selettore del mese", "Dal telefono non riesco a selezionare aprile nel riepilogo."),
)


def main():
    with (DATI / "anagrafica-soci.csv").open(encoding="utf-8", newline="") as file:
        soci = sorted({riga["id_socio"] for riga in csv.DictReader(file)})
    estratti = random.Random(42).sample(soci, len(ESEMPI))
    with TemporaryDirectory(dir=DATI) as directory:
        percorso = Path(directory) / "segnalazioni-soci.csv"
        with percorso.open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(("id", "id_socio", "segnalazione"))
            for numero, (socio, esempio) in enumerate(zip(estratti, ESEMPI, strict=True), start=1):
                categoria, oggetto, descrizione = esempio
                form = {"categoria": categoria, "oggetto": oggetto, "descrizione": descrizione}
                writer.writerow((f"SEG-DEMO-{numero:03d}", socio, json.dumps(form, ensure_ascii=False)))
        percorso.replace(DATI / percorso.name)
    print(f"Generate {len(ESEMPI)} segnalazioni in data/{percorso.name}")


if __name__ == "__main__":
    main()
