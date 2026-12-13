# HelioS · Casi d’uso dei portali

Bozza per discutere le funzionalità con il team. Ogni riga parte da un componente visibile nel portale e descrive ciò che la persona vuole poter fare.

## Portale socio

Nei grafici, **consumo** indica l’energia prelevata dal socio in kWh. La **quota Buby** è la parte di quel prelievo attribuita al socio come energia condivisa. Per esempio, su una barra di 10 kWh, se la quota Buby è 3 kWh, si evidenziano 3 dei 10 kWh.

| Componente | Cosa può fare il socio |
| --- | --- |
| Ciao, {socio}. I consumi del mese | Vede quanto ha consumato dall’inizio del mese. Per ogni giorno, il grafico mostra il prelievo totale e mette in evidenza la quota Buby. |
| Quanto consumi ora? | Segue l’andamento dei propri consumi negli ultimi 60 minuti e vede a quando risale l’ultima lettura. Per lo stesso periodo consulta la quota Buby, quando disponibile. |
| Storico e previsioni | Confronta mese per mese i consumi e la quota Buby degli ultimi 12 mesi. Il grafico prosegue con le previsioni di consumo e quota Buby, distinguendo visivamente i valori previsti da quelli storici. |
| Risparmio in euro | Sceglie un periodo e confronta quanto ha speso per l’energia con quanto Buby gli ha effettivamente rimborsato. Può così vedere la spesa al netto del rimborso. Ogni eventuale stima è indicata come tale. |
| Segnalazioni | Invia una segnalazione al personale e consulta la risposta. |
| Verbali delle assemblee | Sceglie un’assemblea per data e legge il relativo verbale. |
| Comunicazioni sui guasti | Legge gli avvisi del personale e verifica se un guasto che lo riguarda è ancora in corso o è stato risolto. |
| Bollette | Sceglie un periodo e consulta la propria bolletta con il relativo importo. |
| Rimborsi Buby | Consulta i singoli rimborsi ricevuti, con importo, periodo di riferimento e data di pagamento. |
| Profilo utente | Consulta i propri dati personali e cambia la password. |

## Portale dipendente

| Componente | Cosa può fare il dipendente |
| --- | --- |
| Grafico di produzione | Seleziona un impianto e ne esplora la produzione con un grafico temporale in stile trading. Può cambiare la scala del tempo fino al dettaglio di un’ora. |
| Ricerca socio | Cerca un socio per una pratica e apre i dati necessari a gestirla. I ruoli abilitati alla ricerca e i dati visibili sono da concordare. |
| Consumi globali | Sceglie un periodo e vede l’andamento dei prelievi complessivi dei soci della comunità. |
| Email in arrivo | Consulta la posta ricevuta da Buby e risponde ai messaggi da gestire. |
| Segnalazioni | Legge le segnalazioni dei soci, prende in carico una richiesta e risponde al socio. |
| Verbali delle assemblee | Associa il verbale alla relativa assemblea e lo pubblica per i soci. |
| Comunicazioni sui guasti | Pubblica un avviso per i soci interessati e lo aggiorna quando il guasto è risolto. |
| Profilo del dipendente | Consulta i propri dati e il ruolo con cui accede al portale. |

## Decisioni aperte

- **Consumi del mese.** La proposta usa il mese di calendario. La Home del prototipo mostra gli ultimi 30 giorni completi. Quale periodo serve al socio?
- **Ultima ora.** Con quale frequenza arrivano le letture? Il modello attribuisce la quota Buby su base oraria. Durante l’ora in corso mostriamo una stima oppure attendiamo il dato consolidato?
- **Previsioni.** Quanti mesi futuri mostrare? Quali dati servono al team DAI per prevedere anche la quota Buby?
- **Spesa e rimborsi.** Per “spesa” intendiamo la sola componente energia o il totale della bolletta? Da dove arrivano prezzi, bollette e conferma dei rimborsi pagati?
- **Grafico di produzione.** Per “1h” intendiamo un punto per ogni ora oppure una finestra di un’ora con più letture al suo interno?
- **Privacy.** Per quali attività un dipendente deve identificare il socio? Quali ruoli possono consultarne anagrafica, consumi o bollette?
- **Guasti.** La proposta usa le segnalazioni per il messaggio dal socio al personale e gli avvisi di guasto per la comunicazione dal personale ai soci. Serve una procedura specifica per segnalare un guasto?

Riferimenti del progetto · [Portali e dati del prototipo](../app-HelioS/frontend/README.md) · [Come funziona la CER](cer.md) · [Diagramma di sistema](diagrams/system/system.html)
