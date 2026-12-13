import { Component, input, output } from '@angular/core';
import { mese, Rendiconto } from '../rendiconti-e-formati';

@Component({
  selector: 'app-selettore-mese',
  template: `
    <label for="periodo">Periodo</label>
    <select id="periodo" [value]="corrente()" (change)="scelta.emit(menu.value)" #menu>
      @for (r of periodi(); track r.mese) {
        <option [value]="r.mese" [selected]="r.mese === corrente()">{{ mese(r.mese) }}</option>
      }
    </select>
  `,
})
export class SelettoreMese {
  readonly periodi = input.required<Rendiconto[]>();
  readonly corrente = input.required<string>();
  readonly scelta = output<string>();
  readonly mese = mese;
}
