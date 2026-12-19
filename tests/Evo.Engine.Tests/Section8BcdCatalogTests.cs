using Evo.Catalog;
using Evo.Catalog.Model;
using Evo.Core.Actions;
using Evo.Core.Enums;
using Evo.Engine.Execution;
using Evo.Engine.Executors;
using Evo.Engine.Undo;
using Evo.Testing;
using Xunit;

namespace Evo.Engine.Tests;

/// <summary>Sección 8: aplicar y deshacer BCD sobre FakeBcdAccessor.</summary>
public sealed class Section8BcdCatalogTests
{
    private static IReadOnlyList<CapabilityDefinition> LoadAll() =>
        new CatalogLoader()
            .LoadDirectory(Path.Combine(AppContext.BaseDirectory, "capabilities"))
            .SelectMany(d => d.Capabilities)
            .ToList();

    private static IReadOnlyList<CapabilityDefinition> Section8BootImplemented() =>
        LoadAll().Where(d => d.SectionId == 8 && d.Id.StartsWith("boot.", StringComparison.Ordinal) && d.State == CapabilityState.Implemented)
            .OrderBy(d => d.Id, StringComparer.Ordinal).ToList();

    private static readonly (string A, string B)[] Pairs =
    [
        ("boot.advanced-options.disable", "boot.advanced-options.enable"),
        ("boot.automatic-repair.disable", "boot.automatic-repair.enable"),
        ("boot.highest-mode.disable", "boot.highest-mode.enable"),
        ("boot.kernel-parameters.disable", "boot.kernel-parameters.enable"),
        ("boot.logo.hide", "boot.logo.show"),
        ("boot.menu.legacy", "boot.menu.standard"),
        ("boot.spinning-animation.hide", "boot.spinning-animation.show"),
    ];

    private static ActionContext ContextFor(FakeBcdAccessor bcd, UndoJournal journal) => new()
    {
        Registry = new FakeRegistryAccessor(),
        Services = new FakeServiceAccessor(),
        Tasks = new FakeTaskAccessor(),
        Processes = new FakeProcessAccessor(),
        Commands = new FakeCommandRunner(),
        Mode = ExecutionMode.Execute,
        Journal = journal,
        CapabilityId = "test.section8",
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

    private static async Task ApplyAllAsync(CapabilityDefinition cap, FakeBcdAccessor bcd, UndoJournal journal)
    {
        var executor = new BcdActionExecutor();
        foreach (var action in cap.Actions.OfType<BcdAction>().OrderBy(a => a.Order))
        {
            var result = await executor.ExecuteAsync(action, ContextFor(bcd, journal));
            Assert.True(result.Success, $"{cap.Id} fallo al aplicar {action.Element} {action.Operation}: {result.ErrorMessage}");
        }
    }

    private static string? Snapshot(FakeBcdAccessor bcd, string entry, string element) => bcd.GetValue(entry, element);

    [Theory]
    [MemberData(nameof(BootImplementedIds))]
    public async Task BootImplemented_AplicarYDeshacer_DejaAccesorIgualQueInicio(string capabilityId)
    {
        var cap = LoadAll().Single(d => d.Id == capabilityId);
        var bcd = new FakeBcdAccessor();
        var journal = new UndoJournal();

        await ApplyAllAsync(cap, bcd, journal);
        // Deshacer debe dejar vacío como al inicio
        var rollback = await journal.RollbackAsync(UndoCtx(bcd));
        Assert.True(rollback.Success);

        // Verificar que todas las entradas afectadas volvieron a vacío (ningún valor persistido)
        foreach (var bcdAction in cap.Actions.OfType<BcdAction>())
        {
            Assert.Null(Snapshot(bcd, bcdAction.Entry, bcdAction.Element));
        }
        // Además, si había journal entries, todas fueron revertidas; si la acción fue Delete sobre vacío, no hay entry pero tampoco mutación
        // El accesor debe estar vacío para todos los elementos conocidos de la sección
        Assert.Equal(0, CountStoredValues(bcd));
    }

    public static TheoryData<string> BootImplementedIds()
    {
        var data = new TheoryData<string>();
        foreach (var id in Section8BootImplemented().Select(d => d.Id))
            data.Add(id);
        return data;
    }

    [Theory]
    [MemberData(nameof(PairsData))]
    public async Task Pares_AplicarAYLuegoB_LlevaAlEstadoDeB(string idA, string idB)
    {
        var all = LoadAll().ToDictionary(d => d.Id, StringComparer.Ordinal);
        var capA = all[idA];
        var capB = all[idB];
        var bcd = new FakeBcdAccessor();
        var journal = new UndoJournal();

        await ApplyAllAsync(capA, bcd, journal);
        await ApplyAllAsync(capB, bcd, journal);

        // El estado tras A+B debe ser igual al de aplicar solo B desde vacío
        var expected = new FakeBcdAccessor();
        var expectedJournal = new UndoJournal();
        await ApplyAllAsync(capB, expected, expectedJournal);

        // Comparar todos los valores relevantes (entradas/elementos de ambas capacidades)
        var elements = capA.Actions.OfType<BcdAction>().Concat(capB.Actions.OfType<BcdAction>())
            .Select(a => (a.Entry, a.Element)).Distinct().ToList();
        foreach (var (entry, element) in elements)
        {
            Assert.Equal(expected.GetValue(entry, element), bcd.GetValue(entry, element));
        }
    }

    public static TheoryData<string, string> PairsData()
    {
        var data = new TheoryData<string, string>();
        foreach (var (a, b) in Pairs)
        {
            data.Add(a, b);
            data.Add(b, a);
        }
        return data;
    }

    private static int CountStoredValues(FakeBcdAccessor bcd)
    {
        // Usar reflexión para contar valores almacenados: FakeBcdAccessor guarda en _store
        var field = typeof(FakeBcdAccessor).GetField("_store", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance)!;
        var store = (Dictionary<string, Dictionary<string, string>>)field.GetValue(bcd)!;
        return store.Values.Sum(inner => inner.Count);
    }
}
