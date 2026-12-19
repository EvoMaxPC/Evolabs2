using System.Text;
using Evo.Core.Actions;
using Evo.Core.System;
using Xunit;

namespace Evo.Core.Tests;

public sealed class CommandAllowlistAndDecoderTests
{
    public static TheoryData<string, string[]> TargetCommands => new()
    {
        { "chkdsk.exe", ["/scan", "/perf"] },
        { "sfc.exe", ["/scannow"] },
        { "dism.exe", ["/online", "/cleanup-image", "/restorehealth"] },
    };

    [Theory]
    [MemberData(nameof(TargetCommands))]
    public void DefaultListContainsEachStageTenPair(string fileName, string[] arguments) =>
        Assert.True(CommandAllowlist.Default.IsAllowed(fileName, arguments));

    [Theory]
    [InlineData("sfc.exe", "/verifyonly")]
    [InlineData("sfc.exe", "/scannow /quiet")]
    [InlineData("dism.exe", "/online /cleanup-image /scanhealth")]
    [InlineData("dism.exe", "/online /cleanup-image /restorehealth /NoRestart")]
    [InlineData("chkdsk.exe", "/f")]
    [InlineData("powershell.exe", "-Command Remove-Item C:\\")]
    [InlineData("cmd.exe", "/c whoami")]
    [InlineData("C:\\Windows\\System32\\sfc.exe", "/scannow")]
    public void DefaultListRejectsChangedOrUnreviewedPair(string fileName, string argumentText) =>
        Assert.False(CommandAllowlist.Default.IsAllowed(fileName, argumentText.Split(' ')));

    [Fact]
    public void ExecutableComparisonIsCaseInsensitive() =>
        Assert.True(CommandAllowlist.Default.IsAllowed("SFC.EXE", ["/scannow"]));

    [Fact]
    public void ArgumentComparisonIsCaseSensitiveAndOrdered()
    {
        Assert.False(CommandAllowlist.Default.IsAllowed("dism.exe", ["/ONLINE", "/cleanup-image", "/restorehealth"]));
        Assert.False(CommandAllowlist.Default.IsAllowed("dism.exe", ["/cleanup-image", "/online", "/restorehealth"]));
    }

    [Fact]
    public void EmptyExecutableIsRejected() =>
        Assert.False(CommandAllowlist.Default.IsAllowed(" ", []));

    [Fact]
    public void CallerCannotMutateAllowlistByChangingInputCollection()
    {
        var args = new List<string> { "/scannow" };
        var list = new CommandAllowlist([new CommandSpec("sfc.exe", args)]);
        args[0] = "/verifyonly";
        Assert.True(list.IsAllowed("sfc.exe", ["/scannow"]));
    }

    [Fact]
    public void PublishedArgumentsAreReadOnly()
    {
        var command = Assert.Single(CommandAllowlist.Default.Commands.Where(command => command.FileName == "sfc.exe"));
        Assert.IsNotType<string[]>(command.Arguments);
    }

    [Fact]
    public void NullCommandSequenceIsRejected() =>
        Assert.Throws<ArgumentNullException>(() => new CommandAllowlist(null!));

    [Fact]
    public void EmptyExecutableInDefinitionIsRejected() =>
        Assert.Throws<ArgumentException>(() => new CommandSpec(" ", []));

    [Fact]
    public void DecoderReadsPlainUtf8() =>
        Assert.Equal("reparación ✓", CommandOutputDecoder.Decode(Encoding.UTF8.GetBytes("reparación ✓")));

    [Fact]
    public void DecoderReadsUtf8Bom() =>
        Assert.Equal("salida", CommandOutputDecoder.Decode([0xEF, 0xBB, 0xBF, .. Encoding.UTF8.GetBytes("salida")]));

    [Fact]
    public void DecoderReadsUtf16LittleEndianBom() =>
        Assert.Equal("Windows", CommandOutputDecoder.Decode([0xFF, 0xFE, .. Encoding.Unicode.GetBytes("Windows")]));

    [Fact]
    public void DecoderReadsUtf16BigEndianBom() =>
        Assert.Equal("Windows", CommandOutputDecoder.Decode([0xFE, 0xFF, .. Encoding.BigEndianUnicode.GetBytes("Windows")]));

    [Fact]
    public void DecoderReplacesInvalidUtf8InsteadOfThrowing() =>
        Assert.Equal("�", CommandOutputDecoder.Decode([0xFF]));

    [Fact]
    public void OutputLimitReturnsUnchangedTextBelowLimit() =>
        Assert.Equal("short", CommandOutputDecoder.Limit("short", 5));

    [Fact]
    public void OutputLimitReturnsUnchangedTextAtLimit() =>
        Assert.Equal("abc", CommandOutputDecoder.Limit("abc", 3));

    [Fact]
    public void OutputLimitTruncatesAndMarksLongText() =>
        Assert.Equal("abc\n[salida truncada]", CommandOutputDecoder.Limit("abcdef", 3));

    [Fact]
    public void ZeroOutputLimitProducesMarkerForNonemptyOutput() =>
        Assert.Equal("\n[salida truncada]", CommandOutputDecoder.Limit("x", 0));

    [Fact]
    public void NegativeOutputLimitIsRejected() =>
        Assert.Throws<ArgumentOutOfRangeException>(() => CommandOutputDecoder.Limit("text", -1));

    [Fact]
    public void NullOutputIsRejected() =>
        Assert.Throws<ArgumentNullException>(() => CommandOutputDecoder.Limit(null!, 1));
}
