using Evo.Core.Actions;
using Evo.Core.System;
using Evo.Engine.Execution;
using Evo.Engine.Executors;
using Evo.Engine.Undo;
using Microsoft.Win32;
using Xunit;

namespace Evo.Engine.Tests;

public sealed class CommandActionPolicyTests
{
    [Fact]
    public async Task ExecutorRejectsUnlistedExecutableWithoutInvokingRunner()
    {
        var harness = TestHarness.Create();
        var result = await new CommandActionExecutor().ExecuteAsync(new CommandAction
        {
            Order = 1, Description = "unlisted", FileName = "whoami.exe", Arguments = [],
        }, harness.Context(ExecutionMode.Execute));
        Assert.Equal(ActionStatus.Failed, result.Status);
        Assert.Contains("bloqueado", result.ErrorMessage, StringComparison.OrdinalIgnoreCase);
        Assert.Empty(harness.Commands.Executed);
    }

    [Fact]
    public async Task ExecutorRejectsUnlistedCommandInDryRunBeforeInvokingRunner()
    {
        var harness = TestHarness.Create();
        var result = await new CommandActionExecutor().ExecuteAsync(new CommandAction
        {
            Order = 1, Description = "unlisted dry-run", FileName = "whoami.exe", Arguments = [],
        }, harness.Context(ExecutionMode.DryRun));

        Assert.Equal(ActionStatus.Failed, result.Status);
        Assert.Contains("bloqueado", result.ErrorMessage, StringComparison.OrdinalIgnoreCase);
        Assert.Empty(harness.Commands.Executed);
    }

    [Theory]
    [InlineData("chkdsk.exe", "/scan /perf")]
    [InlineData("sfc.exe", "/scannow")]
    [InlineData("dism.exe", "/online /cleanup-image /restorehealth")]
    public async Task ExecutorAcceptsTargetAllowlistEntries(string fileName, string argumentText)
    {
        var harness = TestHarness.Create();
        var args = argumentText.Split(' ');
        var result = await new CommandActionExecutor().ExecuteAsync(new CommandAction
        {
            Order = 1, Description = "allowed", FileName = fileName, Arguments = args,
        }, harness.Context(ExecutionMode.Execute));
        Assert.Equal(ActionStatus.Success, result.Status);
        Assert.Single(harness.Commands.Executed);
    }

    [Fact]
    public async Task FakeRunnerRecordsTheExactExecutionOrder()
    {
        var harness = TestHarness.Create();
        var executor = new CommandActionExecutor();
        var context = harness.Context(ExecutionMode.Execute);
        var actions = new CommandAction[]
        {
            new() { Order = 1, Description = "disk", FileName = "chkdsk.exe", Arguments = ["/scan", "/perf"] },
            new() { Order = 2, Description = "sfc", FileName = "sfc.exe", Arguments = ["/scannow"] },
            new() { Order = 3, Description = "dism", FileName = "dism.exe", Arguments = ["/online", "/cleanup-image", "/restorehealth"] },
        };
        foreach (var action in actions)
            Assert.Equal(ActionStatus.Success, (await executor.ExecuteAsync(action, context)).Status);
        Assert.Equal(new[]
        {
            "chkdsk.exe /scan /perf",
            "sfc.exe /scannow",
            "dism.exe /online /cleanup-image /restorehealth",
        }, harness.Commands.CommandLines);
    }

    [Fact]
    public async Task ExecutorForwardsCancellationToRunnerAndReportsTimeout()
    {
        var harness = TestHarness.Create();
        var runner = new CancellationRunner();
        var context = harness.Context(ExecutionMode.Execute) with { Commands = runner };
        var result = await new CommandActionExecutor().ExecuteAsync(new CommandAction
        {
            Order = 1, Description = "timeout", FileName = "sfc.exe", Arguments = ["/scannow"], TimeoutSeconds = 1,
        }, context);
        Assert.Equal(ActionStatus.Failed, result.Status);
        Assert.Contains("excedió", result.ErrorMessage, StringComparison.OrdinalIgnoreCase);
        Assert.True(runner.ReceivedCancellation);
    }

    [Fact]
    public async Task TimeoutFailureRollsBackEarlierReversibleActions()
    {
        var harness = TestHarness.Create();
        const string path = @"SOFTWARE\\Evo\\StageTen";
        harness.Registry.Seed(RegistryHive.LocalMachine, path, "Value", 1);
        var actions = new CapabilityAction[]
        {
            new RegistryAction
            {
                Order = 1, Description = "update", Hive = RegistryHiveKind.LocalMachine,
                KeyPath = path, ValueName = "Value", Operation = RegistryOperation.Set,
                ValueType = RegistryValueType.DWord, Value = "2",
            },
            new CommandAction { Order = 2, Description = "timeout", FileName = "sfc.exe", Arguments = ["/scannow"], TimeoutSeconds = 1 },
        };
        var context = harness.Context(ExecutionMode.Execute) with { Commands = new CancellationRunner() };
        var registryResult = await new RegistryActionExecutor().ExecuteAsync(actions[0], context);
        var commandResult = await new CommandActionExecutor().ExecuteAsync(actions[1], context);

        Assert.Equal(ActionStatus.Success, registryResult.Status);
        Assert.Equal(ActionStatus.Failed, commandResult.Status);
        var rollback = await context.Journal.RollbackAsync(new UndoContext(
            harness.Registry, harness.Services, harness.Tasks, harness.Processes, context.Commands));
        Assert.True(rollback.Success);
        Assert.Equal(1, (int?)harness.Registry.GetValue(RegistryHive.LocalMachine, path, "Value"));
    }

    [Fact]
    public async Task ExecutorRejectsOutOfRangeTimeoutBeforeCallingRunner()
    {
        var harness = TestHarness.Create();
        var result = await new CommandActionExecutor().ExecuteAsync(new CommandAction
        {
            Order = 1, Description = "invalid timeout", FileName = "sfc.exe", Arguments = ["/scannow"], TimeoutSeconds = 3601,
        }, harness.Context(ExecutionMode.Execute));
        Assert.Equal(ActionStatus.Failed, result.Status);
        Assert.Empty(harness.Commands.Executed);
    }

    private sealed class CancellationRunner : ICommandRunner
    {
        public bool ReceivedCancellation { get; private set; }

        public async Task<CommandResult> RunCommandAsync(
            string fileName, IReadOnlyList<string> arguments, CancellationToken cancellationToken = default)
        {
            ReceivedCancellation = true;
            await Task.Delay(Timeout.InfiniteTimeSpan, cancellationToken);
            return new CommandResult { ExitCode = 0 };
        }
    }
}
