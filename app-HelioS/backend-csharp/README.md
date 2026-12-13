# Backend C#

ASP.NET Core espone le API gRPC-Web dei due portali. Verifica le credenziali demo inviate da Angular e limita ogni socio al proprio rendiconto. Il personale può leggere le previsioni di produzione per impianto. [Contratto RPC](../../proto/contratto-proto.md)

EF Core si collega al database `helios` con due ruoli distinti: `portale_soci` per il portale soci e `portale_interno` per il portale interno. Le credenziali arrivano da `PORTALE_SOCI_USER`/`PORTALE_SOCI_PASSWORD` e `PORTALE_INTERNO_USER`/`PORTALE_INTERNO_PASSWORD`; senza una di queste variabili il servizio non parte. Il portale soci legge `misure.misure_inverter`, `economico.rendiconti_mensili` e `analytics.previsioni`; i permessi sono quelli del database. I grafici possono quindi aprirsi anche con il worker Python fermo.

Dalla radice avvia `docker compose -f app-HelioS/compose.yaml up --build -d proxy python-dai`. Apri **Andamenti** nel portale soci o **Produzione** nel portale interno.
