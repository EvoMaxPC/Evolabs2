using Evo.Core.System;
using Xunit;

namespace Evo.Engine.Tests;

public class BcdPolicyTests
{
    [Theory]
    [InlineData("{current}", "safeboot", "minimal")]
    [InlineData("{current}", "safeboot", "network")]
    [InlineData("{current}", "safebootalternateshell", "yes")]
    [InlineData("{current}", "safebootalternateshell", "true")]
    [InlineData("{current}", "safebootalternateshell", "YES")]
    [InlineData("{current}", "bootstatuspolicy", "IgnoreAllFailures")]
    [InlineData("{current}", "bootstatuspolicy", "DisplayAllFailures")]
    [InlineData("{current}", "bootmenupolicy", "legacy")]
    [InlineData("{current}", "bootmenupolicy", "standard")]
    [InlineData("{globalsettings}", "advancedoptions", "true")]
    [InlineData("{globalsettings}", "advancedoptions", "yes")]
    [InlineData("{globalsettings}", "optionsedit", "true")]
    [InlineData("{globalsettings}", "highestmode", "yes")]
    [InlineData("{globalsettings}", "custom:16000067", "true")]
    [InlineData("{globalsettings}", "custom:16000069", "yes")]
    [InlineData("{bootmgr}", "timeout", "0")]
    [InlineData("{bootmgr}", "timeout", "10")]
    [InlineData("{bootmgr}", "timeout", "99999")]
    public void FilasValidas_SonPermitidas(string entry, string element, string value)
    {
        Assert.True(BcdPolicy.IsEntryAllowed(entry));
        Assert.True(BcdPolicy.IsElementAllowed(entry, element));
        Assert.True(BcdPolicy.IsValueAllowed(entry, element, value));
    }

    [Theory]
    [InlineData("{invalid}", "safeboot", "minimal")]
    [InlineData("{current}", "invalidelement", "minimal")]
    [InlineData("{globalsettings}", "safeboot", "minimal")]
    [InlineData("{bootmgr}", "safeboot", "minimal")]
    [InlineData("{globalsettings}", "bootmenupolicy", "legacy")]
    [InlineData("{bootmgr}", "bootmenupolicy", "legacy")]
    [InlineData("{current}", "safeboot", "invalido")]
    [InlineData("{current}", "bootmenupolicy", "foo")]
    [InlineData("{bootmgr}", "timeout", "abc")]
    [InlineData("{bootmgr}", "timeout", "123456")] // 6 dígitos
    [InlineData("{bootmgr}", "timeout", "")]
    [InlineData("{bootmgr}", "timeout", " ")]
    [InlineData("{bootmgr}", "timeout", "-1")]
    [InlineData("{bootmgr}", "timeout", "+10")]
    [InlineData("{bootmgr}", "timeout", "10.5")]
    [InlineData("{current}", "safeboot", "")]
    [InlineData("{current}", "", "minimal")]
    [InlineData("", "safeboot", "minimal")]
    [InlineData("{globalsettings}", "highestmode", "no")]
    [InlineData("{globalsettings}", "highestmode", "false")]
    [InlineData("{globalsettings}", "highestmode", "on")]
    [InlineData("{globalsettings}", "highestmode", "off")]
    public void Rechazos_NoPermitidos(string entry, string element, string value)
    {
        // Si la entrada no es permitida, todo falla; si el elemento no corresponde a la entrada, también
        var entryAllowed = BcdPolicy.IsEntryAllowed(entry);
        var elementAllowed = BcdPolicy.IsElementAllowed(entry, element);
        var valueAllowed = BcdPolicy.IsValueAllowed(entry, element, value);
        // Al menos uno debe ser falso para estos casos
        Assert.False(entryAllowed && elementAllowed && valueAllowed);
    }

    [Theory]
    [InlineData("{current}", "safebootalternateshell", "yes", "true")]
    [InlineData("{current}", "safebootalternateshell", "YES", "true")]
    [InlineData("{globalsettings}", "advancedoptions", "Yes", "TRUE")]
    [InlineData("{globalsettings}", "highestmode", "true", "yes")]
    public void Equivalencia_Booleano_YesTrue(string entry, string element, string a, string b)
    {
        Assert.True(BcdPolicy.AreEquivalent(entry, element, a, b));
        Assert.True(BcdPolicy.AreEquivalent(entry, element, b, a));
    }

    [Theory]
    [InlineData("{bootmgr}", "timeout", "010", "10")]
    [InlineData("{bootmgr}", "timeout", "0010", "10")]
    [InlineData("{bootmgr}", "timeout", "00000", "0")]
    [InlineData("{bootmgr}", "timeout", "10", "10")]
    [InlineData("{bootmgr}", "timeout", "0", "0")]
    public void Equivalencia_Entero_Numerica(string entry, string element, string a, string b)
    {
        Assert.True(BcdPolicy.AreEquivalent(entry, element, a, b));
    }

    [Theory]
    [InlineData("{bootmgr}", "timeout", "10", "11")]
    [InlineData("{current}", "safeboot", "minimal", "network")]
    [InlineData("{current}", "safebootalternateshell", "yes", "minimal")]
    public void NoEquivalentes_Distintos(string entry, string element, string a, string b)
    {
        Assert.False(BcdPolicy.AreEquivalent(entry, element, a, b));
    }

    [Fact]
    public void Entrada_CaseInsensitive()
    {
        Assert.True(BcdPolicy.IsEntryAllowed("{CURRENT}"));
        Assert.True(BcdPolicy.IsEntryAllowed("{GlobalSettings}"));
        Assert.True(BcdPolicy.IsEntryAllowed("{BOOTMGR}"));
        Assert.True(BcdPolicy.IsElementAllowed("{CURRENT}", "SAFEBOOT"));
        Assert.True(BcdPolicy.IsValueAllowed("{CURRENT}", "SAFEBOOT", "MINIMAL"));
    }

    [Fact]
    public void Timeout_6Digitos_Rechazado()
    {
        Assert.False(BcdPolicy.IsValueAllowed("{bootmgr}", "timeout", "100000"));
        Assert.False(BcdPolicy.IsValueAllowed("{bootmgr}", "timeout", "123456"));
    }
}
