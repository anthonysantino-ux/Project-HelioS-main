import { Component, input } from '@angular/core';
import { energia, euro, mese, percentuale, Rendiconto } from '../rendiconti-e-formati';

@Component({
  selector: 'app-riepilogo-personale',
  template: `
    <section class="riepilogo" aria-live="polite">
      <div>
        <h2>Energia condivisa attribuita</h2>
        <p class="numero">{{ percentuale.format(dato().quota) }}<small>%</small></p>
        <p>del tuo prelievo di {{ mese(dato().mese) }}</p>
        <div class="misura" aria-hidden="true"><i [style.--quota]="dato().quota + '%'"></i></div>
        <p><strong>{{ energia.format(dato().condivisa) }} kWh</strong> condivisi su
          <strong>{{ energia.format(dato().prelievo) }} kWh</strong> prelevati.</p>
      </div>
      <aside>
        <h2>Beneficio stimato</h2>
        <p class="importo">{{ euro.format(dato().beneficio) }}</p>
        @if (esempio()) { <p>Stima simulata con una tariffa di 0,10 € per kWh condiviso.</p> }
      </aside>
    </section>
    <details><summary>Come viene calcolata la mia quota?</summary>
      <p>Per ogni ora, la comunità confronta immissioni e prelievi nella tua configurazione.
      Distribuisce la quantità minore tra i soci in proporzione ai loro prelievi.
      Il rendiconto somma le quote orarie del mese.</p>
    </details>
  `,
})
export class RiepilogoPersonale {
  readonly dato = input.required<Rendiconto>();
  readonly esempio = input.required<boolean>();
  readonly energia = energia;
  readonly euro = euro;
  readonly mese = mese;
  readonly percentuale = percentuale;
}
