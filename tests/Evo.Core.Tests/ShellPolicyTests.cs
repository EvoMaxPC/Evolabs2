using System.Text.Json;
using Evo.Core.Actions;
using Evo.Core.System;
using Xunit;

namespace Evo.Core.Tests;

public sealed class ShellPolicyTests
{
    [Fact]
    public void OperationsContieneExactamenteDosConProcesosExactos()
    {
        Assert.Equal(2, ShellPolicy.Operations.Count);
        Assert.True(ShellPolicy.Operations.ContainsKey("ShellRefresh"));
        Assert.True(ShellPolicy.Operations.ContainsKey("ExplorerRefresh"));

        var shell = ShellPolicy.Operations["ShellRefresh"];
        Assert.Equal("ShellRefresh", shell.Name);
        Assert.Equal(new[] { "ShellExperienceHost", "explorer" }, shell.Processes);
        Assert.True(shell.RestoreShell);

        var explorer = ShellPolicy.Operations["ExplorerRefresh"];
        Assert.Equal("ExplorerRefresh", explorer.Name);
        Assert.Equal(new[] { "explorer" }, explorer.Processes);
        Assert.True(explorer.RestoreShell);

        Assert.Equal(TimeSpan.FromSeconds(5), ShellPolicy.StopWait);
        Assert.Equal(TimeSpan.FromSeconds(5), ShellPolicy.RecoveryWait);
        Assert.Equal(TimeSpan.FromSeconds(15), ShellPolicy.RelaunchWait);
    }

    [Fact]
    public void TryGet_DistingueMayusculas_YNullVacioFalso()
    {
        Assert.False(ShellPolicy.TryGet("explorerrefresh", out _));
        Assert.False(ShellPolicy.TryGet("SHELLREFRESH", out _));
        Assert.False(ShellPolicy.TryGet(null, out _));
        Assert.False(ShellPolicy.TryGet("", out _));
        Assert.False(ShellPolicy.TryGet(" ", out _));
        Assert.False(ShellPolicy.TryGet("Invalid", out _));

        Assert.True(ShellPolicy.TryGet("ShellRefresh", out var s1));
        Assert.Equal("ShellRefresh", s1.Name);
        Assert.True(ShellPolicy.TryGet("ExplorerRefresh", out var s2));
        Assert.Equal("ExplorerRefresh", s2.Name);
    }

    [Fact]
    public void Validate_NuloSiValida_MensajeSiNo()
    {
        Assert.Null(ShellPolicy.Validate("ShellRefresh"));
        Assert.Null(ShellPolicy.Validate("ExplorerRefresh"));

        var msg = ShellPolicy.Validate("explorerrefresh");
        Assert.NotNull(msg);
        Assert.Contains("Operación de shell no permitida", msg);

        var msg2 = ShellPolicy.Validate(null);
        Assert.NotNull(msg2);
        Assert.Contains("Operación de shell no permitida", msg2);

        var msg3 = ShellPolicy.Validate("");
        Assert.NotNull(msg3);
    }

    [Fact]
    public void DeserializaYReserializaShellAction()
    {
        const string json = """{"type":"shell","order":1,"description":"x","operation":"ExplorerRefresh"}""";
        var options = new JsonSerializerOptions { PropertyNameCaseInsensitive = true };
        var action = JsonSerializer.Deserialize<CapabilityAction>(json, options);
        var shell = Assert.IsType<ShellAction>(action);
        Assert.Equal(1, shell.Order);
        Assert.Equal("x", shell.Description);
        Assert.Equal("ExplorerRefresh", shell.Operation);
        Assert.Equal(ActionKind.Shell, shell.Kind);

        var json2 = JsonSerializer.Serialize<CapabilityAction>(shell);
        var action2 = JsonSerializer.Deserialize<CapabilityAction>(json2, new JsonSerializerOptions { PropertyNameCaseInsensitive = true });
        var shell2 = Assert.IsType<ShellAction>(action2);
        Assert.Equal("ExplorerRefresh", shell2.Operation);
        Assert.Equal(1, shell2.Order);
    }

    [Fact]
    public void ReserializaPreservaOperation()
    {
        var original = new ShellAction
        {
            Order = 2,
            Description = "test",
            Operation = "ShellRefresh",
        };
        var json = JsonSerializer.Serialize<CapabilityAction>(original);
        Assert.Contains("\"operation\":\"ShellRefresh\"", json);
        var des = JsonSerializer.Deserialize<CapabilityAction>(json, new JsonSerializerOptions { PropertyNameCaseInsensitive = true });
        var shell = Assert.IsType<ShellAction>(des);
        Assert.Equal("ShellRefresh", shell.Operation);
    }
}
