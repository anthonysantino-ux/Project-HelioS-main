using System.Globalization;
using Grpc.Core;
using Helios.V1;
using Microsoft.EntityFrameworkCore;

namespace Helios.Backend;

public class PortaleInterno(DbPortaleInterno db) : PortaleInternoService.PortaleInternoServiceBase
{
    public override async Task<LeggiProduzionePrevistaResponse> LeggiProduzionePrevista(
        LeggiProduzionePrevistaRequest richiesta, ServerCallContext context)
    {
        AccessoDemo.Personale(context);
        var righe = await db.Previsioni.Where(p => p.Tipo == "produzione")
            .OrderBy(p => p.Soggetto).ToListAsync(context.CancellationToken);
        var risposta = new LeggiProduzionePrevistaResponse();
        risposta.Impianti.AddRange(righe.Select(p => new ProduzionePrevista {
            IdImpianto = p.Soggetto, Mese = p.Mese.ToString("yyyy-MM", CultureInfo.InvariantCulture),
            EnergiaKwh = (double)p.Energia, CalcolataIl = p.CalcolataIl.UtcDateTime.ToString("O")
        }));
        return risposta;
    }
}
