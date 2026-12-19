using Evo.Catalog;
using Evo.Catalog.Model;
using Evo.Core.Actions;
using Evo.Core.Enums;
using Evo.Core.Models;
using Evo.Detection;
using Evo.Engine;
using Evo.Engine.Execution;
using Evo.Engine.Executors;
using Evo.Testing;
using Xunit;

namespace Evo.Engine.Tests;

/// <summary>Pruebas de las dos capacidades shell del catálogo real (§14 y §8).</summary>
public sealed class ShellRefreshCatalogTests
{
    private static CapabilityDefinition Load(string id)
    {
        var dir = Path.Combine(AppContext.BaseDirectory, "capabilities");
        var all = new CatalogLoader().LoadDirectory(dir).SelectMany(d => d.Capabilities).ToList();
        return all.Single(c => c.Id == id);
    }

    private static EngineCoordinator MakeCoordinator(FakeSystemEnvironment env, FakeShellAccessor shell, FakeConfirmationProvider confirmations, FakeRestorePointService restorePoints, out FakeRegistryAccessor registry)
    {
        registry = new FakeRegistryAccessor();
        var services = new FakeServiceAccessor();
        var tasks = new FakeTaskAccessor();
        var processes = new FakeProcessAccessor();
        var commands = new FakeCommandRunner();
        var bcd = new FakeBcdAccessor();
        var catalogPath = Path.Combine(AppContext.BaseDirectory, "catalog", "windows-releases.json");
        var releaseCatalog = Evo.Detection.Model.WindowsReleaseCatalog.LoadFromFile(catalogPath);
        var detector = new WindowsDetector(env, registry, releaseCatalog);
        var executors = new Evo.Engine.Executors.IActionExecutor[]
        {
            new Evo.Engine.Executors.RegistryActionExecutor(),
            new Evo.Engine.Executors.RegistryDeleteKeyExecutor(),
            new Evo.Engine.Executors.RegistryCreateKeyExecutor(),
            new Evo.Engine.Executors.ServiceActionExecutor(),
            new Evo.Engine.Executors.TaskActionExecutor(),
            new Evo.Engine.Executors.TaskCreateExecutor(),
            new Evo.Engine.Executors.ProcessActionExecutor(),
            new Evo.Engine.Executors.CommandActionExecutor(),
            new Evo.Engine.Executors.BcdActionExecutor(),
            new Evo.Engine.Executors.ShellActionExecutor(),
        };
        return new EngineCoordinator(env, detector, executors, catalog: [], restorePoints: restorePoints, confirmations: confirmations);
    }

    private static CapabilityContract ToContract(CapabilityDefinition d) => new()
    {
        Id = d.Id,
        Name = d.Name,
        Description = d.Description,
        SectionId = d.SectionId,
        Risk = d.Risk,
        SecurityImpact = d.SecurityImpact!.Value,
        Privilege = d.Privilege,
        Restore = d.Restore,
        Reversibility = d.Reversibility!.Value,
        Confirmation = d.Confirmation,
        State = d.State,
        Variants = d.Variants,
        ConflictsWith = d.ConflictsWith,
        DependsOn = d.DependsOn,
        SupportedBuilds = d.SupportedBuilds,
    };

    [Fact]
    public async Task ExplorerRestart_CatalogoReal_EjecutaConShell_ExitoYOrdenCalls()
    {
        var def = Load("repair.explorer-restart");
        Assert.Equal(CapabilityState.Implemented, def.State);
        var shell = new FakeShellAccessor();
        var env = FakeSystemEnvironment.Win11_24H2_Client().AsAdminElevated();
        var confirmations = new FakeConfirmationProvider();
        var restorePoints = new FakeRestorePointService();
        var coordinator = MakeCoordinator(env, shell, confirmations, restorePoints, out var registry);
        var contract = ToContract(def);
        var plan = TestHarness.Plan(contract, def.Actions);
        var context = new ActionContext
        {
            Registry = registry,
            Services = new FakeServiceAccessor(),
            Tasks = new FakeTaskAccessor(),
            Processes = new FakeProcessAccessor(),
            Commands = new FakeCommandRunner(),
            Mode = ExecutionMode.Execute,
            Journal = coordinator.Journal,
            CapabilityId = def.Id,
            Bcd = new FakeBcdAccessor(),
            Shell = shell,
        };
        var summary = await coordinator.ExecuteAsync(plan, ExecutionMode.Execute, context);
        Assert.False(summary.Aborted, summary.AbortedReason);
        Assert.Equal(new[] { "Stop:explorer:1", "Wait:1:00:00:05" }, shell.Calls);
    }

    [Fact]
    public async Task ShellRefresh_CatalogoReal_EjecutaConShell_ExitoYOrdenCalls()
    {
        var def = Load("startup.user-shell.refresh");
        Assert.Equal(CapabilityState.Implemented, def.State);
        var shell = new FakeShellAccessor();
        var env = FakeSystemEnvironment.Win11_24H2_Client();
        var confirmations = new FakeConfirmationProvider();
        var restorePoints = new FakeRestorePointService();
        var coordinator = MakeCoordinator(env, shell, confirmations, restorePoints, out var registry);
        var contract = ToContract(def);
        var plan = TestHarness.Plan(contract, def.Actions);
        var context = new ActionContext
        {
            Registry = registry,
            Services = new FakeServiceAccessor(),
            Tasks = new FakeTaskAccessor(),
            Processes = new FakeProcessAccessor(),
            Commands = new FakeCommandRunner(),
            Mode = ExecutionMode.Execute,
            Journal = coordinator.Journal,
            CapabilityId = def.Id,
            Bcd = new FakeBcdAccessor(),
            Shell = shell,
        };
        var summary = await coordinator.ExecuteAsync(plan, ExecutionMode.Execute, context);
        Assert.False(summary.Aborted, summary.AbortedReason);
        Assert.Equal(new[] { "Stop:ShellExperienceHost:1", "Stop:explorer:1", "Wait:1:00:00:05" }, shell.Calls);
    }

    [Fact]
    public async Task ShellRefresh_DryRun_SinLlamadas()
    {
        var def = Load("startup.user-shell.refresh");
        var shell = new FakeShellAccessor();
        var env = FakeSystemEnvironment.Win11_24H2_Client();
        var confirmations = new FakeConfirmationProvider();
        var restorePoints = new FakeRestorePointService();
        var coordinator = MakeCoordinator(env, shell, confirmations, restorePoints, out var registry);
        var contract = ToContract(def);
        var plan = TestHarness.Plan(contract, def.Actions);
        var context = new ActionContext
        {
            Registry = registry,
            Services = new FakeServiceAccessor(),
            Tasks = new FakeTaskAccessor(),
            Processes = new FakeProcessAccessor(),
            Commands = new FakeCommandRunner(),
            Mode = ExecutionMode.DryRun,
            Journal = coordinator.Journal,
            CapabilityId = def.Id,
            Bcd = new FakeBcdAccessor(),
            Shell = shell,
        };
        var summary = await coordinator.ExecuteAsync(plan, ExecutionMode.DryRun, context);
        Assert.False(summary.Aborted);
        Assert.Empty(shell.Calls);
    }

    [Fact]
    public async Task ExplorerRefresh_DryRun_SinLlamadas()
    {
        var def = Load("repair.explorer-restart");
        var shell = new FakeShellAccessor();
        var env = FakeSystemEnvironment.Win11_24H2_Client();
        var confirmations = new FakeConfirmationProvider();
        var restorePoints = new FakeRestorePointService();
        var coordinator = MakeCoordinator(env, shell, confirmations, restorePoints, out var registry);
        var contract = ToContract(def);
        var plan = TestHarness.Plan(contract, def.Actions);
        var context = new ActionContext
        {
            Registry = registry,
            Services = new FakeServiceAccessor(),
            Tasks = new FakeTaskAccessor(),
            Processes = new FakeProcessAccessor(),
            Commands = new FakeCommandRunner(),
            Mode = ExecutionMode.DryRun,
            Journal = coordinator.Journal,
            CapabilityId = def.Id,
            Bcd = new FakeBcdAccessor(),
            Shell = shell,
        };
        var summary = await coordinator.ExecuteAsync(plan, ExecutionMode.DryRun, context);
        Assert.False(summary.Aborted);
        Assert.Empty(shell.Calls);
    }

    [Fact]
    public async Task ShellRefresh_Elevado_SinRelanzar_Falla()
    {
        var def = Load("startup.user-shell.refresh");
        var shell = new FakeShellAccessor { IsElevated = true, AutoRelaunchExplorer = false, ExplorerStartsOnLaunch = false };
        var env = FakeSystemEnvironment.Win11_24H2_Client();
        var confirmations = new FakeConfirmationProvider();
        var restorePoints = new FakeRestorePointService();
        var coordinator = MakeCoordinator(env, shell, confirmations, restorePoints, out var registry);
        var contract = ToContract(def);
        var plan = TestHarness.Plan(contract, def.Actions);
        var context = new ActionContext
        {
            Registry = registry,
            Services = new FakeServiceAccessor(),
            Tasks = new FakeTaskAccessor(),
            Processes = new FakeProcessAccessor(),
            Commands = new FakeCommandRunner(),
            Mode = ExecutionMode.Execute,
            Journal = coordinator.Journal,
            CapabilityId = def.Id,
            Bcd = new FakeBcdAccessor(),
            Shell = shell,
        };
        var summary = await coordinator.ExecuteAsync(plan, ExecutionMode.Execute, context);
        Assert.True(summary.HasFailures);
        Assert.DoesNotContain(shell.Calls, c => c.StartsWith("Start:"));
    }

    [Fact]
    public async Task ExplorerRefresh_Elevado_SinRelanzar_Falla()
    {
        var def = Load("repair.explorer-restart");
        var shell = new FakeShellAccessor { IsElevated = true, AutoRelaunchExplorer = false, ExplorerStartsOnLaunch = false };
        var env = FakeSystemEnvironment.Win11_24H2_Client().AsAdminElevated();
        var confirmations = new FakeConfirmationProvider();
        var restorePoints = new FakeRestorePointService();
        var coordinator = MakeCoordinator(env, shell, confirmations, restorePoints, out var registry);
        var contract = ToContract(def);
        var plan = TestHarness.Plan(contract, def.Actions);
        var context = new ActionContext
        {
            Registry = registry,
            Services = new FakeServiceAccessor(),
            Tasks = new FakeTaskAccessor(),
            Processes = new FakeProcessAccessor(),
            Commands = new FakeCommandRunner(),
            Mode = ExecutionMode.Execute,
            Journal = coordinator.Journal,
            CapabilityId = def.Id,
            Bcd = new FakeBcdAccessor(),
            Shell = shell,
        };
        var summary = await coordinator.ExecuteAsync(plan, ExecutionMode.Execute, context);
        Assert.True(summary.HasFailures);
        Assert.DoesNotContain(shell.Calls, c => c.StartsWith("Start:"));
    }
}
