# Frontend Buby Green

Un progetto Angular con due configurazioni di build. Il container Nginx serve i due portali su ingressi distinti. In questa cartella esegui `npm ci` per installare le dipendenze e `npm run build` per compilare entrambi in `dist/soci` e `dist/interno`.

## Portale interno

Il codice in `src/portale-interno/` mostra i grafici di consumo e produzione al personale. Per sviluppare avvia `npm run start:interno` e apri http://localhost:4200. La dashboard usa i dati demo locali per lo storico globale. In Produzione, un grafico separato mostra le previsioni mensili per impianto ricevute da C# e l’ora del calcolo.

## Portale soci

Mockup Angular dell'area **La mia energia**. La barra superiore apre Home, Anagrafica, Andamenti, Simulatore di risparmio e Previsione. Sugli schermi più stretti le sezioni si aprono dal pulsante Menu, in un pannello laterale.

Le schede degli indicatori di Home e Simulatore usano il componente Card di Optimus UI 2 con il tema Aura. Apache ECharts disegna la curva oraria e il grafico degli inverter. Le barre giornaliere e mensili usano HTML e CSS.

- **Home** mostra gli ultimi 30 giorni completi secondo l'orario italiano. Il riepilogo somma i prelievi giornalieri e moltiplica il totale per il prezzo unitario. Il grafico a barre mostra il totale di ogni giorno con la quota condivisa in verde scuro. Nei dati di esempio si usa la percentuale condivisa del rendiconto dimostrativo più recente del socio. La curva mostra la media oraria delle stesse giornate. Nei dati di esempio le due viste derivano dallo stesso insieme di letture simulate.
- **Andamenti** mostra lo storico mensile e il profilo medio nelle 24 ore. Selezionando un mese dal menu o dal grafico si aggiorna il riepilogo personale. Nella stessa pagina sono disponibili le letture degli inverter.
- **Simulatore di risparmio** mostra l'ultimo mese rendicontato, gli ultimi 12 mesi disponibili dalla sottoscrizione e l'intero storico. Per ogni mese confronta il costo del prelievo con il costo comprensivo della quota societaria e al netto del rimborso Buby. La demo usa i benefici dei rendiconti, 0,25 euro/kWh e una quota annuale di esempio di 60 euro.

## Integrazione con il gateway

Il client Connect-Web del portale soci chiama C# per i rendiconti, le previsioni e le letture degli inverter. C# verifica le credenziali degli account dimostrativi per ogni chiamata. Il grafico mensile distingue la barra prevista e riporta la data del calcolo. Home, simulatore e profilo orario usano i dati di esempio. Le modifiche all?anagrafica demo sono salvate nel browser. [Contratto RPC](../../proto/contratto-proto.md)

Prima di passare ai dati reali vanno concordati accesso al rendiconto del socio, origine del prezzo dell'energia, trattamento delle fasce tariffarie, regole di riparto dell'incentivo e periodo usato per la media oraria. Per stimare il totale della bolletta servono anche quote fisse, oneri e imposte. Per simulare uno spostamento dei consumi tra fasce orarie servono le serie orarie del socio e della comunità, con cui ricalcolare la quota condivisa.

Da `app-HelioS/frontend/`, con Node 24.15+ della serie 24, eseguire `npm ci` e `npm start`, poi aprire http://localhost:4201. Per compilare usare `npm run build`.

Il menu in alto seleziona il primo socio di ciascuna categoria nel dataset. Impresa è SOC001, Famiglia è SOC002 ed Ente è SOC010. Il riepilogo, lo storico mensile e il profilo orario seguono il socio selezionato. Il backend verifica che il socio richiesto corrisponda all’account demo.

**Nota per l'integrazione futura del rendiconto.** La percentuale condivisa indica la quota del prelievo mensile del socio attribuita come energia condivisa. Per ogni ora e configurazione si prende il minore tra immissioni e prelievi complessivi e lo si ripartisce in proporzione ai prelievi dei soci in quell'ora. Si sommano le quote orarie del socio, si divide per il suo prelievo mensile e si moltiplica per 100. Il riepilogo mostra il risultato precalcolato dal [generatore dei rendiconti](../../script-genera-dataset/rendiconti.py), da sostituire in futuro con il rendiconto personale restituito dal backend.

**Consumi medi durante la giornata.** Il grafico mostra i kWh medi di prelievo per ciascuna delle 24 ore italiane, indipendentemente dal mese selezionato. Mostra i dati di esempio del socio.

I profili di esempio derivano dalle 8.760 ore simulate da giugno 2025 a maggio 2026. Per SOC002, il profilo domestico del simulatore è calibrato su 2.700 kWh annui anche nei rendiconti mensili. SOC010 usa il profilo orario che il simulatore assegna alle utenze non domestiche, con la sua potenza contrattuale.

La sezione inverter mostra le ultime otto letture restituite dal backend C#. Il metodo gRPC-Web è `LeggiMisureImpianti`. La chiamata è in `src/portale-soci/api/letture-e-consumi.service.ts`. Per provarla con `npm start`, avvia anche il servizio Compose `backend-csharp`.

Per avviare tutto da Docker, dalla radice esegui `docker compose -f app-HelioS/compose.yaml up --build -d proxy python-dai` e apri http://127.0.0.1:4211.
