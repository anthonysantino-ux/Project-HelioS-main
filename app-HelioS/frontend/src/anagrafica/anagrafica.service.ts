import { inject, Injectable } from '@angular/core';
import { of } from 'rxjs';
import { SessioneAccesso } from '../accesso/sessione-accesso';

export interface SchedaSocio {
  id: string;
  nome: string;
  cognome: string;
  denominazione: string;
  email: string;
  telefono: string;
}

const esempi: SchedaSocio[] = [
  { id: 'SOC001', nome: '', cognome: '', denominazione: 'Officina Aurora', email: 'officina@example.org', telefono: '000 000 0001' },
  { id: 'SOC002', nome: 'Elena', cognome: 'Riva', denominazione: '', email: 'famiglia@example.org', telefono: '000 000 0002' },
  { id: 'SOC010', nome: '', cognome: '', denominazione: 'Ente Valle Verde', email: 'ente@example.org', telefono: '000 000 0010' },
];

@Injectable({ providedIn: 'root' })
export class AnagraficaService {
  private readonly sessione = inject(SessioneAccesso);
  private readonly chiave = 'helios.anagrafica.demo.v1';
  readonly demo = true;

  private leggi(): SchedaSocio[] {
    const valore = localStorage.getItem(this.chiave);
    return valore === null ? esempi.slice() : JSON.parse(valore);
  }

  elenco() {
    return Promise.resolve(this.leggi());
  }

  personale() {
    const id = this.sessione.account()?.socio;
    return of(this.leggi().find(s => s.id === id) ?? null);
  }

  async salva(id: string, dati: Partial<Omit<SchedaSocio, 'id'>>, nuovo: boolean) {
    const soci = this.leggi();
    const indice = soci.findIndex(s => s.id === id);
    if (nuovo && indice >= 0) throw new Error('Codice socio già presente.');
    if (!nuovo && indice < 0) throw new Error('Socio non più presente.');
    const base = nuovo ? { nome: '', cognome: '', denominazione: '', email: '', telefono: '' } : soci[indice];
    const scheda = { ...base, ...dati, id };
    if (nuovo) soci.push(scheda);
    else soci[indice] = scheda;
    localStorage.setItem(this.chiave, JSON.stringify(soci));
  }

  async rimuovi(id: string) {
    localStorage.setItem(this.chiave, JSON.stringify(this.leggi().filter(s => s.id !== id)));
  }
}
