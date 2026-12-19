using Evo.Core.Actions;
using Evo.Core.System;
using Evo.Detection;
using Evo.Detection.Model;
using Evo.Engine.Execution;
using Evo.Engine.Executors;
using Evo.Engine.Undo;
using Evo.Testing;
using Microsoft.Win32;
using Xunit;

namespace Evo.Engine.Tests;

/// <summary>
/// Regresiones de integración del coordinador: la cancelación debe llegar a
/// los ejecutores y todo rollback debe recibir los mismos accesorios que la
/// ejecución. Los timeouts son fallos, no cancelaciones solicitadas por el usuario.
/// </summary>
public sealed class CoordinatorStabilizationTests
{
    private const string KeyPath = @"SOFTWARE\Evo\Stabilization";

    [Fact]
    public async Task UserCancellation_ReachesCommandAndRollsBackEarlierChanges()
    {
        var harness = TestHarness.Create();
        harness.Registry.Seed(RegistryHive.LocalMachine, KeyPath, "Value", 1);
        var runner = new BlockingCommandRunner();
        var coordinator = CreateCoordinator(
            harness, new RegistryActionExecutor(), new CommandActionExecutor());
        var actions = new CapabilityAction[]
        {
            SetDword(1, "2"),
            new CommandAction
            {
                Order = 2,
                Description = "comando bloqueado hasta cancelación",
                FileName = "sfc.exe",
                Arguments = ["/scannow"],
                TimeoutSeconds = 5,
            },
        };
        var context = harness.Context(ExecutionMode.Execute) with { Commands = runner };
        using var cts = new CancellationTokenSource();

        var pending = coordinator.ExecuteAsync(
            TestHarness.Plan(TestHarness.Contract(actions), actions),
            ExecutionMode.Execute, context, cts.Token);
        await runner.Started.WaitAsync(TimeSpan.FromSeconds(5));
        cts.Cancel();
        var summary = await pending.WaitAsync(TimeSpan.FromSeconds(10));

        Assert.True(runner.ObservedCancellation);
        Assert.True(summary.Aborted);
        Assert.Equal("Cancelado", summary.AbortedReason);
        Assert.Equal(RollbackOutcome.RolledBack, summary.RollbackOutcome);
        Assert.Equal(1, (int?)harness.Registry.GetValue(RegistryHive.LocalMachine, KeyPath, "Value"));
        Assert.NotNull(summary.RollbackReport);
        Assert.Empty(summary.RollbackReport!.Failed);
    }

    [Fact]
    public async Task CancellationDuringLastAction_RollsBackEvenIfExecutorReturnsNormally()
    {
        var harness = TestHarness.Create();
        harness.Registry.Seed(RegistryHive.LocalMachine, KeyPath, "Value", 1);
        harness.Registry.ResetSetValueCounter();
        using var cts = new CancellationTokenSource();
        harness.Registry.OnSetValue = call =>
        {
            if (call == 1) cts.Cancel();
        };
        var actions = new CapabilityAction[] { SetDword(1, "2") };
        var context = harness.Context(ExecutionMode.Execute);

        var summary = await harness.Coordinator.ExecuteAsync(
            TestHarness.Plan(TestHarness.Contract(actions), actions),
            ExecutionMode.Execute, context, cts.Token);

        Assert.True(summary.Aborted);
        Assert.Equal("Cancelado", summary.AbortedReason);
        Assert.Equal(RollbackOutcome.RolledBack, summary.RollbackOutcome);
        Assert.Equal(1, (int?)harness.Registry.GetValue(RegistryHive.LocalMachine, KeyPath, "Value"));
    }

    [Fact]
    public async Task InternalCancellationBeforeMutation_IsNotReportedAsUserCancellation()
    {
        var harness = TestHarness.Create();
        harness.Registry.Seed(RegistryHive.LocalMachine, KeyPath, "Value", 1);
        harness.RestorePoints.BeforeCreate = () =>
            throw new OperationCanceledException("timeout interno simulado");
        var actions = new CapabilityAction[] { SetDword(1, "2") };
        var context = harness.Context(ExecutionMode.Execute);

        var summary = await harness.Coordinator.ExecuteAsync(
            TestHarness.Plan(TestHarness.Contract(actions), actions),
            ExecutionMode.Execute, context, CancellationToken.None);

        Assert.True(summary.Aborted);
        Assert.NotEqual("Cancelado", summary.AbortedReason);
        Assert.Contains("sin una solicitud", summary.AbortedReason, StringComparison.OrdinalIgnoreCase);
        Assert.Empty(summary.Results);
        Assert.Null(summary.RollbackReport);
        Assert.Equal(1, (int?)harness.Registry.GetValue(RegistryHive.LocalMachine, KeyPath, "Value"));
    }

    [Fact]
    public async Task CommandTimeout_IsFailureNotUserCancellationAndRollsBack()
    {
        var harness = TestHarness.Create();
        harness.Registry.Seed(RegistryHive.LocalMachine, KeyPath, "Value", 1);
        var runner = new BlockingCommandRunner();
        var coordinator = CreateCoordinator(
            harness, new RegistryActionExecutor(), new CommandActionExecutor());
        var actions = new CapabilityAction[]
        {
            SetDword(1, "2"),
            new CommandAction
            {
                Order = 2,
                Description = "comando que excede su timeout",
                FileName = "sfc.exe",
                Arguments = ["/scannow"],
                TimeoutSeconds = 1,
            },
        };
        var context = harness.Context(ExecutionMode.Execute) with { Commands = runner };

        var summary = await coordinator.ExecuteAsync(
            TestHarness.Plan(TestHarness.Contract(actions), actions),
            ExecutionMode.Execute, context, CancellationToken.None)
            .WaitAsync(TimeSpan.FromSeconds(10));

        Assert.False(summary.Aborted);
        Assert.Equal(string.Empty, summary.AbortedReason);
        Assert.Equal(RollbackOutcome.RolledBack, summary.RollbackOutcome);
        Assert.Equal(1, (int?)harness.Registry.GetValue(RegistryHive.LocalMachine, KeyPath, "Value"));
        var failure = summary.Results.Single(r => r.Status == ActionStatus.Failed);
        Assert.Contains("excedió", failure.ErrorMessage, StringComparison.OrdinalIgnoreCase);
        Assert.False(failure.ErrorMessage.Contains("cancelad", StringComparison.OrdinalIgnoreCase));
    }

    [Fact]
    public async Task AutomaticRollback_RestoresBcdThroughCoordinator()
    {
        var harness = TestHarness.Create();
        var bcd = new FakeBcdAccessor().Seed("safeboot", "network");
        harness.Commands.Respond("sfc.exe /scannow", exitCode: 1, stderr: "fallo simulado");
        var coordinator = CreateCoordinator(
            harness, new BcdActionExecutor(), new CommandActionExecutor());
        var actions = new CapabilityAction[]
        {
            new BcdAction
            {
                Order = 1,
                Description = "BCD safeboot minimal",
                Element = "safeboot",
                Operation = BcdOperation.Set,
                Value = "minimal",
            },
            new CommandAction
            {
                Order = 2,
                Description = "fallo posterior a BCD",
                FileName = "sfc.exe",
                Arguments = ["/scannow"],
                TimeoutSeconds = 5,
            },
        };
        var context = harness.Context(ExecutionMode.Execute) with { Bcd = bcd };

        var summary = await coordinator.ExecuteAsync(
            TestHarness.Plan(TestHarness.Contract(actions), actions),
            ExecutionMode.Execute, context);

        Assert.False(summary.Aborted);
        Assert.Equal(1, summary.Failed);
        Assert.Equal(RollbackOutcome.RolledBack, summary.RollbackOutcome);
        Assert.Equal("network", bcd.GetValue("{current}", "safeboot"));
        Assert.NotNull(summary.RollbackReport);
        Assert.Single(summary.RollbackReport!.Restored);
        Assert.Empty(summary.RollbackReport.Failed);
    }

    [Fact]
    public async Task ManualRollback_RestoresBcdThroughCoordinator()
    {
        var harness = TestHarness.Create();
        var bcd = new FakeBcdAccessor().Seed("safeboot", "network");
        var coordinator = CreateCoordinator(harness, new BcdActionExecutor());
        var actions = new CapabilityAction[]
        {
            new BcdAction
            {
                Order = 1,
                Description = "BCD safeboot minimal",
                Element = "safeboot",
                Operation = BcdOperation.Set,
                Value = "minimal",
            },
        };
        var context = harness.Context(ExecutionMode.Execute) with { Bcd = bcd };
        var summary = await coordinator.ExecuteAsync(
            TestHarness.Plan(TestHarness.Contract(actions), actions),
            ExecutionMode.Execute, context);

        Assert.True(summary.Mutated);
        Assert.Equal("minimal", bcd.GetValue("{current}", "safeboot"));

        var rollback = await coordinator.RollbackAsync(context);

        Assert.True(rollback.Success);
        Assert.Single(rollback.Restored);
        Assert.Empty(rollback.Failed);
        Assert.Equal("network", bcd.GetValue("{current}", "safeboot"));
    }

    private static RegistryAction SetDword(int order, string value) => new()
    {
        Order = order,
        Description = $"set Value={value}",
        Hive = RegistryHiveKind.LocalMachine,
        KeyPath = KeyPath,
        ValueName = "Value",
        Operation = RegistryOperation.Set,
        ValueType = RegistryValueType.DWord,
        Value = value,
    };

    private static EngineCoordinator CreateCoordinator(
        TestHarness harness, params IActionExecutor[] executors)
    {
        var detector = new WindowsDetector(
            harness.Environment,
            new DetectionRegistryStub(),
            WindowsReleaseCatalog.LoadFromFile(
                Path.Combine(AppContext.BaseDirectory, "catalog", "windows-releases.json")));
        return new EngineCoordinator(
            harness.Environment,
            detector,
            executors,
            restorePoints: harness.RestorePoints,
            confirmations: harness.Confirmations);
    }

    private sealed class BlockingCommandRunner : ICommandRunner
    {
        private readonly TaskCompletionSource<bool> _started =
            new(TaskCreationOptions.RunContinuationsAsynchronously);

        public Task Started => _started.Task;

        public bool ObservedCancellation { get; private set; }

        public async Task<CommandResult> RunCommandAsync(
            string fileName,
            IReadOnlyList<string> arguments,
            CancellationToken cancellationToken = default)
        {
            _started.TrySetResult(true);
            try
            {
                await Task.Delay(Timeout.InfiniteTimeSpan, cancellationToken);
            }
            catch (OperationCanceledException)
            {
                ObservedCancellation = true;
                throw;
            }

            return new CommandResult { ExitCode = 0 };
        }
    }
}
