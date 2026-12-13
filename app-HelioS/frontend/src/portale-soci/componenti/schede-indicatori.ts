import { Component, input } from '@angular/core';
import { CardModule } from '@openng/optimus-ui/card';

@Component({
  selector: 'app-schede',
  imports: [CardModule],
  template: `
    <div class="schede" aria-live="polite">
      @for (voce of voci(); track voce.titolo) {
        <p-card>
          <dl>
            <dt>{{ voce.titolo }}</dt>
            <dd>{{ voce.valore }}</dd>
          </dl>
        </p-card>
      }
    </div>
  `,
})
export class Schede {
  readonly voci = input.required<{ titolo: string; valore: string }[]>();
}
