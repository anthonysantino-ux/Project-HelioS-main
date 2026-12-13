using Helios.Backend;
using Microsoft.EntityFrameworkCore;
using Npgsql;

var builder = WebApplication.CreateBuilder(args);

// Le credenziali arrivano dal Compose; il builder gestisce i caratteri speciali.
// Ogni portale usa il proprio ruolo PostgreSQL, con i permessi definiti nel database.
string Obbligatoria(string chiave) =>
    builder.Configuration[chiave] is { Length: > 0 } valore
        ? valore
        : throw new InvalidOperationException($"Variabile d'ambiente mancante: {chiave}");

string Connessione(string utente, string password) => new NpgsqlConnectionStringBuilder
{
    Host = Obbligatoria("PGHOST"),
    Database = Obbligatoria("PGDATABASE"),
    Username = Obbligatoria(utente),
    Password = Obbligatoria(password),
    MaxPoolSize = 5,
    Timeout = 5,
    CommandTimeout = 15,
}.ConnectionString;

var connessioneSoci = Connessione("PORTALE_SOCI_USER", "PORTALE_SOCI_PASSWORD");
var connessioneInterno = Connessione("PORTALE_INTERNO_USER", "PORTALE_INTERNO_PASSWORD");

builder.Services.AddDbContext<DbPortaleSoci>(options => options
    .UseNpgsql(connessioneSoci)
    .UseQueryTrackingBehavior(QueryTrackingBehavior.NoTracking));
builder.Services.AddDbContext<DbPortaleInterno>(options => options
    .UseNpgsql(connessioneInterno)
    .UseQueryTrackingBehavior(QueryTrackingBehavior.NoTracking));
builder.Services.AddGrpc();
var app = builder.Build();
app.UseGrpcWeb();
app.MapGrpcService<PortaleSoci>().EnableGrpcWeb();
app.MapGrpcService<PortaleInterno>().EnableGrpcWeb();
app.Run();
