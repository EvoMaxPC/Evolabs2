using Evo.Core.System;
using Evo.Windows;
using Xunit;

namespace Evo.Windows.Tests;

public sealed class WindowsShellAccessorTests
{
    [Fact]
    public void IsElevated_EsIgualAEnvironmentIsPrivilegedProcess()
    {
        var accessor = new WindowsShellAccessor();
        Assert.Equal(Environment.IsPrivilegedProcess, accessor.IsElevated);
    }

    [Fact]
    public void CurrentSessionId_EsMayorOIgualACero()
    {
        var accessor = new WindowsShellAccessor();
        Assert.True(accessor.CurrentSessionId >= 0);
    }

    [Fact]
    public void StopProcess_Inexistente_DevuelveNotRunning()
    {
        var accessor = new WindowsShellAccessor();
        var result = accessor.StopProcess("evo-proceso-inexistente-17", accessor.CurrentSessionId, TimeSpan.FromSeconds(1));
        Assert.Equal(ShellStopOutcome.NotRunning, result);
    }

    [Fact]
    public void WaitForShell_NoLanza()
    {
        var accessor = new WindowsShellAccessor();
        var ex = Record.Exception(() => accessor.WaitForShell(accessor.CurrentSessionId, TimeSpan.Zero));
        Assert.Null(ex);
    }

    [Fact]
    public void StartExplorer_SesionDistinta_LanzaInvalidOperationException()
    {
        var accessor = new WindowsShellAccessor();
        var other = accessor.CurrentSessionId + 1000;
        var ex = Assert.Throws<InvalidOperationException>(() => accessor.StartExplorer(other));
        Assert.Equal("EVO solo inicia explorer.exe en su propia sesión.", ex.Message);
    }
}
