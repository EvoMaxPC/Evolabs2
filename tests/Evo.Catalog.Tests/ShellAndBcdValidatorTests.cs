using Evo.Catalog;
using Evo.Catalog.Model;
using Xunit;

namespace Evo.Catalog.Tests;

public sealed class ShellAndBcdValidatorTests
{
    private static ValidationReport Validate(string json) =>
        new CatalogValidator().Validate(CatalogJson.Parse(json));

    private static string CapabilityWithActions(string id, string actionsJson) => $$"""
        {
          "id": "{{id}}",
          "name": "{{id}}",
          "description": "prueba",
          "sectionId": 9,
          "risk": "Low",
          "securityImpact": "Neutral",
          "privilege": "User",
          "restore": "SessionUndo",
          "reversibility": "Reversible",
          "confirmation": "None",
          "state": "Implemented",
          "variants": ["Evo"],
          "supportedBuilds": [26100],
          "actions": [{{actionsJson}}]
        }
        """;

    private static string DocumentWithActions(string id, string actionsJson) =>
        CatalogJson.Document(CapabilityWithActions(id, actionsJson));

    [Fact]
    public void Shell_ExplorerRefresh_ValidaSinErrores()
    {
        var actions = """{ "type": "shell", "order": 1, "description": "refrescar explorer", "operation": "ExplorerRefresh" }""";
        var json = DocumentWithActions("test.shell.valid", actions);
        var report = Validate(json);
        Assert.DoesNotContain(report.Errors, e => e.Rule == "R-SHELL-OPERATION");
    }

    [Fact]
    public void Shell_OperacionInexistente_ProduceRShellOperation()
    {
        var actions = """{ "type": "shell", "order": 1, "description": "refrescar", "operation": "Inexistente" }""";
        var json = DocumentWithActions("test.shell.inexistente", actions);
        var report = Validate(json);
        Assert.Contains(report.Errors, e => e.Rule == "R-SHELL-OPERATION");
    }

    [Fact]
    public void Shell_OperacionMinusculas_ProduceRShellOperation()
    {
        var actions = """{ "type": "shell", "order": 1, "description": "refrescar", "operation": "explorerrefresh" }""";
        var json = DocumentWithActions("test.shell.minusculas", actions);
        var report = Validate(json);
        Assert.Contains(report.Errors, e => e.Rule == "R-SHELL-OPERATION");
    }

    [Fact]
    public void Bcd_ElementoFueraDePolitica_ProduceRBcdPolicy()
    {
        // advancedoptions no está permitido para {current}
        var actions = """{ "type": "bcd", "order": 1, "description": "bcd", "entry": "{current}", "element": "advancedoptions", "operation": "Delete" }""";
        var json = DocumentWithActions("test.bcd.elemento-fuera", actions);
        var report = Validate(json);
        Assert.Contains(report.Errors, e => e.Rule == "R-BCD-POLICY");
    }

    [Fact]
    public void Bcd_ValorFueraDePolitica_ProduceRBcdPolicy()
    {
        var actions = """{ "type": "bcd", "order": 1, "description": "bcd", "entry": "{current}", "element": "bootmenupolicy", "operation": "Set", "value": "valorInvalido" }""";
        var json = DocumentWithActions("test.bcd.valor-fuera", actions);
        var report = Validate(json);
        Assert.Contains(report.Errors, e => e.Rule == "R-BCD-POLICY");
    }

    [Fact]
    public void Bcd_Valido_NoProduceRBcdPolicy()
    {
        // Par real de section8_startup_shutdown.json: boot.menu.legacy
        var actions = """{ "type": "bcd", "order": 1, "description": "Usar menú clásico", "entry": "{current}", "element": "bootmenupolicy", "operation": "Set", "value": "legacy" }""";
        var json = DocumentWithActions("test.bcd.valido", actions);
        var report = Validate(json);
        Assert.DoesNotContain(report.Errors, e => e.Rule == "R-BCD-POLICY");
    }

    [Fact]
    public void CatalogoReal_NoProduceErroresShellNiBcd()
    {
        var dir = Path.Combine(AppContext.BaseDirectory, "capabilities");
        var docs = new CatalogLoader().LoadDirectory(dir);
        var catalog = new CapabilityCatalog(docs[0].Metadata, docs.SelectMany(d => d.Capabilities));
        var report = new CatalogValidator().Validate(catalog);
        Assert.DoesNotContain(report.Errors, e => e.Rule == "R-SHELL-OPERATION");
        Assert.DoesNotContain(report.Errors, e => e.Rule == "R-BCD-POLICY");
        Assert.True(report.IsValid, report.ErrorSummary);
    }
}
