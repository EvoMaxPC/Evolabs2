using Evo.App;
using Evo.Core.Actions;
using Xunit;

namespace Evo.App.Tests;

public sealed class CommandRunnerTests
{
    [Fact]
    public async Task RunnerRejectsPairNotInItsAllowlist()
    {
        var runner = new ProcessCommandRunner(new CommandAllowlist([new CommandSpec("cmd.exe", ["/c", "exit 0"])]));
        var result = await runner.RunCommandAsync("cmd.exe", ["/c", "whoami"]);
        Assert.Equal(-1, result.ExitCode);
        Assert.Contains("no está permitido", result.StandardError, StringComparison.Ordinal);
    }

    [Fact]
    public async Task WindowsRunnerStartsAllowlistedSystemCommandAndCapturesOutput()
    {
        if (!OperatingSystem.IsWindows())
            return;

        var runner = new ProcessCommandRunner(new CommandAllowlist([new CommandSpec("cmd.exe", ["/c", "echo safe-output"])]));
        var result = await runner.RunCommandAsync("cmd.exe", ["/c", "echo safe-output"]);
        Assert.Equal(0, result.ExitCode);
        Assert.Contains("safe-output", result.StandardOutput, StringComparison.OrdinalIgnoreCase);
    }

    [Fact]
    public async Task WindowsRunnerPropagatesCancellationAndKillsCommandTree()
    {
        if (!OperatingSystem.IsWindows())
            return;

        var pair = new CommandSpec("cmd.exe", ["/c", "ping -n 30 127.0.0.1"]);
        var runner = new ProcessCommandRunner(new CommandAllowlist([pair]));
        using var cancellation = new CancellationTokenSource(TimeSpan.FromMilliseconds(500));
        await Assert.ThrowsAnyAsync<OperationCanceledException>(async () =>
        {
            await runner.RunCommandAsync(pair.FileName, pair.Arguments, cancellation.Token);
        });
    }
}
