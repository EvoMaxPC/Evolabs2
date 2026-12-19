using Evo.Core.Actions;
using Evo.Core.Confirmation;
using Evo.Core.Enums;
using Evo.Core.Models;
using Evo.Core.Restore;
using Evo.Core.System;
using Evo.Catalog.Model;
using Evo.Detection;
using Evo.Detection.Model;
using Evo.Testing;
using Xunit;

namespace Evo.App.Tests;

public class BcdAppTests
{
    private const int TestBuild = 26100;

    private static FakeSystemEnvironment ClientEnv() => FakeSystemEnvironment.Win11_24H2_Client();

    private static CompatibilityResult SupportedResult(int build = TestBuild) => new()
    {
        Status = CompatibilityStatus.Supported,
        Build = build,
        Ubr = 3915,
        EditionId = "Professional",
        InstallationType = "Client",
        Architecture = "x64",
    };

    private static CapabilityDefinition BcdCapability(string id) => new()
    {
        Id = id,
        Name = $"Capacidad {id}",
        Description = $"Descripción de {id}",
        SectionId = 1,
        Risk = RiskLevel.Safe,
        SecurityImpact = Evo.Core.Enums.SecurityImpact.Neutral,
        Privilege = PrivilegeLevel.User,
        Restore = RestoreLevel.SessionUndo,
        Reversibility = Evo.Core.Enums.Reversibility.Reversible,
        Confirmation = ConfirmationType.None,
        State = CapabilityState.Implemented,
        SupportedBuilds = [TestBuild],
        Actions =
        [
            new BcdAction
            {
                Order = 1,
                Description = "Set safeboot minimal",
                Element = "safeboot",
                Operation = BcdOperation.Set,
                Value = "minimal",
            },
        ],
    };

    [Fact]
    public async Task Aplicar_AccionBcd_ConFake_MutaYDeshaceHastaElEstadoOriginal()
    {
        var bcd = new FakeBcdAccessor().Seed("safeboot", "network");
        var caps = new List<CapabilityDefinition> { BcdCapability("test.bcd") };
        var vm = MainViewModel.CreateForTest(
            ClientEnv(),
            SupportedResult(),
            caps,
            new FakeConfirmationProvider { Approve = true },
            new FakeRestorePointService { Available = true },
            new FakeCommandRunner(),
            new FakeRegistryAccessor(),
            new FakeServiceAccessor(),
            bcd);

        var cap = Assert.Single(vm.Sections.SelectMany(s => s.Capabilities).Where(c => c.Id == "test.bcd"));

        var applied = await vm.ApplyAsync(cap);
        Assert.Equal("minimal", bcd.GetValue("{current}", "safeboot"));
        Assert.Equal(1, bcd.MutationCount);

        var undone = await vm.UndoAsync("test.bcd");
        Assert.Equal("network", bcd.GetValue("{current}", "safeboot"));
    }

    [Fact]
    public async Task Aplicar_AccionBcd_EstadoDevuelto_IndicaExitoYDryRun()
    {
        var bcd = new FakeBcdAccessor().Seed("{current}", "safeboot", "network");
        var caps = new List<CapabilityDefinition> { BcdCapability("test.bcd.estado") };
        var vm = MainViewModel.CreateForTest(
            ClientEnv(),
            SupportedResult(),
            caps,
            new FakeConfirmationProvider { Approve = true },
            new FakeRestorePointService { Available = true },
            new FakeCommandRunner(),
            new FakeRegistryAccessor(),
            new FakeServiceAccessor(),
            bcd);

        var cap = Assert.Single(vm.Sections.SelectMany(s => s.Capabilities).Where(c => c.Id == "test.bcd.estado"));

        var applied = await vm.ApplyAsync(cap);
        // Verifica estado devuelto por ApplyAsync, no solo el fake
        Assert.True(applied.HasResults);
        Assert.Contains("[Execute] test.bcd.estado", applied.ResultsText);
        Assert.Contains("Éxito: 1", applied.ResultsText);
        Assert.Contains("Bcd:1:", applied.ResultsText);
        Assert.Equal("minimal", bcd.GetValue("{current}", "safeboot"));
        Assert.Equal(1, bcd.MutationCount);

        var undone = await vm.UndoAsync("test.bcd.estado");
        Assert.True(undone.HasResults);
        Assert.Contains("Se deshizo: 1 cambio(s) de test.bcd.estado", undone.ResultsText);
        Assert.Equal("network", bcd.GetValue("{current}", "safeboot"));
    }
}
