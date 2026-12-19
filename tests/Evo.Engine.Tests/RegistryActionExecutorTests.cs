using Evo.Core.Actions;
using Evo.Core.System;
using Evo.Engine.Execution;
using Evo.Engine.Executors;
using Evo.Engine.Undo;
using Evo.Testing;
using Microsoft.Win32;
using Xunit;

namespace Evo.Engine.Tests;

/// <summary>Regresiones de borrado de valores y de su diario de deshacer.</summary>
public sealed class RegistryActionExecutorTests
{
    private const string KeyPath = @"SOFTWARE\Evo\RegistryDelete";

    [Theory]
    [InlineData(ExecutionMode.Execute)]
    [InlineData(ExecutionMode.DryRun)]
    public async Task DeleteMissingValue_ReturnsSkippedWithoutMutationOrUndoEntry(ExecutionMode mode)
    {
        var harness = TestHarness.Create();
        var journal = new UndoJournal();
        var context = harness.Context(mode) with { Journal = journal };
        var mutationsBefore = harness.Registry.MutationCount;

        var result = await new RegistryActionExecutor().ExecuteAsync(DeleteAction(), context);

        Assert.Equal(ActionStatus.Skipped, result.Status);
        Assert.False(result.Applied);
        Assert.Equal(mutationsBefore, harness.Registry.MutationCount);
        Assert.Empty(journal.Entries);
        Assert.False(harness.Registry.KeyExists(RegistryHive.LocalMachine, KeyPath));
    }

    [Fact]
    public async Task DeleteExistingValueButAccessorReturnsFalse_ReturnsFailedWithoutUndoEntry()
    {
        var registry = new RefusingDeleteRegistryAccessor();
        registry.Seed(RegistryHive.LocalMachine, KeyPath, "Value", 7);
        var journal = new UndoJournal();
        var context = ContextFor(registry, journal);

        var result = await new RegistryActionExecutor().ExecuteAsync(DeleteAction(), context);

        Assert.Equal(ActionStatus.Failed, result.Status);
        Assert.False(result.Applied);
        Assert.Empty(journal.Entries);
        Assert.Equal(7, (int?)registry.GetValue(RegistryHive.LocalMachine, KeyPath, "Value"));
    }

    [Fact]
    public async Task DeleteExistingValue_StillMutatesAndRollbackRestoresIt()
    {
        var harness = TestHarness.Create();
        harness.Registry.Seed(RegistryHive.LocalMachine, KeyPath, "Value", 7);
        var journal = new UndoJournal();
        var context = harness.Context(ExecutionMode.Execute) with { Journal = journal };

        var result = await new RegistryActionExecutor().ExecuteAsync(DeleteAction(), context);

        Assert.Equal(ActionStatus.Success, result.Status);
        Assert.True(result.Applied);
        Assert.Null(harness.Registry.GetValue(RegistryHive.LocalMachine, KeyPath, "Value"));
        var entry = Assert.IsType<RegistryUndoEntry>(Assert.Single(journal.Entries));
        Assert.True(entry.ExistedBefore);
        Assert.Equal(7, entry.PreviousValue);

        var rollback = await journal.RollbackAsync(new UndoContext(
            harness.Registry, harness.Services, harness.Tasks, harness.Processes, harness.Commands));

        Assert.True(rollback.Success);
        Assert.Equal(7, (int?)harness.Registry.GetValue(RegistryHive.LocalMachine, KeyPath, "Value"));
    }

    private static RegistryAction DeleteAction() => new()
    {
        Order = 1,
        Description = "borrar Value",
        Hive = RegistryHiveKind.LocalMachine,
        KeyPath = KeyPath,
        ValueName = "Value",
        Operation = RegistryOperation.Delete,
    };

    private static ActionContext ContextFor(IRegistryAccessor registry, UndoJournal journal) => new()
    {
        Registry = registry,
        Services = new FakeServiceAccessor(),
        Tasks = new FakeTaskAccessor(),
        Processes = new FakeProcessAccessor(),
        Commands = new FakeCommandRunner(),
        Mode = ExecutionMode.Execute,
        Journal = journal,
        CapabilityId = "test.registry-delete",
    };

    private sealed class RefusingDeleteRegistryAccessor : IRegistryAccessor
    {
        private readonly FakeRegistryAccessor _inner = new();

        public void Seed(RegistryHive hive, string keyPath, string valueName, object value) =>
            _inner.Seed(hive, keyPath, valueName, value);

        public object? GetValue(RegistryHive hive, string keyPath, string valueName) =>
            _inner.GetValue(hive, keyPath, valueName);

        public void SetValue(
            RegistryHive hive, string keyPath, string valueName, object value, RegistryValueKind kind) =>
            _inner.SetValue(hive, keyPath, valueName, value, kind);

        public bool DeleteValue(RegistryHive hive, string keyPath, string valueName) => false;

        public bool KeyExists(RegistryHive hive, string keyPath) =>
            _inner.KeyExists(hive, keyPath);

        public bool DeleteKey(RegistryHive hive, string keyPath, bool recursive) =>
            _inner.DeleteKey(hive, keyPath, recursive);
    }
}
