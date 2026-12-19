using Evo.Catalog;
using Evo.Catalog.Model;
using Evo.Core.Enums;
using Evo.Core.Actions;
using Evo.Core.System;
using Xunit;

namespace Evo.Catalog.Tests;

/// <summary>Sección 8 (inicio, apagado y arranque) — 25 capacidades, 7 pares bcd.</summary>
public sealed class Wave5CatalogTests
{
    private static readonly int[] KnownBuilds = [19045, 22631, 26100, 26200];

    private static IReadOnlyList<CapabilityDefinition> LoadAll() =>
        new CatalogLoader()
            .LoadDirectory(Path.Combine(AppContext.BaseDirectory, "capabilities"))
            .SelectMany(d => d.Capabilities)
            .ToList();

    private static IReadOnlyList<CapabilityDefinition> Section8() =>
        LoadAll().Where(d => d.SectionId == 8).OrderBy(d => d.Id, StringComparer.Ordinal).ToList();

    private static readonly string[] AllIds =
    [
        "boot.advanced-options.disable",
        "boot.advanced-options.enable",
        "boot.automatic-repair.disable",
        "boot.automatic-repair.enable",
        "boot.configuration.tune",
        "boot.highest-mode.disable",
        "boot.highest-mode.enable",
        "boot.kernel-parameters.disable",
        "boot.kernel-parameters.enable",
        "boot.logo.hide",
        "boot.logo.show",
        "boot.menu.legacy",
        "boot.menu.standard",
        "boot.spinning-animation.hide",
        "boot.spinning-animation.show",
        "boot.values.view",
        "power.ultimate-performance.disable",
        "power.ultimate-performance.enable",
        "startup.autologon.configure",
        "startup.new-user.initialize",
        "startup.shutdown-apps.force-close",
        "startup.shutdown-time.decrease",
        "startup.startup-delay.disable",
        "startup.user-shell.refresh",
        "startup.user-upgrade.register",
    ];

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

    private static readonly string[] SpecifiedIds =
    [
        "boot.configuration.tune",
        "boot.values.view",
        "power.ultimate-performance.disable",
        "power.ultimate-performance.enable",
        "startup.autologon.configure",
        "startup.new-user.initialize",
        "startup.user-upgrade.register",
    ]; // DESVIACIÓN etapa 17: startup.user-shell.refresh → Implemented (8 a 7 Specified)

    [Fact]
    public void Section8_Carga25CapacidadesConIdsExactos()
    {
        var s8 = Section8();
        Assert.Equal(25, s8.Count);
        Assert.Equal(AllIds, s8.Select(d => d.Id).ToArray());
    }

    [Fact]
    public void Section8_TodasPasanValidadorConPares()
    {
        var s8 = Section8();
        var all = LoadAll();
        var report = new CatalogValidator(KnownBuilds).Validate(new CapabilityCatalog(new CatalogMetadata { Version = "1.0.0", SchemaVersion = 1 }, all));
        Assert.True(report.IsValid, report.ErrorSummary);
        var report8 = new CatalogValidator(KnownBuilds).Validate(new CapabilityCatalog(new CatalogMetadata { Version = "1.0.0", SchemaVersion = 1 }, s8));
        Assert.True(report8.IsValid, report8.ErrorSummary);
    }

    [Fact]
    public void Section8_ConflictsWithSimetrico()
    {
        var s8 = Section8().ToDictionary(d => d.Id, StringComparer.Ordinal);
        foreach (var (a, b) in Pairs)
        {
            Assert.True(s8.ContainsKey(a), $"falta {a}");
            Assert.True(s8.ContainsKey(b), $"falta {b}");
            Assert.Contains(b, s8[a].ConflictsWith);
            Assert.Contains(a, s8[b].ConflictsWith);
        }
    }

    [Fact]
    public void Section8_CadaParTieneExactamenteDosCapacidadesEnConflictoMutuo()
    {
        var s8 = Section8().ToDictionary(d => d.Id, StringComparer.Ordinal);
        foreach (var (a, b) in Pairs)
        {
            var ca = s8[a];
            var cb = s8[b];
            Assert.Single(ca.ConflictsWith);
            Assert.Single(cb.ConflictsWith);
            Assert.Equal(b, ca.ConflictsWith[0]);
            Assert.Equal(a, cb.ConflictsWith[0]);
        }
    }

    [Fact]
    public void Section8_BcdActionsCumplenPolicy()
    {
        var s8 = Section8();
        foreach (var cap in s8)
        {
            foreach (var bcd in cap.Actions.OfType<BcdAction>())
            {
                Assert.True(BcdPolicy.IsEntryAllowed(bcd.Entry), $"{cap.Id} entry no permitida: {bcd.Entry}");
                Assert.True(BcdPolicy.IsElementAllowed(bcd.Entry, bcd.Element), $"{cap.Id} element no permitido para {bcd.Entry}: {bcd.Element}");
                if (bcd.Operation == BcdOperation.Set)
                {
                    Assert.NotNull(bcd.Value);
                    Assert.True(BcdPolicy.IsValueAllowed(bcd.Entry, bcd.Element, bcd.Value!), $"{cap.Id} value no permitido: {bcd.Entry} {bcd.Element}={bcd.Value}");
                }
                else
                {
                    Assert.Equal(BcdOperation.Delete, bcd.Operation);
                    Assert.Null(bcd.Value);
                }
            }
        }
    }

    [Fact]
    public void Section8_SpecifiedTienenActionsVaciasYNotaNoExpresableOVerificado()
    {
        var s8 = Section8().ToDictionary(d => d.Id, StringComparer.Ordinal);
        Assert.Equal(7, SpecifiedIds.Length); // DESVIACIÓN etapa 17: 8→7 (startup.user-shell.refresh Implemented)
        foreach (var id in SpecifiedIds)
        {
            var cap = s8[id];
            Assert.Equal(CapabilityState.Specified, cap.State);
            Assert.Empty(cap.Actions);
            var note = cap.TechnicalNote ?? string.Empty;
            Assert.True(note.Contains("NO EXPRESABLE", StringComparison.Ordinal) || note.Contains("NO VERIFICADO", StringComparison.Ordinal),
                $"{id} technicalNote debe contener NO EXPRESABLE o NO VERIFICADO, tiene: {note[..Math.Min(120, note.Length)]}");
        }
        Assert.Equal(7, s8.Values.Count(d => d.State == CapabilityState.Specified)); // DESVIACIÓN etapa 17: 8→7
        Assert.Equal(18, s8.Values.Count(d => d.State == CapabilityState.Implemented)); // DESVIACIÓN etapa 17: 17→18
    }
}
