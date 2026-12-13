import { Component, input } from '@angular/core';

@Component({
  selector: 'header[appTestataInterna]',
  host: { class: 'panoramica' },
  template: `
    <div><h1>{{ titolo() }}</h1><p>{{ descrizione() }}</p></div>
    @if (demo()) { <span class="origine">Dati dimostrativi</span> }
  `,
})
export class TestataInterna {
  readonly titolo = input.required<string>();
  readonly descrizione = input.required<string>();
  readonly demo = input(false);
}
