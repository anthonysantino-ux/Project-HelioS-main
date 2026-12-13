using Microsoft.EntityFrameworkCore;

namespace Helios.Backend;

// Ogni portale si collega con il proprio ruolo del database: è il database
// stesso a far rispettare i permessi dell'art. 9 (dati di comunità solo ai soci).
// Un DbContext per richiesta. Lo schema resta gestito dal file SQL condiviso.
public abstract class HeliosDb(DbContextOptions options) : DbContext(options)
{
    public DbSet<Previsione> Previsioni => Set<Previsione>();
    public DbSet<MisuraInverter> MisureInverter => Set<MisuraInverter>();
    public DbSet<RendicontoMensile> Rendiconti => Set<RendicontoMensile>();
}

public class DbPortaleSoci(DbContextOptions<DbPortaleSoci> options) : HeliosDb(options);

public class DbPortaleInterno(DbContextOptions<DbPortaleInterno> options) : HeliosDb(options);
