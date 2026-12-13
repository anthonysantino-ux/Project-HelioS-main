using System.ComponentModel.DataAnnotations.Schema;
using Microsoft.EntityFrameworkCore;

namespace Helios.Backend;

// Nomi, tipi e chiavi corrispondono allo schema in postgres/migrazioni/.
[Table("misure_inverter", Schema = "misure")]
[PrimaryKey(nameof(IdInverter), nameof(Inizio))]
public class MisuraInverter
{
    [Column("id_inverter")] public string IdInverter { get; set; } = "";
    [Column("inizio")] public DateTimeOffset Inizio { get; set; }
    [Column("fine")] public DateTimeOffset Fine { get; set; }
    [Column("id_impianto")] public string IdImpianto { get; set; } = "";
    [Column("potenza_ac_w")] public decimal PotenzaAcW { get; set; }
    [Column("energia_ac_totale_wh")] public decimal EnergiaAcTotaleWh { get; set; }
    [Column("energia_ac_intervallo_wh")] public decimal EnergiaAcIntervalloWh { get; set; }
}

[Table("rendiconti_mensili", Schema = "economico")]
[PrimaryKey(nameof(Pod), nameof(Mese))]
public class RendicontoMensile
{
    [Column("pod")] public string Pod { get; set; } = "";
    [Column("id_socio")] public string IdSocio { get; set; } = "";
    [Column("mese")] public DateOnly Mese { get; set; }
    [Column("prelievo_kwh")] public decimal Prelievo { get; set; }
    [Column("condivisa_attribuita_kwh")] public decimal QuotaBuby { get; set; }
    [Column("beneficio_stimato_eur")] public decimal Beneficio { get; set; }
}

[Table("previsioni", Schema = "analytics")]
[PrimaryKey(nameof(Tipo), nameof(Soggetto))]
public class Previsione
{
    [Column("tipo")] public string Tipo { get; set; } = "";
    [Column("soggetto")] public string Soggetto { get; set; } = "";
    [Column("mese")] public DateOnly Mese { get; set; }
    [Column("energia_kwh")] public decimal Energia { get; set; }
    [Column("quota_buby_kwh")] public decimal? Quota { get; set; }
    [Column("calcolata_il")] public DateTimeOffset CalcolataIl { get; set; }
}
