# Dati dimostrativi di Buby Green

`script-genera-dataset` prepara il dataset della commessa a partire dall’Excel in `data/` e dalla configurazione dei generatori. Lo scenario comprende 120 soci, 4 impianti fotovoltaici e 20 inverter.

## Primo avvio

Dalla radice del repository, con `uv` installato, esegui questo comando. Per generare i file basta Python, senza avviare Docker.

```sh
uv run --python 3.12 --with tzdata --with-requirements modulo-ext-consumi-produzione/requirements.txt python script-genera-dataset/main.py
```

Apri la cartella `data/` per consultare i dieci CSV. Al secondo avvio lo script riusa gli archivi dello stesso scenario e rigenera i CSV.

| Dati | File in `data/` | Contenuto |
| --- | --- | --- |
| Soci | `anagrafica-soci.csv` | Nome, denominazione, email e telefono fittizi dei 120 soci. `id_socio` collega il profilo alle sue attività. |
| Dipendenti | `anagrafica-dipendenti.csv` | Nome, cognome, codice fiscale fittizio, residenza, email, telefono, ruolo e data di assunzione dei 12 dipendenti di Buby. `id_dipendente` ne identifica la scheda. |
| Produzione e scambi con la rete | `storico-misure.csv` | Misure di inverter e POD, una riga per intervallo di 15 minuti. La colonna `serie` vale `misure_inverter` per gli inverter e `misure_pod` per i contatori. Ogni inverter ha `inizio` e `fine` dell'intervallo, `potenza_ac_w`, `energia_ac_intervallo_wh` (energia prodotta nell'intervallo) ed `energia_ac_totale_wh` (contatore progressivo). |
| Consumi | `consumi-soci-mensili.csv` | Energia prelevata in kWh per socio, POD e mese. |
| Rendiconti CER | `rendiconti-buby-mensili.csv` | Prelievo, energia condivisa attribuita al socio e beneficio stimato, cioè il rimborso Buby al socio secondo lo statuto. Il beneficio usa la tariffa premio per fascia di potenza dell’impianto. |
| Bollette | `bollette-soci-trimestrali.csv` | 3 per socio, una per ciascun trimestre di calendario intero (Q1, Q2 e Q3 2026). Ogni bolletta riporta consumi misurati, prezzi del foglio `tariffe_mensili` e dettaglio dei 3 mesi, senza crediti. |
| Rimborsi | `rimborsi-soci-mensili.csv` | Un rimborso per socio e mese chiuso (12 mesi), pagato il 10 del mese successivo. Somma il beneficio stimato dei rendiconti; conguaglio a zero finché non arrivano i valori GSE. Lo script verifica la coerenza con le bollette. |
| Segnalazioni | `segnalazioni-soci.csv` | 20 richieste di soci diversi con categoria, oggetto e descrizione. |
| Assemblee | `verbali-assemblee.csv` | Verbali delle ultime 6 sedute bimestrali alla data di esecuzione. |
| Comunicazioni di manutenzione | `comunicazione-guasti.csv` | 1 avviso di Buby a tutti i soci e 5 individuali per lavori sull’impianto associato. |

Le misure coprono i 12 mesi che precedono il lancio dello script, fino al quarto d'ora corrente. Lo storico contiene letture ogni 15 minuti per tutto il periodo. Un secondo avvio riusa lo storico esistente: per aggiornarlo alla data di oggi, cancella `script-genera-dataset/output/`. In `script-genera-dataset/output/` trovi anche i due archivi SQL compressi, il manifesto con periodo e conteggi e gli stati iniziali per proseguire la simulazione. `anagrafiche.sql.gz` carica lo schema `anagrafica` (soci, dipendenti, cabine, configurazioni, impianti, inverter e POD). `storico.sql.gz` carica lo schema `misure` (letture di inverter e POD).

### Bollette trimestrali dei soci

Le bollette sono emesse dal fornitore del socio: contengono solo consumo, prezzo e quota fissa, senza crediti. Il consumo di ogni mese è la somma dei prelievi misurati di tutti i POD del socio (`consumi-soci-mensili.csv`). Il prezzo dell’energia e la quota fissa vengono dal foglio `tariffe_mensili` dell’Excel. Si emettono solo i trimestri di calendario i cui tre mesi sono interamente coperti dallo storico: i mesi parziali all’inizio e alla fine dello storico restano esclusi, perché una bolletta parziale sarebbe fuorviante. Il rimborso Buby, calcolato nei rendiconti CER secondo lo statuto, è separato dalla bolletta.

## Caricare il dataset e avviare HelioS

Comandi e ordine sono nella [guida di primo avvio](../PLEASE_ENTER_HUMAN/primo-avvio.html): [carica-dataset.py](../app-HelioS/postgres/carica-dataset.py) importa questi file in PostgreSQL, poi si avviano il worker e i [simulatori](../modulo-ext-consumi-produzione/README.md).
