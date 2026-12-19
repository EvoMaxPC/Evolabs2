using Evo.Core.Actions;
using Evo.Engine.Execution;
using Evo.Engine.Executors;
using Evo.Engine.Undo;
using Evo.Testing;
using Xunit;

namespace Evo.Engine.Tests;

public class BcdActionTests
{
    private static BcdAction SetAction(string element, string value, int order = 1) => new()
    {
        Order = order,
        Description = $"Set {element}={value}",
        Element = element,
        Operation = BcdOperation.Set,
        Value = value,
    };

    private static BcdAction DeleteAction(string element, int order = 1) => new()
    {
        Order = order,
        Description = $"Delete {element}",
        Element = element,
        Operation = BcdOperation.Delete,
        Value = null,
    };

    private static ActionContext ContextFor(FakeBcdAccessor bcd, UndoJournal journal, ExecutionMode mode = ExecutionMode.Execute) => new()
    {
        Registry = new FakeRegistryAccessor(),
        Services = new FakeServiceAccessor(),
        Tasks = new FakeTaskAccessor(),
        Processes = new FakeProcessAccessor(),
        Commands = new FakeCommandRunner(),
        Mode = mode,
        Journal = journal,
        CapabilityId = "test",
        Bcd = bcd,
    };

    private static IUndoContext UndoCtx(FakeBcdAccessor bcd) => new UndoContext(
        new FakeRegistryAccessor(),
        new FakeServiceAccessor(),
        new FakeTaskAccessor(),
        new FakeProcessAccessor(),
        new FakeCommandRunner(),
        dryRun: false,
        bcd: bcd);

    [Fact]
    public async Task Bcd_Set_ValorAusente_LoCreaYDeshacerLoElimina()
    {
        var bcd = new FakeBcdAccessor();
        var journal = new UndoJournal();
        var executor = new BcdActionExecutor();
        var action = SetAction("safeboot", "minimal");

        var result = await executor.ExecuteAsync(action, ContextFor(bcd, journal));

        Assert.True(result.Success);
        Assert.True(result.Applied);
        Assert.Equal("minimal", bcd.GetValue("{current}", "safeboot"));
        Assert.Single(journal.Entries);
        var entry = Assert.IsType<BcdUndoEntry>(journal.Entries[0]);
        Assert.Null(entry.PreviousValue);
        Assert.Equal("safeboot", entry.Element);
        Assert.Equal("{current}", entry.Entry);

        var rollback = await journal.RollbackAsync(UndoCtx(bcd));
        Assert.True(rollback.Success);
        Assert.Null(bcd.GetValue("{current}", "safeboot"));
    }

    [Fact]
    public async Task Bcd_Set_ValorDistinto_LoCambiaYDeshacerRestauraElPrevio()
    {
        var bcd = new FakeBcdAccessor().Seed("safeboot", "network");
        var journal = new UndoJournal();
        var executor = new BcdActionExecutor();
        var action = SetAction("safeboot", "minimal");

        var result = await executor.ExecuteAsync(action, ContextFor(bcd, journal));

        Assert.True(result.Success);
        Assert.True(result.Applied);
        Assert.Equal("minimal", bcd.GetValue("{current}", "safeboot"));
        var entry = Assert.IsType<BcdUndoEntry>(Assert.Single(journal.Entries));
        Assert.Equal("network", entry.PreviousValue);

        var rollback = await journal.RollbackAsync(UndoCtx(bcd));
        Assert.True(rollback.Success);
        Assert.Equal("network", bcd.GetValue("{current}", "safeboot"));
    }

    [Fact]
    public async Task Bcd_Set_MismoValor_NoMutaYNoApuntaEnElDiario()
    {
        var bcd = new FakeBcdAccessor().Seed("safeboot", "minimal");
        var journal = new UndoJournal();
        var executor = new BcdActionExecutor();
        var action = SetAction("safeboot", "minimal");
        var before = bcd.MutationCount;

        var result = await executor.ExecuteAsync(action, ContextFor(bcd, journal));

        Assert.True(result.Success);
        Assert.False(result.Applied);
        Assert.Equal(before, bcd.MutationCount);
        Assert.Empty(journal.Entries);
        Assert.Equal("minimal", bcd.GetValue("{current}", "safeboot"));
    }

    [Fact]
    public async Task Bcd_Delete_ValorPresente_LoEliminaYDeshacerLoRepone()
    {
        var bcd = new FakeBcdAccessor().Seed("safeboot", "minimal");
        var journal = new UndoJournal();
        var executor = new BcdActionExecutor();
        var action = DeleteAction("safeboot");

        var result = await executor.ExecuteAsync(action, ContextFor(bcd, journal));

        Assert.True(result.Success);
        Assert.True(result.Applied);
        Assert.Null(bcd.GetValue("{current}", "safeboot"));
        var entry = Assert.IsType<BcdUndoEntry>(Assert.Single(journal.Entries));
        Assert.Equal("minimal", entry.PreviousValue);

        var rollback = await journal.RollbackAsync(UndoCtx(bcd));
        Assert.True(rollback.Success);
        Assert.Equal("minimal", bcd.GetValue("{current}", "safeboot"));
    }

    [Fact]
    public async Task Bcd_Delete_ValorAusente_NoMutaYNoApuntaEnElDiario()
    {
        var bcd = new FakeBcdAccessor();
        var journal = new UndoJournal();
        var executor = new BcdActionExecutor();
        var action = DeleteAction("safeboot");
        var before = bcd.MutationCount;

        var result = await executor.ExecuteAsync(action, ContextFor(bcd, journal));

        Assert.True(result.Success);
        Assert.False(result.Applied);
        Assert.Equal(before, bcd.MutationCount);
        Assert.Empty(journal.Entries);
        Assert.Null(bcd.GetValue("{current}", "safeboot"));
    }

    [Fact]
    public async Task Bcd_DryRun_NoMutaNiApuntaEnElDiario()
    {
        var bcd = new FakeBcdAccessor();
        var journal = new UndoJournal();
        var executor = new BcdActionExecutor();
        var action = SetAction("safeboot", "minimal");
        var before = bcd.MutationCount;

        var result = await executor.ExecuteAsync(action, ContextFor(bcd, journal, ExecutionMode.DryRun));

        Assert.True(result.Success);
        Assert.False(result.Applied);
        Assert.Equal(before, bcd.MutationCount);
        Assert.Empty(journal.Entries);
        Assert.Null(bcd.GetValue("{current}", "safeboot"));
    }

    [Fact]
    public async Task Bcd_ElementoOValorNoPermitido_FallaSinMutar()
    {
        var bcd = new FakeBcdAccessor();
        var journal = new UndoJournal();
        var executor = new BcdActionExecutor();
        var before = bcd.MutationCount;

        var badElement = SetAction("invalidelement", "minimal");
        var result1 = await executor.ExecuteAsync(badElement, ContextFor(bcd, journal));
        Assert.False(result1.Success);
        Assert.Contains("no está permitido", result1.ErrorMessage, StringComparison.OrdinalIgnoreCase);
        Assert.Equal(before, bcd.MutationCount);
        Assert.Empty(journal.Entries);

        var badValue = SetAction("safeboot", "invalido");
        var result2 = await executor.ExecuteAsync(badValue, ContextFor(bcd, journal));
        Assert.False(result2.Success);
        Assert.Contains("no está permitido", result2.ErrorMessage, StringComparison.OrdinalIgnoreCase);
        Assert.Equal(before, bcd.MutationCount);
        Assert.Empty(journal.Entries);

        var badDelete = new BcdAction { Order = 1, Description = "bad", Element = "safeboot", Operation = BcdOperation.Delete, Value = "minimal" };
        var result3 = await executor.ExecuteAsync(badDelete, ContextFor(bcd, journal));
        Assert.False(result3.Success);
        Assert.Contains("no está permitido", result3.ErrorMessage, StringComparison.OrdinalIgnoreCase);
        Assert.Equal(before, bcd.MutationCount);
        Assert.Empty(journal.Entries);
    }

    [Fact]
    public async Task Bcd_ValorActualNoRestaurable_FallaSinMutar()
    {
        var bcd = new FakeBcdAccessor().Seed("safeboot", "dsrepair");
        var journal = new UndoJournal();
        var executor = new BcdActionExecutor();
        var action = SetAction("safeboot", "minimal");
        var before = bcd.MutationCount;

        var result = await executor.ExecuteAsync(action, ContextFor(bcd, journal));

        Assert.False(result.Success);
        Assert.Contains("valor actual no restaurable", result.ErrorMessage, StringComparison.OrdinalIgnoreCase);
        Assert.Equal(before, bcd.MutationCount);
        Assert.Empty(journal.Entries);
        Assert.Equal("dsrepair", bcd.GetValue("{current}", "safeboot"));
    }

    [Fact]
    public async Task Bcd_FalloAlEscribir_NoApuntaEnElDiario()
    {
        var bcd = new FakeBcdAccessor() { ThrowOnSet = true };
        var journal = new UndoJournal();
        var executor = new BcdActionExecutor();
        var action = SetAction("safeboot", "minimal");

        var result = await executor.ExecuteAsync(action, ContextFor(bcd, journal));

        Assert.False(result.Success);
        Assert.Empty(journal.Entries);
        Assert.Null(bcd.GetValue("{current}", "safeboot"));
    }

    [Fact]
    public async Task Bcd_SinAccesorio_FallaSinMutar()
    {
        var bcd = new FakeBcdAccessor();
        var journal = new UndoJournal();
        var executor = new BcdActionExecutor();
        var action = SetAction("safeboot", "minimal");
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
            Bcd = null,
        };

        var result = await executor.ExecuteAsync(action, ctx);

        Assert.False(result.Success);
        Assert.Null(result.PreviousState);
        Assert.Equal("BCD {current} safeboot = minimal", result.Description);
        Assert.Empty(journal.Entries);
        Assert.Null(bcd.GetValue("{current}", "safeboot"));
    }
}
