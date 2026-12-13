using System.Net.Http.Headers;
using System.Text;
using Grpc.Core;

namespace Helios.Backend;

internal static class AccessoDemo
{
    // Account locali mostrati dai due portali del prototipo.
    private static string Profilo(ServerCallContext context)
    {
        var valore = context.RequestHeaders.GetValue("authorization");
        if (AuthenticationHeaderValue.TryParse(valore, out var header)
            && header.Scheme.Equals("Basic", StringComparison.OrdinalIgnoreCase)
            && header.Parameter is string parametro)
        {
            try
            {
                return Encoding.UTF8.GetString(Convert.FromBase64String(parametro)) switch
                {
                    "impresa:soci-demo" => "SOC001",
                    "famiglia:soci-demo" => "SOC002",
                    "ente:soci-demo" => "SOC010",
                    "anna:interno-demo" or "luca:interno-demo" or "sara:interno-demo" => "personale",
                    _ => throw CredenzialiNonValide()
                };
            }
            catch (FormatException) { throw CredenzialiNonValide(); }
        }
        throw CredenzialiNonValide();
    }

    private static RpcException CredenzialiNonValide() =>
        new(new Status(StatusCode.Unauthenticated, "Credenziali demo richieste."));

    public static string Socio(ServerCallContext context)
    {
        var profilo = Profilo(context);
        if (profilo == "personale")
            throw new RpcException(new Status(StatusCode.PermissionDenied, "Accesso riservato ai soci."));
        return profilo;
    }

    public static void Personale(ServerCallContext context)
    {
        if (Profilo(context) != "personale")
            throw new RpcException(new Status(StatusCode.PermissionDenied, "Accesso riservato al personale."));
    }
}
