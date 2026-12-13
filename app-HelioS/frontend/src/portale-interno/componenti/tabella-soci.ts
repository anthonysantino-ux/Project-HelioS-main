import { Component, input, output } from '@angular/core';
import type { SchedaSocio } from '../../anagrafica/anagrafica.service';

@Component({
  selector: 'app-tabella-soci',
  templateUrl: './tabella-soci.html',
  styleUrl: './registro-soci.css',
})
export class TabellaSoci {
  readonly elenco = input.required<readonly SchedaSocio[]>();
  readonly bloccata = input(false);
  readonly riservati = input.required<readonly ('nome' | 'cognome' | 'denominazione')[]>();
  readonly modifica = output<SchedaSocio>();
  readonly rimuovi = output<SchedaSocio>();

  oscura(valore: string): string {
    return valore?.trim().normalize('NFC').replace(/\p{L}[\p{L}\p{M}]*|\p{N}+/gu, parola => {
      const lettere = Array.from(parola);
      return lettere[0] + '******' + (lettere.length > 1 ? lettere[lettere.length - 1] : '');
    }) || '—';
  }
}
