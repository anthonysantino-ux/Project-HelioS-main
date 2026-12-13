# Statuto della CER Buby Green

Documento didattico del progetto HelioS. Riassume in forma di statuto le regole con cui la comunità energetica Buby Green gestisce soci, dati e incentivi. I valori numerici sono ipotesi di progetto, non dati ufficiali. [Come funziona una CER](cer.md)

## Art. 1 · Denominazione e forma

È costituita l’associazione **Buby Green – Comunità Energetica Rinnovabile**, con sede in Piemonte. L’associazione è un soggetto senza scopo di lucro.

## Art. 2 · Scopo

1. La CER ha lo scopo principale di offrire **benefici ambientali, economici e sociali** ai soci e al territorio. Non ha come scopo principale il profitto finanziario.
2. Per questo la CER:
   - promuove la produzione di energia da fonti rinnovabili e il suo consumo nelle stesse ore in cui viene prodotta;
   - incassa gli incentivi riconosciuti dal GSE sull’energia condivisa e li ridistribuisce secondo l’art. 7;
   - informa i soci sui consumi e su come spostarli nelle ore di produzione.

## Art. 3 · Soci

1. Possono aderire persone fisiche, piccole e medie imprese, enti locali, enti del terzo settore e associazioni. Ogni socio deve avere almeno un punto di prelievo (**POD**) collegato alla stessa **cabina primaria** degli impianti della comunità.
2. I soci si dividono in tre categorie:
   - **consumatori**, che prelevano energia dalla rete;
   - **produttori**, che mettono a disposizione un impianto;
   - **prosumer**, che producono e consumano.
3. Il socio **mantiene il proprio fornitore di energia** e continua a pagare la propria bolletta. L’adesione alla CER non modifica il contratto di fornitura.
4. L’adesione è volontaria e aperta. Il socio può recedere in qualsiasi momento con un preavviso di 30 giorni, senza penali. Il recesso ha effetto dal mese successivo.
5. All’adesione il socio indica i propri POD. La CER registra l’associazione tra POD e socio con la data di inizio e di fine validità.

## Art. 4 · Organi

| Organo | Composizione | Compiti principali |
| --- | --- | --- |
| Assemblea dei soci | Tutti i soci, un voto per socio | Approva bilancio, regolamento di ripartizione e modifiche allo statuto |
| Consiglio direttivo | Da 3 a 5 membri eletti dall’assemblea | Gestisce la comunità e nomina il referente |
| Presidente | Eletto dal consiglio | Rappresenta la CER |
| Revisore | Nominato dall’assemblea | Controlla conti e ripartizioni |

1. Il voto non dipende dai kWh consumati né dalla potenza degli impianti. I produttori non possono controllare da soli la comunità.
2. L’assemblea si riunisce almeno ogni due mesi. Il verbale di ogni seduta è pubblicato nel portale soci entro 15 giorni.

## Art. 5 · Referente e personale

1. Il **referente** rappresenta la CER verso il GSE: presenta le richieste di incentivo, riceve i pagamenti e trasmette i dati richiesti.
2. Il referente si avvale di personale dipendente con tre ruoli:

| Ruolo | Compiti |
| --- | --- |
| Impiegato | Gestisce le pratiche dei soci, risponde alle segnalazioni, pubblica avvisi e verbali |
| Commerciale | Cura le adesioni e i rapporti con nuovi soci e produttori |
| Finanziario | Controlla incassi dal GSE, rendiconti e rimborsi ai soci |

3. Ogni dipendente accede solo ai dati necessari al proprio ruolo (art. 9).

## Art. 6 · Energia condivisa

1. Per ogni ora l’**energia condivisa** è il minore tra l’energia immessa in rete dagli impianti della comunità e l’energia prelevata dai soci:

   ```
   condivisa(ora) = min(immessa(ora), prelevata(ora))
   ```

2. La CER calcola le misure ogni 15 minuti e le aggrega per ora. Le misure sono registrate in UTC. Giorni e mesi si contano in **ora italiana**.
3. I valori calcolati dalla CER sono una stima. Fanno fede i valori comunicati dal GSE.

## Art. 7 · Ripartizione del beneficio

1. Il **beneficio** è la somma della tariffa premio e del contributo di valorizzazione ARERA che il GSE paga alla CER sull’energia condivisa.
2. Il beneficio di ogni mese viene diviso così:

| Destinazione | Quota | Motivo |
| --- | --- | --- |
| Costi di gestione | 10 % | Piattaforma, personale, adempimenti verso il GSE |
| Fondo sociale | 5 % | Sostegno a famiglie in difficoltà e progetti locali |
| Fondo di riserva | 5 % | Copre ritardi nei pagamenti del GSE e conguagli |
| **Soci consumatori** | **80 %** | Rimborso ai soci in proporzione all’energia condivisa attribuita |

3. Ogni ora la quota dei soci viene **attribuita in proporzione al prelievo**. Se in un’ora la comunità condivide 70 kWh e un socio ha prelevato il 10 % del totale, gli vengono attribuiti 7 kWh condivisi.
4. Il rimborso di ogni socio è:

   ```
   rimborso socio = beneficio per i soci × (kWh condivisi attribuiti al socio / kWh condivisi totali)
   ```

5. Se il decreto CACER impone di destinare ai consumatori o a fini sociali la parte di incentivo oltre una certa soglia di energia condivisa, la CER applica il vincolo prima della tabella del comma 2. *(Soglia da verificare sul testo vigente del decreto.)*
6. Il rimborso è un calcolo interno della CER e **non compare nella bolletta** del socio. La bolletta resta un documento del fornitore, con consumi, prezzo e quota fissa.
7. Le percentuali del comma 2 si modificano solo con un voto dell’assemblea. Ridurre i costi di gestione aumenta il rimborso, ma la quota non può scendere sotto il costo effettivo dell’anno precedente.

### Esempio

In un mese il beneficio della CER è di 10.000 €.

| Destinazione | Importo |
| --- | --- |
| Gestione | 1.000 € |
| Fondo sociale | 500 € |
| Riserva | 500 € |
| Soci | 8.000 € |

Un socio a cui sono attribuiti 2 % dei kWh condivisi riceve 160 €.

## Art. 8 · Rendiconti e pagamenti

1. Ogni mese la CER pubblica nel portale soci il **rendiconto** di ciascun socio. Il rendiconto riporta:
   - prelievo;
   - energia condivisa attribuita;
   - quota condivisa in percentuale;
   - beneficio stimato.
2. Buby eroga il rimborso **ogni mese**, il giorno 10, con bonifico sul conto indicato dal socio, sulla base del rendiconto del mese precedente. Il pagamento non attende l’incasso dal GSE: il fondo di riserva (art. 7) copre i ritardi.
3. Il rendiconto e il rimborso mensile si basano sulla stima della CER. Quando arrivano i valori del GSE, le differenze sono riportate come conguaglio nel primo rimborso utile.
4. Il socio può presentare una segnalazione sul rendiconto entro 60 giorni dalla pubblicazione.

## Art. 9 · Dati e privacy

1. La CER tratta le misure dei POD solo per calcolare energia condivisa e rimborsi e per informare il socio sui propri consumi.
2. Ogni socio vede soltanto i propri dati. Il personale accede ai dati secondo il ruolo:

| Dato | Impiegato | Commerciale | Finanziario |
| --- | --- | --- | --- |
| Anagrafica del socio | sì | sì | sì |
| Consumi e rendiconti del singolo socio | solo per una pratica | no | sì |
| Bollette e rimborsi | no | no | sì |
| Dati aggregati della comunità | sì | sì | sì |

3. Le misure dettagliate si conservano per 5 anni. Poi restano solo i dati aggregati.

## Art. 10 · Comunicazioni ai soci

La CER informa i soci tramite il portale:
- verbali delle assemblee;
- avvisi di guasto o manutenzione degli impianti, con stato aggiornato fino alla risoluzione;
- risposte alle segnalazioni.

## Art. 11 · Modifiche e scioglimento

1. Le modifiche allo statuto richiedono il voto favorevole di due terzi dei soci presenti in assemblea.
2. In caso di scioglimento, il patrimonio residuo, dopo i conguagli dovuti ai soci, è devoluto a enti senza scopo di lucro del territorio.

---

## Appendice · Dallo statuto al database

| Articolo | Dato o calcolo | Dove si trova oggi |
| --- | --- | --- |
| Art. 3 c.5 | Associazione POD–socio | `pod_anagrafica` (manca la validità nel tempo) |
| Art. 5 | Dipendenti e ruoli | `anagrafica_dipendenti` |
| Art. 6 | Energia condivisa oraria | Calcolata da `script-genera-dataset/rendiconti.py` |
| Art. 7 | Beneficio e quota soci | `rendiconti.py`: tariffa premio per fascia di potenza + valorizzazione, 80 % ai soci (costanti nel codice) |
| Art. 7 c.6 | Bolletta senza rimborso | `bollette.py`: consumi misurati × prezzi dell’Excel |
| Art. 8 | Rendiconto mensile | `economico.rendiconti_mensili` (`beneficio_stimato_eur` = rimborso stimato), vista `economico.consumi_soci_mensili` |
| Art. 8 c.2 | Rimborsi mensili pagati | Storico in `script-genera-dataset/rimborsi.py` (pagati il 10, conguaglio a zero). Nel DB: `economico.rimborsi`, scritta dal job C# |
| Art. 9 | Permessi per ruolo | Ruoli DB per servizio e controlli nel backend |
