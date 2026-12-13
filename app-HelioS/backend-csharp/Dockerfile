FROM mcr.microsoft.com/dotnet/sdk:10.0 AS build
COPY --from=contratti / /src/proto/
WORKDIR /src/app-HelioS/backend-csharp
COPY Helios.Backend.csproj .
RUN dotnet restore
COPY . .
RUN dotnet publish -c Release -o /out --no-restore

FROM mcr.microsoft.com/dotnet/aspnet:10.0
WORKDIR /app
COPY --from=build /out .
ENV ASPNETCORE_HTTP_PORTS=8080
USER $APP_UID
EXPOSE 8080
ENTRYPOINT ["dotnet", "Helios.Backend.dll"]
