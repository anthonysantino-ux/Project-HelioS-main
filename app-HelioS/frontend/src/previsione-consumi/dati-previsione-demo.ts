export type Orizzonte = 'settimana' | 'mese' | 'anno';

export type MetricaPrevisione = 'consumi' | 'costi' | 'produzione';
export type ProfiloOrario = readonly { ora: number; media_kwh: number }[];
export interface ImpiantoDemo {
  potenzaKwp: number;
  fase: number;
}
export interface AndamentoConsumiDemo {
  fineSettimana: number;
  fase: number;
  stagione: (mese: number) => number;
}

interface PuntoStorico {
  istante: number;
  valore: number;
}

interface PuntoPrevisto extends PuntoStorico {
  minimo: number;
  massimo: number;
}

export interface DatiPrevisione {
  storico: PuntoStorico[];
  previsione: PuntoPrevisto[];
}

export const fusoItaliano = 'Europe/Rome';
const giornoMs = 86_400_000;
const oraMs = 3_600_000;
const dataItaliana = new Intl.DateTimeFormat('sv-SE', { timeZone: fusoItaliano });
const oraItaliana = new Intl.DateTimeFormat('it-IT', {
  timeZone: fusoItaliano, hour: '2-digit', hourCycle: 'h23',
});

// Media giornaliera per mese in kWh/kWp dal foglio produzione_giornaliera del dataset Buby Green.
const resaMensile = [0.34, 0.52, 0.82, 1.14, 1.38, 1.50, 1.40, 1.22, 0.88, 0.63, 0.39, 0.29];

function resaGiornaliera(giorno: number, data: Date, storico: boolean, fase: number) {
  const anno = data.getUTCFullYear();
  const mese = data.getUTCMonth();
  const meseBase = data.getUTCDate() < 15 ? mese - 1 : mese;
  const inizio = Date.UTC(anno, meseBase, 15);
  const fine = Date.UTC(anno, meseBase + 1, 15);
  const quota = (giorno - inizio) / (fine - inizio);
  const resaInizio = resaMensile[(meseBase + 12) % 12];
  const resaFine = resaMensile[(meseBase + 13) % 12];
  const attesa = resaInizio + quota * (resaFine - resaInizio);
  const indice = giorno / giornoMs;
  const variabilita = 0.24 * Math.sin(indice * 0.79) + 0.13 * Math.sin(indice * 1.67 + fase);
  return attesa * (1 + variabilita * (storico ? 1.5 : 1));
}

export const orizzonti = {
  settimana: { titolo: 'Settimana', puntiPerLato: 168, passoEtichette: 48, centro: 'Ora in corso',
    descrizione: 'Valori orari dei 7 giorni precedenti e previsione per i 7 successivi.' },
  mese: { titolo: 'Mese', puntiPerLato: 30, passoEtichette: 10, centro: 'Oggi',
    descrizione: 'Valori giornalieri dei 30 giorni precedenti e previsione per i 30 successivi.' },
  anno: { titolo: 'Anno', puntiPerLato: 12, passoEtichette: 4, centro: 'Mese in corso',
    descrizione: 'Valori mensili dei 12 mesi precedenti e previsione per i 12 successivi.' },
} as const;

// Le date civili sono rappresentate a mezzanotte UTC per sommare giorni e mesi di calendario.
function giornoItaliano(istante: number) {
  return Date.parse(dataItaliana.format(istante) + 'T00:00:00Z');
}

export function creaPrevisioneDemo(
  orizzonte: Orizzonte, profilo: ProfiloOrario, adesso: Date,
  metrica: MetricaPrevisione = 'consumi', impianto?: ImpiantoDemo, andamento?: AndamentoConsumiDemo,
): DatiPrevisione {
  const medie = new Map(profilo.map(fascia => [fascia.ora, fascia.media_kwh]));
  const mediaGiornaliera = profilo.reduce((totale, fascia) => totale + fascia.media_kwh, 0);
  const oggi = giornoItaliano(adesso.getTime());
  const oraCorrente = Math.floor(adesso.getTime() / oraMs) * oraMs;
  const data = new Date(oggi);
  const anno = data.getUTCFullYear();
  const mese = data.getUTCMonth();
  function fattoreGiorno(giorno: number, storico: boolean) {
    const dataGiorno = new Date(giorno);
    const mese = dataGiorno.getUTCMonth();
    const indiceGiorno = giorno / giornoMs;
    if (metrica === 'produzione' && impianto && mediaGiornaliera > 0) {
      const produzioneKwh = impianto.potenzaKwp * resaGiornaliera(giorno, dataGiorno, storico, impianto.fase);
      return produzioneKwh / mediaGiornaliera;
    }

    const variazione = storico ? 1 + 0.17 * Math.sin(indiceGiorno * 1.9 + (andamento?.fase ?? 0)) : 1;
    const stagione = andamento ? andamento.stagione(mese) : 1 + 0.16 * Math.cos(mese * Math.PI / 6);
    const fineSettimana = [0, 6].includes(dataGiorno.getUTCDay()) ? (andamento?.fineSettimana ?? 0.86) : 1;
    const prezzo = metrica === 'costi'
      ? 0.25 * (1 + 0.22 * Math.cos((mese - 2) * Math.PI / 6) + 0.16 * Math.sin(indiceGiorno * 0.41))
      : 1;
    return stagione * fineSettimana * variazione * prezzo;
  }

  function campione(scarto: number): PuntoStorico {
    const storico = scarto < 0;
    if (orizzonte === 'settimana') {
      const istante = oraCorrente + scarto * oraMs;
      const media = medie.get(Number(oraItaliana.format(istante))) ?? 0;
      return { istante, valore: media * fattoreGiorno(giornoItaliano(istante), storico) };
    }
    if (orizzonte === 'mese') {
      const istante = oggi + scarto * giornoMs;
      return { istante, valore: mediaGiornaliera * fattoreGiorno(istante, storico) };
    }

    const istante = Date.UTC(anno, mese + scarto, 1);
    const fine = Date.UTC(anno, mese + scarto + 1, 1);
    let valore = 0;
    for (let giorno = istante; giorno < fine; giorno += giornoMs) {
      valore += mediaGiornaliera * fattoreGiorno(giorno, storico);
    }
    return { istante, valore };
  }

  const { puntiPerLato } = orizzonti[orizzonte];
  const storico = Array.from({ length: puntiPerLato }, (_, i) => campione(i - puntiPerLato));
  const previsione: PuntoPrevisto[] = Array.from({ length: puntiPerLato + 1 }, (_, i) => {
    const { istante, valore } = campione(i);
    const margine = i === 0 ? 0 : 0.10 + 0.22 * Math.sqrt(i / puntiPerLato);
    return {
      istante,
      valore,
      minimo: valore * (1 - margine),
      massimo: valore * (1 + margine),
    };
  });
  return { storico, previsione };
}

export function sommaPrevisioni(serie: readonly DatiPrevisione[]): DatiPrevisione {
  const [prima] = serie;
  return {
    storico: prima.storico.map(({ istante }, i) => ({
      istante,
      valore: serie.reduce((totale, dati) => totale + dati.storico[i].valore, 0),
    })),
    previsione: prima.previsione.map(({ istante }, i) => ({
      istante,
      valore: serie.reduce((totale, dati) => totale + dati.previsione[i].valore, 0),
      minimo: serie.reduce((totale, dati) => totale + dati.previsione[i].minimo, 0),
      massimo: serie.reduce((totale, dati) => totale + dati.previsione[i].massimo, 0),
    })),
  };
}
