import { TabellaSoci } from './componenti/tabella-soci';
import { ModuloSocio } from './componenti/modulo-socio';
import { TestataInterna } from './componenti/testata-interna';
import { Component, inject, signal } from '@angular/core';
import { AnagraficaService, SchedaSocio } from '../anagrafica/anagrafica.service';

function vuota(): SchedaSocio {
  return { id: '', nome: '', cognome: '', denominazione: '', email: '', telefono: '' };
}

@Component({
  imports: [TabellaSoci, ModuloSocio, TestataInterna],
  templateUrl: './anagrafica-interna.html',
  styleUrl: './componenti/registro-soci.css',
})
export class AnagraficaInterna {
  readonly api = inject(AnagraficaService);
  readonly soci = signal<SchedaSocio[] | null>(null);
  readonly occupato = signal(false);
  readonly messaggio = signal('');
  readonly errore = signal('');
  readonly riservati = ['nome', 'cognome', 'denominazione'] as const;

  modo: 'nuovo' | 'modifica' | 'rimuovi' | null = null;
  dati = vuota();

  ngOnInit() { void this.carica(); }

  async carica() {
    this.soci.set(null);
    this.errore.set('');
    try { this.soci.set(await this.api.elenco()); }
    catch { this.errore.set('Impossibile caricare il registro.'); }
  }

  apri(modo: 'nuovo' | 'modifica' | 'rimuovi', socio?: SchedaSocio) {
    this.modo = modo;
    this.dati = { ...vuota(), id: socio?.id ?? '', email: socio?.email ?? '', telefono: socio?.telefono ?? '' };
    this.errore.set('');
    this.messaggio.set('');
  }

  async conferma() {
    if (this.occupato() || !this.modo) return;
    const id = this.dati.id.trim();
    const nuovo = this.modo === 'nuovo';
    this.errore.set('');
    if (nuovo && !(this.dati.denominazione.trim() || (this.dati.nome.trim() && this.dati.cognome.trim()))) {
      this.errore.set('Inserisci nome e cognome oppure una denominazione.');
      return;
    }
    this.occupato.set(true);
    try {
      if (this.modo === 'rimuovi') await this.api.rimuovi(id);
      else {
        const dati: Partial<Omit<SchedaSocio, 'id'>> = { email: this.dati.email.trim(), telefono: this.dati.telefono.trim() };
        for (const campo of this.riservati) {
          if (nuovo || this.dati[campo].trim()) dati[campo] = this.dati[campo].trim();
        }
        await this.api.salva(id, dati, nuovo);
      }
      this.messaggio.set('Scheda ' + id + (this.modo === 'rimuovi' ? ' rimossa.' : ' salvata.'));
      this.modo = null;
      await this.carica();
    } catch (e) {
      this.errore.set(this.api.demo && e instanceof Error ? e.message : 'Operazione non riuscita. Verifica il registro prima di riprovare.');
    } finally { this.occupato.set(false); }
  }
}
