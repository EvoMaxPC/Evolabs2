using Evo.App;
using Evo.Core.Actions;
using Evo.Core.Enums;
using Evo.Catalog.Model;
using Evo.Detection;
using Evo.Detection.Model;
using Evo.Testing;
using Microsoft.Win32;
using Xunit;

namespace Evo.App.Tests;

/// <summary>
/// La UI debe mostrar el resultado completo del rollback: un cambio restaurado
/// no oculta otro fallido o irreversible, y un no-op no se confunde con "no hay nada".
/// </summary>
public sealed class RollbackReportingTests
{
    private const int TestBuild = 26100;
    private const string TestKey = @"Software\Evo\RollbackReporting";

    [Fact]
    public async Task Apply_AutomaticRollbackWithUnrestorable_ShowsOutcomeAndAction()
    {
        var capability = Capability(
            "cap.auto-unrestorable", irreversible: true,
            AllowedCommand(1), BlockedCommand(2));
        var vm = CreateVm(capability, new FakeRegistryAccessor());

        var result = await vm.ApplyAsync(Capabilidad(vm, capability.Id));

        Assert.Contains("RolledBackWithUnrestorable", result.ResultsText);
        Assert.Contains("No reversibles: 1", result.ResultsText);
        Assert.Contains("permanecen aplicados", result.ResultsText);
        Assert.Contains("Comando: sfc.exe /scannow", result.ResultsText);
    }

    [Fact]
    public async Task Apply_AutomaticRollbackFailure_ShowsOutcomeAndRestoreError()
    {
        var registry = new FakeRegistryAccessor();
        registry.Seed(RegistryHive.CurrentUser, TestKey, "A", 1);
        registry.ResetSetValueCounter();
        registry.OnSetValue = call =>
        {
            if (call == 2) throw new InvalidOperationException("fallo de restauración simulado");
        };
        var capability = Capability(
            "cap.auto-failed", irreversible: true,
            SetDword(1, "A", "10"), BlockedCommand(2));
        var vm = CreateVm(capability, registry);

        var result = await vm.ApplyAsync(Capabilidad(vm, capability.Id));

        Assert.Contains("RollbackFailed", result.ResultsText);
        Assert.Contains("Fallidos: 1", result.ResultsText);
        Assert.Contains("fallo de restauración simulado", result.ResultsText);
        Assert.Equal(10, LeeDWord(registry, "A"));
    }

    [Fact]
    public async Task Undo_MixedRestoredAndFailed_ShowsBothAndPreservesRetry()
    {
        var registry = new FakeRegistryAccessor();
        registry.Seed(RegistryHive.CurrentUser, TestKey, "A", 1);
        registry.Seed(RegistryHive.CurrentUser, TestKey, "B", 2);
        var capability = Capability(
            "cap.manual-mixed-failed", irreversible: false,
            SetDword(1, "A", "10"), SetDword(2, "B", "20"));
        var vm = CreateVm(capability, registry);
        var view = Capabilidad(vm, capability.Id);
        await vm.ApplyAsync(view);
        Assert.Equal(10, LeeDWord(registry, "A"));
        Assert.Equal(20, LeeDWord(registry, "B"));

        registry.ResetSetValueCounter();
        registry.OnSetValue = call =>
        {
            // LIFO: B se intenta primero y falla; A se restaura después.
            if (call == 1) throw new InvalidOperationException("fallo de restauración B");
        };
        var result = await vm.UndoAsync(capability.Id);

        Assert.Contains("Se deshizo: 1 cambio(s)", result.ResultsText);
        Assert.Contains("Fallo al deshacer", result.ResultsText);
        Assert.Contains("Fallidos: 1", result.ResultsText);
        Assert.Contains("fallo de restauración B", result.ResultsText);
        Assert.Equal(1, LeeDWord(registry, "A"));
        Assert.Equal(20, LeeDWord(registry, "B"));

        registry.OnSetValue = null;
        await vm.UndoAsync(capability.Id);
        Assert.Equal(2, LeeDWord(registry, "B"));
    }

    [Fact]
    public async Task Undo_OnlyNotReversible_DoesNotSayNothingToUndo()
    {
        var capability = Capability(
            "cap.manual-unrestorable", irreversible: true, AllowedCommand(1));
        var vm = CreateVm(capability, new FakeRegistryAccessor());
        await vm.ApplyAsync(Capabilidad(vm, capability.Id));

        var result = await vm.UndoAsync(capability.Id);

        Assert.Contains("No reversibles: 1", result.ResultsText);
        Assert.Contains("permanecen aplicados", result.ResultsText);
        Assert.Contains("Comando: sfc.exe /scannow", result.ResultsText);
        Assert.DoesNotContain("No hay nada para deshacer", result.ResultsText);
    }

    [Fact]
    public async Task Undo_MixedRestoredAndNotReversible_ShowsWarning()
    {
        var registry = new FakeRegistryAccessor();
        registry.Seed(RegistryHive.CurrentUser, TestKey, "A", 1);
        var capability = Capability(
            "cap.manual-mixed-unrestorable", irreversible: true,
            SetDword(1, "A", "10"), AllowedCommand(2));
        var vm = CreateVm(capability, registry);
        await vm.ApplyAsync(Capabilidad(vm, capability.Id));

        var result = await vm.UndoAsync(capability.Id);

        Assert.Contains("Se deshizo: 1 cambio(s)", result.ResultsText);
        Assert.Contains("No reversibles: 1", result.ResultsText);
        Assert.Contains("permanecen aplicados", result.ResultsText);
        Assert.Contains("Comando: sfc.exe /scannow", result.ResultsText);
        Assert.Equal(1, LeeDWord(registry, "A"));
    }

    [Fact]
    public async Task AppendError_AfterRollback_PreservesPreviousReport()
    {
        var capability = Capability(
            "cap.error-history", irreversible: true, AllowedCommand(1));
        var vm = CreateVm(capability, new FakeRegistryAccessor());
        await vm.ApplyAsync(Capabilidad(vm, capability.Id));
        await vm.UndoAsync(capability.Id);
        var report = vm.ResultsText;

        vm.AppendError(new InvalidOperationException("fallo de interfaz simulado"));

        Assert.StartsWith(report, vm.ResultsText, StringComparison.Ordinal);
        Assert.Contains("Error: fallo de interfaz simulado", vm.ResultsText);
        Assert.Contains("No reversibles: 1", vm.ResultsText);
    }

    private static MainViewModel CreateVm(
        CapabilityDefinition capability, FakeRegistryAccessor registry) =>
        MainViewModel.CreateForTest(
            FakeSystemEnvironment.Win11_24H2_Client(),
            new CompatibilityResult
            {
                Status = CompatibilityStatus.Supported,
                Build = TestBuild,
                Ubr = 3915,
                EditionId = "Professional",
                InstallationType = "Client",
                Architecture = "x64",
            },
            [capability],
            new FakeConfirmationProvider { Approve = true, TypeExactName = true },
            new FakeRestorePointService { Available = true },
            new FakeCommandRunner(),
            registry,
            new FakeServiceAccessor());

    private static CapabilityDefinition Capability(
        string id, bool irreversible, params CapabilityAction[] actions) => new()
    {
        Id = id,
        Name = id,
        Description = id,
        SectionId = 1,
        Risk = irreversible ? RiskLevel.High : RiskLevel.Safe,
        SecurityImpact = Evo.Core.Enums.SecurityImpact.Neutral,
        Privilege = PrivilegeLevel.User,
        Restore = irreversible ? RestoreLevel.None : RestoreLevel.SessionUndo,
        Reversibility = irreversible ? Reversibility.Irreversible : Reversibility.Reversible,
        Confirmation = irreversible
            ? ConfirmationType.SummaryAndRestorePoint
            : ConfirmationType.None,
        State = CapabilityState.Implemented,
        SupportedBuilds = [TestBuild],
        Actions = actions,
    };

    private static CapabilityViewModel Capabilidad(MainViewModel vm, string id) =>
        Assert.Single(vm.Sections.SelectMany(s => s.Capabilities), c => c.Id == id);

    private static RegistryAction SetDword(int order, string name, string value) => new()
    {
        Order = order,
        Description = $"Set {name}={value}",
        Hive = RegistryHiveKind.CurrentUser,
        KeyPath = TestKey,
        ValueName = name,
        Operation = RegistryOperation.Set,
        ValueType = RegistryValueType.DWord,
        Value = value,
    };

    private static CommandAction AllowedCommand(int order) => new()
    {
        Order = order,
        Description = "comando allowlisted",
        FileName = "sfc.exe",
        Arguments = ["/scannow"],
    };

    private static CommandAction BlockedCommand(int order) => new()
    {
        Order = order,
        Description = "fallo posterior simulado",
        FileName = "whoami.exe",
        Arguments = [],
    };

    private static int? LeeDWord(FakeRegistryAccessor registry, string name) =>
        (int?)registry.GetValue(RegistryHive.CurrentUser, TestKey, name);
}
