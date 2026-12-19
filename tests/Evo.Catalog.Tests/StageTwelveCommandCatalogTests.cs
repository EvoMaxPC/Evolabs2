using System.Text.Json;
using Evo.Catalog;
using Evo.Catalog.Model;
using Evo.Core.Actions;
using Evo.Core.Enums;
using Xunit;

namespace Evo.Catalog.Tests;

public sealed class StageTwelveCommandCatalogTests
{
    private static CapabilityDefinition Load(string id)
    {
        var dir = Path.Combine(AppContext.BaseDirectory, "capabilities");
        var all = new CatalogLoader().LoadDirectory(dir).SelectMany(d => d.Capabilities).ToList();
        return all.Single(c => c.Id == id);
    }

    [Fact]
    public void NetworkReset_TieneLosDosComandosExactos()
    {
        var cap = Load("repair.network-configuration-reset");
        Assert.Equal(CapabilityState.Implemented, cap.State);
        Assert.Equal(2, cap.Actions.Count);
        var a1 = Assert.IsType<CommandAction>(cap.Actions[0]);
        Assert.Equal("netsh.exe", a1.FileName);
        Assert.Equal(new[] { "winsock", "reset" }, a1.Arguments);
        Assert.False(a1.IgnoreExitCode);
        Assert.Equal(new[] { 0 }, a1.AllowedExitCodes);
        Assert.Equal(300, a1.TimeoutSeconds);
        Assert.Equal(1, a1.Order);
        var a2 = Assert.IsType<CommandAction>(cap.Actions[1]);
        Assert.Equal("netsh.exe", a2.FileName);
        Assert.Equal(new[] { "int", "ip", "reset" }, a2.Arguments);
        Assert.False(a2.IgnoreExitCode);
        Assert.Equal(new[] { 0 }, a2.AllowedExitCodes);
        Assert.Equal(300, a2.TimeoutSeconds);
        Assert.Equal(2, a2.Order);
    }

    [Fact]
    public void StoreReset_TieneWsresetConTimeoutDe300()
    {
        var cap = Load("repair.microsoft-store-reset");
        Assert.Equal(CapabilityState.Implemented, cap.State);
        Assert.Single(cap.Actions);
        var a = Assert.IsType<CommandAction>(cap.Actions[0]);
        Assert.Equal("wsreset.exe", a.FileName);
        Assert.Equal(new[] { "-i" }, a.Arguments);
        Assert.False(a.IgnoreExitCode);
        Assert.Equal(new[] { 0 }, a.AllowedExitCodes);
        Assert.Equal(300, a.TimeoutSeconds);
        Assert.Equal(1, a.Order);
    }

    [Fact]
    public void NtpFix_EstadoYAccionesCoinciden()
    {
        var cap = Load("repair.ntp-fix");
        // NTP_IMPLEMENTED = True en esta etapa
        Assert.Equal(CapabilityState.Implemented, cap.State);
        Assert.Equal(5, cap.Actions.Count);
        var s1 = Assert.IsType<ServiceAction>(cap.Actions[0]);
        Assert.Equal("w32time", s1.ServiceName);
        Assert.Equal(ServiceOperation.Start, s1.Operation);
        Assert.Equal(1, s1.Order);
        var c2 = Assert.IsType<CommandAction>(cap.Actions[1]);
        Assert.Equal("w32tm.exe", c2.FileName);
        Assert.Equal(new[] { "/config", "/update", "/manualpeerlist:pool.ntp.org,0x8", "/syncfromflags:MANUAL" }, c2.Arguments);
        Assert.Equal(2, c2.Order);
        Assert.Equal(120, c2.TimeoutSeconds);
        var s3 = Assert.IsType<ServiceAction>(cap.Actions[2]);
        Assert.Equal("w32time", s3.ServiceName);
        Assert.Equal(ServiceOperation.Stop, s3.Operation);
        Assert.Equal(3, s3.Order);
        var s4 = Assert.IsType<ServiceAction>(cap.Actions[3]);
        Assert.Equal("w32time", s4.ServiceName);
        Assert.Equal(ServiceOperation.Start, s4.Operation);
        Assert.Equal(4, s4.Order);
        var c5 = Assert.IsType<CommandAction>(cap.Actions[4]);
        Assert.Equal("w32tm.exe", c5.FileName);
        Assert.Equal(new[] { "/resync" }, c5.Arguments);
        Assert.Equal(5, c5.Order);
        Assert.Equal(120, c5.TimeoutSeconds);
    }

    [Fact]
    public void ExplorerRestart_AhoraImplementedConShell()
    {
        var cap = Load("repair.explorer-restart");
        Assert.Equal(CapabilityState.Implemented, cap.State); // DESVIACIÓN etapa 17: Specified→Implemented (shell ExplorerRefresh)
        var shell = Assert.IsType<Evo.Core.Actions.ShellAction>(Assert.Single(cap.Actions));
        Assert.Equal("ExplorerRefresh", shell.Operation);
        Assert.Contains("Acción shell ExplorerRefresh:", cap.TechnicalNote);
    }

    [Fact]
    public void SafeMode_SigueSpecifiedSinAcciones()
    {
        var cap = Load("repair.safe-mode");
        Assert.Equal(CapabilityState.Specified, cap.State);
        Assert.Empty(cap.Actions);
        Assert.Contains("NO EXPRESABLE:", cap.TechnicalNote);
    }

    [Fact]
    public void NingunaNotaTecnicaDicePendienteDeAdr0005()
    {
        var dir = Path.Combine(AppContext.BaseDirectory, "capabilities");
        var all = new CatalogLoader().LoadDirectory(dir).SelectMany(d => d.Capabilities).ToList();
        foreach (var cap in all)
        {
            // Solo la frase de comandos, no la de gestion de paquetes
            Assert.DoesNotContain("Requiere acción de comando del motor (ADR-0005, pendiente)", cap.TechnicalNote ?? "");
            Assert.DoesNotContain("Requiere acción de comando del motor (ADR-0005, pendiente)", cap.Description ?? "");
        }
    }

    [Fact]
    public void NtpFixYNtpServersEstanEnConflictoSimetrico()
    {
        var ntpFix = Load("repair.ntp-fix");
        var ntpServers = Load("system.time.ntp-servers");
        Assert.Contains("system.time.ntp-servers", ntpFix.ConflictsWith);
        Assert.Contains("repair.ntp-fix", ntpServers.ConflictsWith);
    }

    [Fact]
    public void LosComandosNuevosEstanEnLaListaPermitida()
    {
        var ids = new[] { "repair.network-configuration-reset", "repair.microsoft-store-reset", "repair.ntp-fix" };
        var allowlist = CommandAllowlist.Default;
        foreach (var id in ids)
        {
            var cap = Load(id);
            if (cap.State != CapabilityState.Implemented) continue;
            foreach (var action in cap.Actions.OfType<CommandAction>())
            {
                Assert.True(allowlist.IsAllowed(action.FileName, action.Arguments),
                    $"Comando no permitido: {action.FileName} {string.Join(' ', action.Arguments)} en {id}");
            }
        }
    }
}
