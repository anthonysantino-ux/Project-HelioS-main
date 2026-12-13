import { Component, inject, signal } from '@angular/core';
import { LettureEConsumiService, type Misura } from '../api/letture-e-consumi.service';
import { Grafico } from './grafico-potenza-inverter';

@Component({
  selector: 'app-letture-inverter',
  imports: [Grafico],
  template: `
    <section class="my-5">
      <h2 class="mb-3 text-xl font-semibold">Ultime letture degli inverter</h2>
      <section class="scheda-letture rounded-xl bg-white p-6">
        <div class="mb-4 flex flex-wrap items-center justify-between gap-3">
          <h3 class="text-lg font-medium">Potenza AC rilevata (kW)</h3>
          <button type="button" class="pulsante" (click)="carica()" [disabled]="inCaricamento()">Aggiorna</button>
        </div>
        @if (messaggio()) { <p role="status">{{ messaggio() }}</p> }
        @if (misure().length) { <app-grafico [misure]="misure()" /> }
      </section>
    </section>
  `,
})
export class LettureInverter {
  private readonly backend = inject(LettureEConsumiService);
  readonly misure = signal<Misura[]>([]);
  readonly messaggio = signal('');
  readonly inCaricamento = signal(false);

  constructor() { this.carica(); }

  carica() {
    this.inCaricamento.set(true);
    this.messaggio.set('Letture in caricamento…');
    this.backend.ultimeMisureImpianti(8).subscribe({
      next: misure => {
        this.misure.set(misure);
        this.messaggio.set(misure.length ? '' : 'Nessuna lettura disponibile.');
        this.inCaricamento.set(false);
      },
      error: () => {
        this.misure.set([]);
        this.messaggio.set('Impossibile leggere le misure dal backend.');
        this.inCaricamento.set(false);
      },
    });
  }
}
