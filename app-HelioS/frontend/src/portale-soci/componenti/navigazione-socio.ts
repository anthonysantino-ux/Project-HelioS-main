import { Component, input, output } from '@angular/core';

@Component({
  selector: 'app-navigazione-socio',
  templateUrl: './navigazione-socio.html',
  styles: [':host { display: contents }'],
})
export class NavigazioneSocio {
  readonly pagine = input.required<readonly { id: string; titolo: string }[]>();
  readonly attiva = input.required<string>();
  readonly categoria = input.required<string>();
  readonly codice = input.required<string>();
  readonly uscita = output<void>();
}
