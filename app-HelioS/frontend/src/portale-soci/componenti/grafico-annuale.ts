import { BarraPrelievo } from './barra-prelievo';
import { Component, computed, input, output } from '@angular/core';
import { energia, mese, Rendiconto } from '../rendiconti-e-formati';

import { SuggerimentoBarra } from '../../suggerimento-barra';

@Component({
  imports: [BarraPrelievo, SuggerimentoBarra],
  selector: 'app-grafico-annuale',
  template: `
    <section class="storico" aria-labelledby="andamento">
      <h2 id="andamento">Il mio andamento</h2>
      <p>Seleziona un mese per leggere il riepilogo.</p>
      <p class="legenda"><span>Prelievo totale (kWh)</span><span>Di cui condivisi</span></p>
      <div class="scorrimento"><div class="grafico">
        @for (r of periodi(); track r.mese) {
          <button type="button" [attr.aria-label]="descrizione(r)" [suggerimentoBarra]="descrizione(r)"
            [attr.aria-pressed]="corrente() === r.mese" (click)="scelta.emit(r.mese)">
            <span appBarraPrelievo [prelievo]="r.prelievo" [condivisa]="r.condivisa" [massimo]="massimo()"></span>
            <span>{{ mese(r.mese, true) }}</span><small>{{ r.mese.slice(0, 4) }}</small>
          </button>
        }
        @for (p of previsioni(); track p.mese) {
          <div class="stima" [title]="'Prelievo previsto: ' + p.prelievoKwh + ' kWh'">
            <span class="colonna"><span class="barra" [style.height.%]="100 * p.prelievoKwh / massimo()">
              <i [style.height.%]="p.prelievoKwh ? 100 * (p.quotaBubyKwh ?? 0) / p.prelievoKwh : 0"></i>
            </span></span>
            <span>{{ mese(p.mese, true) }}</span><small>{{ p.mese.slice(0, 4) }} · stima</small>
          </div>
        }
      </div></div>
    </section>
  `,
})
export class GraficoAnnuale {
  readonly periodi = input.required<Rendiconto[]>();
  readonly previsioni = input.required<readonly { mese: string; prelievoKwh: number; quotaBubyKwh?: number }[]>();
  readonly corrente = input.required<string>();
  readonly scelta = output<string>();
  readonly mese = mese;
  readonly massimo = computed(() => Math.max(1, ...this.periodi().map(r => r.prelievo), ...this.previsioni().map(p => p.prelievoKwh)));
  descrizione(r: Rendiconto) {
    return mese(r.mese) + ', ' + energia.format(r.prelievo) + ' kWh prelevati, '
      + energia.format(r.condivisa) + ' kWh condivisi';
  }
}
