import { Component, computed, input } from '@angular/core';
import type { ConsumiRecenti } from '../api/letture-e-consumi.service';
import { Schede } from './schede-indicatori';
import { energia, euro, giorno, tariffa } from '../rendiconti-e-formati';

@Component({
  selector: 'app-riepilogo-prelievo',
  imports: [Schede],
  templateUrl: './riepilogo-prelievo.html',
  styles: [':host { display: contents }'],
})
export class RiepilogoPrelievo {
  readonly giorni = input.required<ConsumiRecenti['giorni']>();
  readonly prezzo = input.required<number>();
  readonly esempio = input(false);
  readonly giorno = giorno;
  readonly energia = energia;
  readonly euro = euro;
  readonly tariffa = tariffa;
  readonly totaleRecente = computed(() => this.giorni().reduce((somma, g) => somma + g.prelievo, 0));
}
