using Evo.Windows;
using Xunit;

namespace Evo.Windows.Tests;

public class WindowsBcdAccessorTests
{
    private const string SampleOutput = """
        Windows Boot Loader
        -------------------
        identifier              {current}
        device                  partition=C:
        path                    \\Windows\\system32\\winload.exe
        description             Windows 11
        locale                  en-US
        inherit                 {bootloadersettings}
        recoverysequence        {xxxx}
        displaymessageoverride  Recovery
        recoveryenabled         Yes
        isolatedcontext         Yes
        allowedinmemorysettings 0x15000075
        osdevice                partition=C:
        systemroot              \\Windows
        resumeobject            {yyyy}
        nx                      OptIn
        bootmenupolicy          Standard
        safeboot                minimal
        safebootalternateshell     yes
        """;

    [Fact]
    public void Leer_ValorPresente_DevuelveElValor()
    {
        var calls = new List<IReadOnlyList<string>>();
        var accessor = new WindowsBcdAccessor(args =>
        {
            calls.Add(args);
            return new BcdProcessResult(0, SampleOutput);
        });

        var v1 = accessor.GetValue("{current}", "safeboot");
        var v2 = accessor.GetValue("{current}", "safebootalternateshell");

        Assert.Equal("minimal", v1);
        Assert.Equal("yes", v2);
        Assert.Equal(2, calls.Count);
        Assert.Equal(new[] { "/enum", "{current}" }, calls[0]);
        Assert.Equal(new[] { "/enum", "{current}" }, calls[1]);
    }

    [Fact]
    public void Leer_ValorAusente_DevuelveNulo()
    {
        var accessor = new WindowsBcdAccessor(_ => new BcdProcessResult(0, "identifier {current}\ndevice partition=C:"));
        var v = accessor.GetValue("{current}", "safeboot");
        Assert.Null(v);
    }

    [Fact]
    public void Escribir_UsaLosArgumentosExactos()
    {
        IReadOnlyList<string>? captured = null;
        var accessor = new WindowsBcdAccessor(args =>
        {
            captured = args;
            return new BcdProcessResult(0, "");
        });

        accessor.SetValue("{current}", "safeboot", "minimal");

        Assert.NotNull(captured);
        Assert.Equal(new[] { "/set", "{current}", "safeboot", "minimal" }, captured);
    }

    [Fact]
    public void Borrar_UsaLosArgumentosExactos()
    {
        IReadOnlyList<string>? captured = null;
        var accessor = new WindowsBcdAccessor(args =>
        {
            captured = args;
            return new BcdProcessResult(0, "");
        });

        accessor.DeleteValue("{current}", "safeboot");

        Assert.NotNull(captured);
        Assert.Equal(new[] { "/deletevalue", "{current}", "safeboot" }, captured);
    }

    [Fact]
    public void CodigoDeSalidaDistintoDeCero_Lanza()
    {
        var accessor = new WindowsBcdAccessor(_ => new BcdProcessResult(1, "error"));

        Assert.Throws<InvalidOperationException>(() => accessor.GetValue("{current}", "safeboot"));
        Assert.Throws<InvalidOperationException>(() => accessor.SetValue("{current}", "safeboot", "minimal"));
        Assert.Throws<InvalidOperationException>(() => accessor.DeleteValue("{current}", "safeboot"));
    }

    [Fact]
    public void ElementoNoPermitido_NoEjecutaNada()
    {
        var invoked = false;
        var accessor = new WindowsBcdAccessor(_ =>
        {
            invoked = true;
            return new BcdProcessResult(0, "");
        });

        Assert.Throws<ArgumentException>(() => accessor.GetValue("{current}", "invalid"));
        Assert.False(invoked);
        Assert.Throws<ArgumentException>(() => accessor.SetValue("{current}", "invalid", "minimal"));
        Assert.False(invoked);
        Assert.Throws<ArgumentException>(() => accessor.SetValue("{current}", "safeboot", "invalid"));
        Assert.False(invoked);
        Assert.Throws<ArgumentException>(() => accessor.DeleteValue("{current}", "invalid"));
        Assert.False(invoked);
    }

    [Fact]
    public void Leer_GlobalSettings_Custom16000067_UsaEnumCorrecto()
    {
        var calls = new List<IReadOnlyList<string>>();
        var output = "custom:16000067         true\n";
        var accessor = new WindowsBcdAccessor(args =>
        {
            calls.Add(args);
            return new BcdProcessResult(0, output);
        });

        var v = accessor.GetValue("{globalsettings}", "custom:16000067");

        Assert.Equal("true", v);
        Assert.Single(calls);
        Assert.Equal(new[] { "/enum", "{globalsettings}" }, calls[0]);
    }

    [Fact]
    public void Escribir_BootmgrTimeout_UsaArgumentosExactos()
    {
        IReadOnlyList<string>? captured = null;
        var accessor = new WindowsBcdAccessor(args =>
        {
            captured = args;
            return new BcdProcessResult(0, "");
        });

        accessor.SetValue("{bootmgr}", "timeout", "10");

        Assert.NotNull(captured);
        Assert.Equal(new[] { "/set", "{bootmgr}", "timeout", "10" }, captured);
    }

    [Fact]
    public void Borrar_GlobalSettings_Highestmode_UsaArgumentosExactos()
    {
        IReadOnlyList<string>? captured = null;
        var accessor = new WindowsBcdAccessor(args =>
        {
            captured = args;
            return new BcdProcessResult(0, "");
        });

        accessor.DeleteValue("{globalsettings}", "highestmode");

        Assert.NotNull(captured);
        Assert.Equal(new[] { "/deletevalue", "{globalsettings}", "highestmode" }, captured);
    }

    [Fact]
    public void EntradaNoPermitida_NoEjecutaNada()
    {
        var invoked = false;
        var accessor = new WindowsBcdAccessor(_ =>
        {
            invoked = true;
            return new BcdProcessResult(0, "");
        });

        Assert.Throws<ArgumentException>(() => accessor.GetValue("{invalid}", "safeboot"));
        Assert.False(invoked);
        Assert.Throws<ArgumentException>(() => accessor.SetValue("{invalid}", "safeboot", "minimal"));
        Assert.False(invoked);
        Assert.Throws<ArgumentException>(() => accessor.DeleteValue("{invalid}", "safeboot"));
        Assert.False(invoked);
    }

    [Fact]
    public void ElementoNoPermitidoParaEntrada_NoEjecutaNada()
    {
        var invoked = false;
        var accessor = new WindowsBcdAccessor(_ =>
        {
            invoked = true;
            return new BcdProcessResult(0, "");
        });

        Assert.Throws<ArgumentException>(() => accessor.GetValue("{bootmgr}", "safeboot"));
        Assert.False(invoked);
        Assert.Throws<ArgumentException>(() => accessor.SetValue("{globalsettings}", "bootmenupolicy", "legacy"));
        Assert.False(invoked);
        Assert.Throws<ArgumentException>(() => accessor.SetValue("{current}", "highestmode", "true"));
        Assert.False(invoked);
    }
}
