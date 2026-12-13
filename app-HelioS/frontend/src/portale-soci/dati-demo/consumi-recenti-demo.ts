import type { ConsumiRecenti, FasciaConsumo } from '../api/letture-e-consumi.service';

const giornoMs = 86_400_000;
const dataItaliana = new Intl.DateTimeFormat('sv-SE', { timeZone: 'Europe/Rome' });

export function ultimoGiornoCompleto(oggi = new Date()) {
  const mezzanotte = Date.parse(dataItaliana.format(oggi) + 'T00:00:00Z');
  return new Date(mezzanotte - giornoMs).toISOString().slice(0, 10);
}

export function consumiRecentiDemo(
  fine: string, profilo: FasciaConsumo[], prezzo: number, domestico: boolean, quotaCondivisa: number,
): ConsumiRecenti {
  const ultimoGiorno = Date.parse(fine + 'T00:00:00Z');
  const letture = Array.from({ length: 30 }, (_, indice) => {
    const data = new Date(ultimoGiorno - (29 - indice) * giornoMs);
    const giorno = data.getUTCDay();
    const weekend = giorno === 0 || giorno === 6;
    const variazione = 1 + 0.13 * Math.sin(data.getTime() / giornoMs * 1.9);
    const ore = profilo.map(({ ora, media_kwh }) => {
      const orarioDiurno = ora >= 8 && ora < 18;
      const fattore = weekend && orarioDiurno ? (domestico ? 1.25 : 0.35) : 1;
      return media_kwh * variazione * fattore;
    });
    return { data: data.toISOString().slice(0, 10), ore };
  });

  return {
    prezzo_kwh: prezzo,
    giorni: letture.map(({ data, ore }) => {
      const prelievo = ore.reduce((somma, kwh) => somma + kwh, 0);
      return { data, prelievo, condivisa: prelievo * quotaCondivisa };
    }),
    profilo: profilo.map(({ ora }, indice) => ({
      ora, media_kwh: letture.reduce((somma, { ore }) => somma + ore[indice], 0) / letture.length,
    })),
  };
}
