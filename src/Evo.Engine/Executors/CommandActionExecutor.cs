using Evo.Core.Actions;
using Evo.Engine.Execution;
using Evo.Engine.Undo;
using Evo.Core.System;

namespace Evo.Engine.Executors;

/// <summary>
/// Ejecuta comandos externos vía <see cref="Evo.Core.System.ICommandRunner"/>.
/// No es reversible: se anota en el diario como no restaurable.
/// </summary>
public sealed class CommandActionExecutor : IActionExecutor
{
    private readonly Evo.Core.Actions.CommandAllowlist _allowlist;

    public CommandActionExecutor(Evo.Core.Actions.CommandAllowlist? allowlist = null)
    {
        _allowlist = allowlist ?? Evo.Core.Actions.CommandAllowlist.Default;
    }

    public ActionKind Kind => ActionKind.Command;

    public async Task<ActionResult> ExecuteAsync(CapabilityAction action, ActionContext context)
    {
        ArgumentNullException.ThrowIfNull(action);
        ArgumentNullException.ThrowIfNull(context);

        if (action is not CommandAction commandAction)
        {
            return ActionResult.Fail(action.Key, "Acción no es de comando.");
        }

        if (commandAction.TimeoutSeconds is < 1 or > 3600)
        {
            return ActionResult.Fail(action.Key, "Timeout de comando fuera del intervalo permitido.");
        }

        if (!_allowlist.IsAllowed(commandAction.FileName, commandAction.Arguments))
        {
            return ActionResult.Fail(action.Key, "Comando bloqueado: el par ejecutable/argumentos no está en la lista permitida.");
        }

        if (!context.Mutates)
        {
            return ActionResult.Ok(
                action.Key, null, $"would-run: {commandAction.CommandLine}", false,
                Describe(commandAction));
        }

        using var timeout = CancellationTokenSource.CreateLinkedTokenSource(context.CancellationToken);
        timeout.CancelAfter(TimeSpan.FromSeconds(commandAction.TimeoutSeconds));
        CommandResult result;
        try
        {
            result = await context.Commands
                .RunCommandAsync(commandAction.FileName, commandAction.Arguments, timeout.Token)
                .ConfigureAwait(false);
            context.CancellationToken.ThrowIfCancellationRequested();
            if (timeout.IsCancellationRequested)
            {
                return TimedOut(commandAction);
            }
        }
        catch (OperationCanceledException) when (context.CancellationToken.IsCancellationRequested)
        {
            // La cancelación del llamante debe llegar al coordinador para que
            // informe Cancelled y ejecute el rollback; no es un timeout.
            throw;
        }
        catch (OperationCanceledException) when (timeout.IsCancellationRequested)
        {
            return TimedOut(commandAction);
        }

        var allowed = commandAction.IgnoreExitCode
                      || commandAction.AllowedExitCodes.Contains(result.ExitCode);

        if (!allowed)
        {
            var detail = string.IsNullOrWhiteSpace(result.StandardError)
                ? result.StandardOutput
                : result.StandardError;
            return ActionResult.Fail(
                action.Key,
                $"El comando '{commandAction.CommandLine}' devolvió {result.ExitCode}: {detail}".Trim(),
                description: Describe(commandAction));
        }

        context.Journal.Add(new CommandUndoEntry
        {
            CapabilityId = context.CapabilityId,
            ActionKey = action.Key,
            Description = Describe(commandAction),
            PreviousState = null,
        });

        return ActionResult.Ok(
            action.Key, null, $"exit={result.ExitCode}", true, Describe(commandAction));
    }

    public string? ReadCurrentState(CapabilityAction action, ActionContext context) => null;

    private static ActionResult TimedOut(CommandAction action) =>
        ActionResult.Fail(
            action.Key,
            $"El comando excedió el tiempo límite de {action.TimeoutSeconds} segundos.",
            description: Describe(action));

    private static string Describe(CommandAction action) => $"Comando: {action.CommandLine}";
}

/// <summary>Entrada de diario para comandos: no hay operación inversa.</summary>
public sealed record CommandUndoEntry : UndoJournalEntry
{
    public override UndoEntryOutcome Restore(IUndoContext context)
    {
        // Un comando arbitrario no tiene inversa declarada; el rollback no
        // inventa una. Es no reversible por definición. Documentado como
        // limitación en docs/reports/paso7.md.
        ArgumentNullException.ThrowIfNull(context);

        return new UndoEntryOutcome
        {
            ActionKey = ActionKey,
            Description = Description,
            Result = UndoRestoreResult.NotReversible,
        };
    }
}
