using Evo.Core.Actions;
using Evo.Engine.Execution;
using Evo.Engine.Executors;
using Evo.Engine.Undo;
using Evo.Testing;
using Xunit;

namespace Evo.Engine.Tests;

public class BcdEntryActionTests
{
    private static BcdAction SetAction(string entry, string element, string value, int order = 1) => new()
    {
        Order = order,
        Description = $"Set {entry} {element}={value}",
        Entry = entry,
        Element = element,
        Operation = BcdOperation.Set,
        Value = value,
    };

    private static BcdAction DeleteAction(string entry, string element, int order = 1) => new()
    {
        Order = order,
        Description = $"Delete {entry} {element}",
        Entry = entry,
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
    public async Task Set_GlobalSettings_BooleanoNuevo_MutaYGuardaPreviaNula()
    {
        var bcd = new FakeBcdAccessor();
        var journal = new UndoJournal();
        var executor = new BcdActionExecutor();
        var action = SetAction("{globalsettings}", "highestmode", "true");

        var result = await executor.ExecuteAsync(action, ContextFor(bcd, journal));

        Assert.True(result.Success);
        Assert.True(result.Applied);
        Assert.Equal("true", bcd.GetValue("{globalsettings}", "highestmode"));
        var entry = Assert.IsType<BcdUndoEntry>(Assert.Single(journal.Entries));
        Assert.Null(entry.PreviousValue);
        Assert.Equal("{globalsettings}", entry.Entry);
        Assert.Equal("highestmode", entry.Element);
    }

    [Fact]
    public async Task Set_BootmgrTimeout_Entero_MutaYGuardaPrevio()
    {
        var bcd = new FakeBcdAccessor().Seed("{bootmgr}", "timeout", "10");
        var journal = new UndoJournal();
        var executor = new BcdActionExecutor();
        var action = SetAction("{bootmgr}", "timeout", "15");

        var result = await executor.ExecuteAsync(action, ContextFor(bcd, journal));

        Assert.True(result.Success);
        Assert.True(result.Applied);
        Assert.Equal("15", bcd.GetValue("{bootmgr}", "timeout"));
        var entry = Assert.IsType<BcdUndoEntry>(Assert.Single(journal.Entries));
        Assert.Equal("10", entry.PreviousValue);
        Assert.Equal("{bootmgr}", entry.Entry);
    }

    [Fact]
    public async Task Set_BooleanoYesEquivalenteATrue_NoMuta()
    {
        var bcd = new FakeBcdAccessor().Seed("{globalsettings}", "custom:16000067", "Yes");
        var journal = new UndoJournal();
        var executor = new BcdActionExecutor();
        var action = SetAction("{globalsettings}", "custom:16000067", "true");

        var before = bcd.MutationCount;
        var result = await executor.ExecuteAsync(action, ContextFor(bcd, journal));

        Assert.True(result.Success);
        Assert.False(result.Applied);
        Assert.Equal(before, bcd.MutationCount);
        Assert.Empty(journal.Entries);
        Assert.Equal("Yes", bcd.GetValue("{globalsettings}", "custom:16000067"));
    }

    [Fact]
    public async Task Delete_GlobalSettings_Presente_BorraYGuardaPrevio()
    {
        var bcd = new FakeBcdAccessor().Seed("{globalsettings}", "advancedoptions", "true");
        var journal = new UndoJournal();
        var executor = new BcdActionExecutor();
        var action = DeleteAction("{globalsettings}", "advancedoptions");

        var result = await executor.ExecuteAsync(action, ContextFor(bcd, journal));

        Assert.True(result.Success);
        Assert.True(result.Applied);
        Assert.Null(bcd.GetValue("{globalsettings}", "advancedoptions"));
        var entry = Assert.IsType<BcdUndoEntry>(Assert.Single(journal.Entries));
        Assert.Equal("true", entry.PreviousValue);
        Assert.Equal("{globalsettings}", entry.Entry);
    }

    [Fact]
    public async Task Delete_GlobalSettings_Ausente_NoMuta()
    {
        var bcd = new FakeBcdAccessor();
        var journal = new UndoJournal();
        var executor = new BcdActionExecutor();
        var action = DeleteAction("{globalsettings}", "highestmode");

        var before = bcd.MutationCount;
        var result = await executor.ExecuteAsync(action, ContextFor(bcd, journal));

        Assert.True(result.Success);
        Assert.False(result.Applied);
        Assert.Equal(before, bcd.MutationCount);
        Assert.Empty(journal.Entries);
        Assert.Null(bcd.GetValue("{globalsettings}", "highestmode"));
    }

    [Fact]
    public async Task Entrada_NoPermitida_Falla()
    {
        var bcd = new FakeBcdAccessor();
        var journal = new UndoJournal();
        var executor = new BcdActionExecutor();
        var action = SetAction("{invalid}", "safeboot", "minimal");

        var result = await executor.ExecuteAsync(action, ContextFor(bcd, journal));

        Assert.False(result.Success);
        Assert.Contains("no está permitida", result.ErrorMessage, StringComparison.OrdinalIgnoreCase);
        Assert.Empty(journal.Entries);
        Assert.Equal(0, bcd.MutationCount);
    }

    [Fact]
    public async Task ElementoNoPermitidoParaEsaEntrada_Falla()
    {
        var bcd = new FakeBcdAccessor();
        var journal = new UndoJournal();
        var executor = new BcdActionExecutor();

        var a1 = SetAction("{bootmgr}", "safeboot", "minimal");
        var r1 = await executor.ExecuteAsync(a1, ContextFor(bcd, journal));
        Assert.False(r1.Success);
        Assert.Contains("no está permitido", r1.ErrorMessage, StringComparison.OrdinalIgnoreCase);

        var a2 = SetAction("{globalsettings}", "bootmenupolicy", "legacy");
        var r2 = await executor.ExecuteAsync(a2, ContextFor(bcd, journal));
        Assert.False(r2.Success);
        Assert.Contains("no está permitido", r2.ErrorMessage, StringComparison.OrdinalIgnoreCase);

        Assert.Empty(journal.Entries);
        Assert.Equal(0, bcd.MutationCount);
    }

    [Fact]
    public async Task ValorNoPermitido_Falla()
    {
        var bcd = new FakeBcdAccessor();
        var journal = new UndoJournal();
        var executor = new BcdActionExecutor();

        var v1 = SetAction("{bootmgr}", "timeout", "abc");
        var r1 = await executor.ExecuteAsync(v1, ContextFor(bcd, journal));
        Assert.False(r1.Success);
        Assert.Contains("no está permitido", r1.ErrorMessage, StringComparison.OrdinalIgnoreCase);

        var v2 = SetAction("{current}", "bootmenupolicy", "foo");
        var r2 = await executor.ExecuteAsync(v2, ContextFor(bcd, journal));
        Assert.False(r2.Success);
        Assert.Contains("no está permitido", r2.ErrorMessage, StringComparison.OrdinalIgnoreCase);

        var v3 = SetAction("{globalsettings}", "highestmode", "no");
        var r3 = await executor.ExecuteAsync(v3, ContextFor(bcd, journal));
        Assert.False(r3.Success);
        Assert.Contains("no está permitido", r3.ErrorMessage, StringComparison.OrdinalIgnoreCase);

        Assert.Empty(journal.Entries);
        Assert.Equal(0, bcd.MutationCount);
    }

    [Fact]
    public async Task ValorActualNoRestaurable_Falla()
    {
        var bcd = new FakeBcdAccessor().Seed("{current}", "bootmenupolicy", "invalido");
        var journal = new UndoJournal();
        var executor = new BcdActionExecutor();
        var action = SetAction("{current}", "bootmenupolicy", "legacy");

        var result = await executor.ExecuteAsync(action, ContextFor(bcd, journal));

        Assert.False(result.Success);
        Assert.Contains("valor actual no restaurable", result.ErrorMessage, StringComparison.OrdinalIgnoreCase);
        Assert.Empty(journal.Entries);
        Assert.Equal(0, bcd.MutationCount);
        Assert.Equal("invalido", bcd.GetValue("{current}", "bootmenupolicy"));
    }

    [Fact]
    public async Task Deshacer_RestauraEnLaEntradaCorrecta()
    {
        var bcd = new FakeBcdAccessor()
            .Seed("{current}", "bootstatuspolicy", "IgnoreAllFailures")
            .Seed("{globalsettings}", "highestmode", "true");
        var journal = new UndoJournal();
        var executor = new BcdActionExecutor();
        var action = SetAction("{globalsettings}", "highestmode", "true");
        // primero aseguramos que Set con mismo valor no muta, entonces usemos un valor distinto
        // cambiamos a nuevo valor que no existe: borramos y luego seteamos distinto
        var action2 = SetAction("{globalsettings}", "optionsedit", "yes");
        var ctx2 = ContextFor(bcd, journal);
        var r2 = await executor.ExecuteAsync(action2, ctx2);
        Assert.True(r2.Success);
        Assert.True(r2.Applied);
        Assert.Equal("yes", bcd.GetValue("{globalsettings}", "optionsedit"));
        Assert.Equal("IgnoreAllFailures", bcd.GetValue("{current}", "bootstatuspolicy"));
        Assert.Equal("true", bcd.GetValue("{globalsettings}", "highestmode"));

        // Ahora modifiquemos {globalsettings} highestmode a mismo booleano equivalente debería no mutar, pero modifiquemos otro
        var journal2 = new UndoJournal();
        var action3 = DeleteAction("{globalsettings}", "highestmode");
        var r3 = await executor.ExecuteAsync(action3, ContextFor(bcd, journal2));
        Assert.True(r3.Success);
        Assert.True(r3.Applied);
        Assert.Null(bcd.GetValue("{globalsettings}", "highestmode"));
        Assert.Equal("IgnoreAllFailures", bcd.GetValue("{current}", "bootstatuspolicy"));

        var rollback = await journal2.RollbackAsync(UndoCtx(bcd));
        Assert.True(rollback.Success);
        Assert.Equal("true", bcd.GetValue("{globalsettings}", "highestmode"));
        // {current} no debe haber sido tocado
        Assert.Equal("IgnoreAllFailures", bcd.GetValue("{current}", "bootstatuspolicy"));
    }

    [Fact]
    public async Task DryRun_ConEntrada_NoMutaYDescribeLaEntrada()
    {
        var bcd = new FakeBcdAccessor();
        var journal = new UndoJournal();
        var executor = new BcdActionExecutor();
        var action = SetAction("{globalsettings}", "advancedoptions", "true");

        var result = await executor.ExecuteAsync(action, ContextFor(bcd, journal, ExecutionMode.DryRun));

        Assert.True(result.Success);
        Assert.False(result.Applied);
        Assert.Empty(journal.Entries);
        Assert.Equal(0, bcd.MutationCount);
        Assert.Null(bcd.GetValue("{globalsettings}", "advancedoptions"));
        Assert.Contains("{globalsettings}", result.Description);
        Assert.Contains("advancedoptions", result.Description);
    }

    [Fact]
    public async Task SafebootAlternateShell_ActualTrue_SeAcepta()
    {
        var bcd = new FakeBcdAccessor().Seed("{current}", "safebootalternateshell", "true");
        var journal = new UndoJournal();
        var executor = new BcdActionExecutor();
        var action = DeleteAction("{current}", "safebootalternateshell");

        var result = await executor.ExecuteAsync(action, ContextFor(bcd, journal));

        Assert.True(result.Success);
        Assert.True(result.Applied);
        Assert.Null(bcd.GetValue("{current}", "safebootalternateshell"));
        var entry = Assert.IsType<BcdUndoEntry>(Assert.Single(journal.Entries));
        Assert.Equal("true", entry.PreviousValue);
    }
}
