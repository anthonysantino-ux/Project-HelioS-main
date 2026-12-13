# Contratto API HelioS

I due portali Angular usano gRPC-Web attraverso Nginx. C# implementa i servizi definiti in [helios.proto](helios/v1/helios.proto) e verifica le credenziali demo di ogni richiesta.

| Portale | Metodo | Risposta |
| --- | --- | --- |
| Soci | `LeggiAndamento(id_socio_demo)` | Rendiconti del proprio socio negli ultimi 12 mesi conclusi e ultima previsione mensile di prelievo, con quota Buby facoltativa. |
| Soci | `LeggiMisureImpianti(limite)` | Ultime letture degli inverter, da 1 a 100, con potenza in W e istante UTC. |
| Interno | `LeggiProduzionePrevista()` | Ultima previsione mensile di produzione per ciascun impianto, in kWh. |

Ogni stima riporta il mese previsto e l’istante UTC del calcolo. Se manca la prima stima, la lista è vuota. Python pubblica i risultati in PostgreSQL ogni ora.
