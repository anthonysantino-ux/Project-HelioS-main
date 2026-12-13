# Come funziona una comunità energetica rinnovabile (CER)

Una CER riunisce chi produce energia rinnovabile e chi la consuma. Si può partecipare anche senza pannelli e mantenere il proprio fornitore. La condivisione avviene attraverso la rete elettrica, nell’area della stessa cabina primaria. Se in un’ora gli impianti immettono 100 kWh e i soci ne prelevano 70, la comunità condivide 70 kWh. [Come si calcola l’energia condivisa · GSE](https://assistenza.clienti.gse.it/csm/it/energia-autoconsumata-nelle-configurazioni-di-autoconsumo?id=faq&sys_id=88368f8ec34246143fd7bffb0501315e)

**Modello economico.** Il produttore può vendere l’energia immessa in rete. La CER riceve dal GSE un contributo sull’energia condivisa e una tariffa premio sulla quota incentivabile. Con queste entrate può coprire i costi di gestione, distribuire benefici ai soci e finanziare progetti locali secondo le proprie regole. [Contributi economici · GSE](https://assistenza.clienti.gse.it/csm/it/contributi-economici-per-cer-autoconsumatori-e-a-distanza?id=faq&sys_id=4006074ec34246143fd7bffb05013139)

## Il giro economico di Buby Green

L’energia condivisa è un **calcolo**, non uno scambio fisico. Nessuno vende energia ai soci: i kWh passano dalla rete come sempre. Le regole di ripartizione sono nello [statuto](statuto-cer.md).

```
            bolletta (tutta l'energia prelevata)
   Socio ───────────────────────────────────────▶ Fornitore del socio

            energia immessa × prezzo zonale
   GSE / mercato ───────────────────────────────▶ Produttore

            kWh condivisi × (tariffa premio + valorizzazione)
   GSE ─────────────────────────────────────────▶ CER Buby
                                                     │
                     80 % rimborso, il 10 del mese   ├──▶ Soci
                     10 % gestione                   ├──▶ Personale e piattaforma
                     5 % fondo sociale               ├──▶ Progetti locali
                     5 % fondo di riserva            └──▶ Copre i ritardi del GSE
```

| Flusso | Chi paga | Chi riceve | Su cosa | Valore di progetto |
| --- | --- | --- | --- | --- |
| Bolletta | Socio | Il suo fornitore | Tutta l’energia prelevata, invariata | Prezzi del foglio `tariffe_mensili` (≈ 0,24 €/kWh) |
| Vendita energia | GSE o mercato | Produttore | Energia immessa in rete | Prezzo zonale ≈ 0,12 €/kWh |
| Incentivo | GSE | CER Buby | Energia condivisa, ora per ora | 0,118–0,128 €/kWh |
| Rimborso | CER Buby | Socio | Quota dei kWh condivisi attribuita al socio | 80 % dell’incentivo |

### Quanto vale un kWh condiviso

```
incentivo = tariffa premio + valorizzazione ARERA
tariffa premio = min(tetto, fisso + max(0; 0,180 − prezzo zonale)) + 0,010 (Nord)
```

| Potenza impianto | Fisso | Tetto | Impianti Buby | Incentivo con prezzo zonale 0,12 |
| --- | --- | --- | --- | --- |
| ≤ 200 kW | 0,080 | 0,120 | — | — |
| 200–600 kW | 0,070 | 0,110 | IMP01, IMP02 | 0,110 + 0,010 + 0,008 = **0,128 €/kWh** |
| 600–1000 kW | 0,060 | 0,100 | IMP03, IMP04 | 0,100 + 0,010 + 0,008 = **0,118 €/kWh** |

Valori in €/kWh. Sono ipotesi di progetto: maggiorazione Nord e valorizzazione (0,008) sono da verificare sui testi vigenti.

### Esempio di un mese

In una configurazione gli impianti immettono 300.000 kWh e i soci prelevano 120.000 kWh. Sommando ora per ora il minore dei due, la condivisa è 80.000 kWh: di notte il fotovoltaico è fermo e quei prelievi non si condividono.

| Voce | Calcolo | Importo |
| --- | --- | --- |
| Incasso del produttore | 300.000 kWh × 0,12 | 36.000 € |
| Incentivo GSE alla CER | 80.000 kWh × 0,128 | 10.240 € |
| Rimborso ai soci (80 %) | 10.240 × 0,80 | 8.192 € |
| Gestione, fondo sociale, riserva | 10 % + 5 % + 5 % | 1.024 + 512 + 512 € |
| Un socio con l’1 % della condivisa | 8.192 × 0,01 | 81,92 € |

Lo stesso socio continua a pagare la sua bolletta per intero: il rimborso arriva a parte, con un bonifico.

### Tempi

1. Fine mese: la CER calcola la condivisa dalle misure ogni 15 minuti, aggregate per ora.
2. Il 10 del mese successivo: Buby paga i rimborsi sulla propria stima, senza aspettare il GSE.
3. Mesi dopo: il GSE paga l’incentivo calcolato con i propri dati. La differenza con la stima diventa un conguaglio sul primo rimborso utile. Nella demo i conguagli sono a zero.

### Perché conviene a tutti

- **Socio consumatore**: riceve un rimborso senza cambiare fornitore né installare nulla. Più consuma nelle ore di sole, più condivide.
- **Produttore**: vende l’energia come prima e rende il proprio impianto parte di un progetto locale.
- **CER**: più alto è il rimborso, più soci attira; più soci consumano di giorno, più energia condivisa e più incentivo.
