using System.Globalization;
using Grpc.Core;
using Helios.V1;
using Microsoft.EntityFrameworkCore;

namespace Helios.Backend;

public class PortaleSoci(DbPortaleSoci db)
    : PortaleSociService.PortaleSociServiceBase
{
    public override async Task<LeggiMisureImpiantiResponse> LeggiMisureImpianti(
        LeggiMisureImpiantiRequest richiesta, ServerCallContext context)
    {
        AccessoDemo.Socio(context);
        if (richiesta.Limite is < 1 or > 100)
            throw new RpcException(new Status(StatusCode.InvalidArgument, "Limite da 1 a 100."));

        var righe = await db.MisureInverter.OrderByDescending(m => m.Fine)
            .ThenBy(m => m.IdInverter).Take((int)richiesta.Limite).ToListAsync(context.CancellationToken);
        var risposta = new LeggiMisureImpiantiResponse();
        risposta.Misure.AddRange(righe.Select(m => new LetturaInverter {
            IdInverter = m.IdInverter, Istante = m.Fine.UtcDateTime.ToString("O"),
            PotenzaAcW = (double)m.PotenzaAcW
        }));
        return risposta;
    }

    public override async Task<LeggiAndamentoResponse> LeggiAndamento(
        LeggiAndamentoRequest richiesta, ServerCallContext context)
    {
        var socio = AccessoDemo.Socio(context);
        if (richiesta.IdSocioDemo != socio)
            throw new RpcException(new Status(StatusCode.PermissionDenied, "Rendiconto di un altro socio."));

        var oggi = DateTime.UtcNow;
        var meseCorrente = new DateOnly(oggi.Year, oggi.Month, 1);
        var inizio = meseCorrente.AddMonths(-12);
        var storico = await db.Rendiconti.Where(r => r.IdSocio == socio && r.Mese >= inizio && r.Mese < meseCorrente)
            .GroupBy(r => r.Mese).OrderBy(g => g.Key)
            .Select(g => new { Mese = g.Key, Prelievo = g.Sum(r => r.Prelievo),
                Quota = g.Sum(r => r.QuotaBuby), Beneficio = g.Sum(r => r.Beneficio) })
            .ToListAsync(context.CancellationToken);

        var risposta = new LeggiAndamentoResponse();
        risposta.Storico.AddRange(storico.Select(r => new RendicontoSocio {
            Mese = r.Mese.ToString("yyyy-MM", CultureInfo.InvariantCulture),
            PrelievoKwh = (double)r.Prelievo, QuotaBubyKwh = (double)r.Quota,
            BeneficioStimatoEur = (double)r.Beneficio
        }));
        var previsione = await db.Previsioni.SingleOrDefaultAsync(
            p => p.Tipo == "consumo" && p.Soggetto == socio, context.CancellationToken);
        if (previsione != null)
        {
            var valore = new PrevisioneMensile {
                Mese = previsione.Mese.ToString("yyyy-MM", CultureInfo.InvariantCulture),
                PrelievoKwh = (double)previsione.Energia,
                CalcolataIl = previsione.CalcolataIl.UtcDateTime.ToString("O")
            };
            if (previsione.Quota is decimal quota) valore.QuotaBubyKwh = (double)quota;
            risposta.Previsioni.Add(valore);
        }
        return risposta;
    }
}
