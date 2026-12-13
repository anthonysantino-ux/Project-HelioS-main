import dati from './dati-demo/rendiconti.json';

export const rendiconti = dati;
export type Rendiconto = (typeof dati)[number];

const esteso = new Intl.DateTimeFormat('it-IT', { month: 'long', year: 'numeric', timeZone: 'UTC' });
const breve = new Intl.DateTimeFormat('it-IT', { month: 'short', timeZone: 'UTC' });
export function mese(valore: string, corto = false) {
  return (corto ? breve : esteso).format(new Date(valore + '-01T00:00:00Z'));
}
export const energia = new Intl.NumberFormat('it-IT', { maximumFractionDigits: 0 });
export const percentuale = new Intl.NumberFormat('it-IT', { maximumFractionDigits: 1 });
export const euro = new Intl.NumberFormat('it-IT', { style: 'currency', currency: 'EUR' });
export const tariffa = new Intl.NumberFormat('it-IT', {
  style: 'currency', currency: 'EUR', maximumFractionDigits: 4,
});

const formatoGiorno = new Intl.DateTimeFormat('it-IT', {
    day: 'numeric', month: 'short', timeZone: 'UTC',
  });
export function giorno(data: string) {
  return formatoGiorno.format(new Date(data + 'T00:00:00Z'));
}
