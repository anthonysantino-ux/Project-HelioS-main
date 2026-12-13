import { Component, input } from '@angular/core';

@Component({
  selector: 'span[appBarraPrelievo]',
  host: { class: 'colonna' },
  template: `
    <span class="barra" [style.height.%]="massimo() > 0 ? 100 * prelievo() / massimo() : 0">
      <i [style.height.%]="prelievo() > 0 ? 100 * condivisa() / prelievo() : 0"></i>
    </span>
  `,
})
export class BarraPrelievo {
  readonly prelievo = input.required<number>();
  readonly condivisa = input.required<number>();
  readonly massimo = input.required<number>();
}
