import { SessioneAccesso } from '../../accesso/sessione-accesso';
import { inject, Injectable } from '@angular/core';
import { createClient } from '@connectrpc/connect';
import { createGrpcWebTransport } from '@connectrpc/connect-web';
import { from, map } from 'rxjs';
import { PortaleSociService } from '../../generated/helios/v1/helios_pb';

export interface CostiMensili {
  mese: string;
  prelievo: number;
  prezzo_kwh: number;
}

export interface MeseRisparmio extends CostiMensili {
  quota_mese_eur?: number | null;
  quota_annua_eur?: number | null;
  rimborso_buby_eur: number;
}

export interface BaseSimulazione {
  sottoscrizione: string;
  mesi: MeseRisparmio[];
}

export interface Misura {
  id_inverter: string;
  istante: string;
  potenza_ac_w: number;
}

export interface FasciaConsumo {
  ora: number;
  media_kwh: number;
}

export interface ConsumiRecenti {
  prezzo_kwh: number;
  giorni: { data: string; prelievo: number; condivisa: number }[];
  profilo: FasciaConsumo[];
}

@Injectable({ providedIn: 'root' })
export class LettureEConsumiService {
  private readonly sessione = inject(SessioneAccesso);
  private readonly client = createClient(PortaleSociService, createGrpcWebTransport({
    baseUrl: window.location.origin,
  }));

  ultimeMisureImpianti(limite: number) {
    return from(this.client.leggiMisureImpianti({ limite }, { timeoutMs: 6000, headers: this.sessione.intestazioni() })).pipe(
      map(risposta => risposta.misure.map(m => ({
        id_inverter: m.idInverter, istante: m.istante, potenza_ac_w: m.potenzaAcW,
      }))),
    );
  }

  andamento(idSocioDemo: string, signal: AbortSignal) {
    return from(this.client.leggiAndamento({ idSocioDemo }, { signal, timeoutMs: 6000, headers: this.sessione.intestazioni() }));
  }
}
