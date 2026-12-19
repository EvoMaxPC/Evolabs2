using Evo.Core.Actions;
using Evo.Core.System;
using Evo.Engine.Execution;
using Evo.Engine.Executors;
using Evo.Engine.Undo;
using Evo.Testing;
using Xunit;

namespace Evo.Engine.Tests;

public sealed class ShellActionTests
{
    private static ShellAction ShellRefreshAction(int order = 1) => new()
    {
        Order = order,
        Description = "shell refresh",
        Operation = "ShellRefresh",
    };

    private static ShellAction ExplorerRefreshAction(int order = 1) => new()
    {
        Order = order,
        Description = "explorer refresh",
        Operation = "ExplorerRefresh",
    };

    private static ActionContext ContextFor(FakeShellAccessor shell, UndoJournal journal, ExecutionMode mode = ExecutionMode.Execute) => new()
    {
        Registry = new FakeRegistryAccessor(),
        Services = new FakeServiceAccessor(),
        Tasks = new FakeTaskAccessor(),
        Processes = new FakeProcessAccessor(),
        Commands = new FakeCommandRunner(),
        Mode = mode,
        Journal = journal,
        CapabilityId = "test",
        Shell = shell,
    };

    private static IUndoContext UndoCtx(FakeShellAccessor shell) => new UndoContext(
        new FakeRegistryAccessor(),
        new FakeServiceAccessor(),
        new FakeTaskAccessor(),
        new FakeProcessAccessor(),
        new FakeCommandRunner(),
        dryRun: false,
        bcd: null);

    [Fact]
    public async Task Shell_NoElevado_WindowsRelanza_ShellRefresh_Exito_SinStart()
    {
        var shell = new FakeShellAccessor();
        var journal = new UndoJournal();
        var executor = new ShellActionExecutor();
        var action = ShellRefreshAction();

        var result = await executor.ExecuteAsync(action, ContextFor(shell, journal));

        Assert.True(result.Success);
        Assert.True(result.Applied);
        Assert.Single(journal.Entries);
        Assert.Equal(new[] { "Stop:ShellExperienceHost:1", "Stop:explorer:1", "Wait:1:00:00:05" }, shell.Calls);
        Assert.DoesNotContain(shell.Calls, c => c.StartsWith("Start:"));
    }

    [Fact]
    public async Task Shell_NoElevado_WindowsNoRelanza_StartYWait15_Exito()
    {
        var shell = new FakeShellAccessor { AutoRelaunchExplorer = false };
        var journal = new UndoJournal();
        var executor = new ShellActionExecutor();
        var action = ShellRefreshAction();

        var result = await executor.ExecuteAsync(action, ContextFor(shell, journal));

        Assert.True(result.Success);
        Assert.True(result.Applied);
        Assert.Equal(new[]
        {
            "Stop:ShellExperienceHost:1",
            "Stop:explorer:1",
            "Wait:1:00:00:05",
            "Start:1",
            "Wait:1:00:00:15",
        }, shell.Calls);
    }

    [Fact]
    public async Task Shell_NoElevado_ExplorerArrancaPeroShellNoAparece_Falla()
    {
        var shell = new FakeShellAccessor { AutoRelaunchExplorer = false, ExplorerStartsOnLaunch = false };
        var journal = new UndoJournal();
        var executor = new ShellActionExecutor();
        var action = ShellRefreshAction();

        var result = await executor.ExecuteAsync(action, ContextFor(shell, journal));

        Assert.False(result.Success);
        Assert.Empty(journal.Entries);
        Assert.Equal(new[]
        {
            "Stop:ShellExperienceHost:1",
            "Stop:explorer:1",
            "Wait:1:00:00:05",
            "Start:1",
            "Wait:1:00:00:15",
        }, shell.Calls);
    }

    [Fact]
    public async Task Shell_Elevado_YRelanza_NuncaStart_Exito()
    {
        var shell = new FakeShellAccessor { IsElevated = true };
        var journal = new UndoJournal();
        var executor = new ShellActionExecutor();
        var action = ShellRefreshAction();

        var result = await executor.ExecuteAsync(action, ContextFor(shell, journal));

        Assert.True(result.Success);
        Assert.DoesNotContain(shell.Calls, c => c.StartsWith("Start:"));
        Assert.Equal(new[] { "Stop:ShellExperienceHost:1", "Stop:explorer:1", "Wait:1:00:00:05" }, shell.Calls);
    }

    [Fact]
    public async Task Shell_Elevado_NoRelanza_Wait5YWait15_SinStart_FallaConMensaje()
    {
        var shell = new FakeShellAccessor { IsElevated = true, AutoRelaunchExplorer = false };
        var journal = new UndoJournal();
        var executor = new ShellActionExecutor();
        var action = ShellRefreshAction();

        var result = await executor.ExecuteAsync(action, ContextFor(shell, journal));

        Assert.False(result.Success);
        Assert.Contains("Windows no relanzó el Explorador y EVO no lo inicia desde un proceso elevado", result.ErrorMessage);
        Assert.Equal(new[]
        {
            "Stop:ShellExperienceHost:1",
            "Stop:explorer:1",
            "Wait:1:00:00:05",
            "Wait:1:00:00:15",
        }, shell.Calls);
        Assert.DoesNotContain(shell.Calls, c => c.StartsWith("Start:"));
        Assert.Empty(journal.Entries);
    }

    [Fact]
    public async Task Shell_ProcesoTerco_Falla_NoSigueNiArranca()
    {
        var shell = new FakeShellAccessor();
        shell.StubbornProcesses.Add("explorer");
        var journal = new UndoJournal();
        var executor = new ShellActionExecutor();
        var action = ShellRefreshAction();

        var result = await executor.ExecuteAsync(action, ContextFor(shell, journal));

        Assert.False(result.Success);
        Assert.Empty(journal.Entries);
        Assert.Equal(new[] { "Stop:ShellExperienceHost:1", "Stop:explorer:1" }, shell.Calls);
    }

    [Fact]
    public async Task Shell_Sesion0_Falla_YCallsVacio()
    {
        var shell = new FakeShellAccessor { CurrentSessionId = 0 };
        var journal = new UndoJournal();
        var executor = new ShellActionExecutor();
        var action = ShellRefreshAction();

        var result = await executor.ExecuteAsync(action, ContextFor(shell, journal));

        Assert.False(result.Success);
        Assert.Empty(shell.Calls);
        Assert.Empty(journal.Entries);
    }

    [Fact]
    public async Task Shell_DryRun_Exito_CallsVacio_SinDiario()
    {
        var shell = new FakeShellAccessor();
        var journal = new UndoJournal();
        var executor = new ShellActionExecutor();
        var action = ShellRefreshAction();

        var result = await executor.ExecuteAsync(action, ContextFor(shell, journal, ExecutionMode.DryRun));

        Assert.True(result.Success);
        Assert.False(result.Applied);
        Assert.Contains("would-refresh ShellRefresh en sesión 1", result.NewState);
        Assert.Empty(shell.Calls);
        Assert.Empty(journal.Entries);
    }

    [Fact]
    public async Task Shell_ShellNull_Falla_TambienEnDryRun()
    {
        var journal = new UndoJournal();
        var executor = new ShellActionExecutor();
        var action = ShellRefreshAction();

        var ctx = new ActionContext
        {
            Registry = new FakeRegistryAccessor(),
            Services = new FakeServiceAccessor(),
            Tasks = new FakeTaskAccessor(),
            Processes = new FakeProcessAccessor(),
            Commands = new FakeCommandRunner(),
            Mode = ExecutionMode.Execute,
            Journal = journal,
            CapabilityId = "test",
            Shell = null,
        };
        var result = await executor.ExecuteAsync(action, ctx);
        Assert.False(result.Success);
        Assert.Empty(journal.Entries);

        var journal2 = new UndoJournal();
        var ctx2 = new ActionContext
        {
            Registry = new FakeRegistryAccessor(),
            Services = new FakeServiceAccessor(),
            Tasks = new FakeTaskAccessor(),
            Processes = new FakeProcessAccessor(),
            Commands = new FakeCommandRunner(),
            Mode = ExecutionMode.DryRun,
            Journal = journal2,
            CapabilityId = "test",
            Shell = null,
        };
        var result2 = await executor.ExecuteAsync(action, ctx2);
        Assert.False(result2.Success);
        Assert.Empty(journal2.Entries);
    }

    [Fact]
    public async Task Shell_OperacionDesconocida_Falla_YCallsVacio()
    {
        var shell = new FakeShellAccessor();
        var journal = new UndoJournal();
        var executor = new ShellActionExecutor();
        var action = new ShellAction { Order = 1, Description = "x", Operation = "InvalidOp" };

        var result = await executor.ExecuteAsync(action, ContextFor(shell, journal));

        Assert.False(result.Success);
        Assert.Contains("Operación de shell no permitida", result.ErrorMessage);
        Assert.Empty(shell.Calls);
        Assert.Empty(journal.Entries);
    }

    [Fact]
    public async Task Shell_ProcesoNoCorriendo_SeToleraYSigue()
    {
        var shell = new FakeShellAccessor();
        shell.Running.RemoveAll(x => x.Name == "ShellExperienceHost" && x.SessionId == 1);
        var journal = new UndoJournal();
        var executor = new ShellActionExecutor();
        var action = ShellRefreshAction();

        var result = await executor.ExecuteAsync(action, ContextFor(shell, journal));

        Assert.True(result.Success);
        Assert.Equal(new[] { "Stop:ShellExperienceHost:1", "Stop:explorer:1", "Wait:1:00:00:05" }, shell.Calls);
    }

    [Fact]
    public async Task Shell_SoloSeParanProcesosDeSesionActual()
    {
        var shell = new FakeShellAccessor();
        var journal = new UndoJournal();
        var executor = new ShellActionExecutor();
        var action = ExplorerRefreshAction();

        var result = await executor.ExecuteAsync(action, ContextFor(shell, journal));

        Assert.True(result.Success);
        Assert.Equal(new[] { "Stop:explorer:1", "Wait:1:00:00:05" }, shell.Calls);
        Assert.Contains(shell.Running, x => x.Name == "explorer" && x.SessionId == 2);
    }

    [Fact]
    public async Task Shell_ThrowOnStop_FallaConMensaje_SinExcepcionQueEscape()
    {
        var shell = new FakeShellAccessor { ThrowOnStop = true };
        var journal = new UndoJournal();
        var executor = new ShellActionExecutor();
        var action = ShellRefreshAction();

        var result = await executor.ExecuteAsync(action, ContextFor(shell, journal));

        Assert.False(result.Success);
        Assert.Contains("Fallo simulado", result.ErrorMessage);
        Assert.Single(shell.Calls);
        Assert.Empty(journal.Entries);
    }

    [Fact]
    public async Task Shell_Diario_GuardaShellUndoEntry_NotReversible_YDeshacerNoLlamaAlAccesor()
    {
        var shell = new FakeShellAccessor();
        var journal = new UndoJournal();
        var executor = new ShellActionExecutor();
        var action = ShellRefreshAction();

        var result = await executor.ExecuteAsync(action, ContextFor(shell, journal));

        Assert.True(result.Success);
        var entry = Assert.IsType<ShellUndoEntry>(Assert.Single(journal.Entries));
        Assert.Equal("test", entry.CapabilityId);

        var callsBefore = shell.Calls.Count;
        var outcome = entry.Restore(UndoCtx(shell));
        Assert.Equal(UndoRestoreResult.NotReversible, outcome.Result);
        Assert.Equal(callsBefore, shell.Calls.Count);
    }

    [Fact]
    public void Shell_ReadCurrentState_DevuelveShellRunningONotRunning_YNullSiShellNull()
    {
        var shell = new FakeShellAccessor();
        var journal = new UndoJournal();
        var executor = new ShellActionExecutor();
        var action = ShellRefreshAction();

        // Con shell presente y explorer en sesion 1
        var state1 = executor.ReadCurrentState(action, ContextFor(shell, journal));
        Assert.Equal("ShellRunning", state1);

        // Sin explorer
        shell.Running.RemoveAll(x => x.Name == "explorer" && x.SessionId == 1);
        shell.Calls.Clear();
        var state2 = executor.ReadCurrentState(action, ContextFor(shell, journal));
        Assert.Equal("ShellNotRunning", state2);
        Assert.Single(shell.Calls);
        Assert.Equal("Wait:1:00:00:00", shell.Calls[0]);

        // Shell null
        var ctxNull = new ActionContext
        {
            Registry = new FakeRegistryAccessor(),
            Services = new FakeServiceAccessor(),
            Tasks = new FakeTaskAccessor(),
            Processes = new FakeProcessAccessor(),
            Commands = new FakeCommandRunner(),
            Mode = ExecutionMode.Execute,
            Journal = journal,
            CapabilityId = "test",
            Shell = null,
        };
        Assert.Null(executor.ReadCurrentState(action, ctxNull));
    }

    [Fact]
    public async Task Shell_ExplorerRefresh_NoElevado_Relanza_Exito()
    {
        var shell = new FakeShellAccessor();
        var journal = new UndoJournal();
        var executor = new ShellActionExecutor();
        var action = ExplorerRefreshAction();

        var result = await executor.ExecuteAsync(action, ContextFor(shell, journal));

        Assert.True(result.Success);
        Assert.Equal(new[] { "Stop:explorer:1", "Wait:1:00:00:05" }, shell.Calls);
    }

    [Fact]
    public async Task Shell_ExplorerRefresh_NoElevado_NoRelanza_StartYWait15()
    {
        var shell = new FakeShellAccessor { AutoRelaunchExplorer = false };
        var journal = new UndoJournal();
        var executor = new ShellActionExecutor();
        var action = ExplorerRefreshAction();

        var result = await executor.ExecuteAsync(action, ContextFor(shell, journal));

        Assert.True(result.Success);
        Assert.Equal(new[] { "Stop:explorer:1", "Wait:1:00:00:05", "Start:1", "Wait:1:00:00:15" }, shell.Calls);
    }
}
