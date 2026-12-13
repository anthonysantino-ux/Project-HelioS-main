import { Component, input, output } from '@angular/core';
import type { SchedaSocio } from '../../anagrafica/anagrafica.service';
import { FormsModule } from '@angular/forms';

@Component({
  selector: 'app-modulo-socio',
  imports: [FormsModule],
  templateUrl: './modulo-socio.html',
  styleUrl: './registro-soci.css',
})
export class ModuloSocio {
  readonly dati = input.required<SchedaSocio>();
  readonly modo = input.required<'nuovo' | 'modifica'>();
  readonly occupato = input(false);
  readonly riservati = input.required<readonly ('nome' | 'cognome' | 'denominazione')[]>();
  readonly salva = output<void>();
  readonly annulla = output<void>();
}
