using Evo.Core.Actions;
using Evo.Core.System;
using Evo.Engine.Execution;
using Evo.Engine.Undo;

namespace Evo.Engine.Executors;

/// <summary>Ejecutor de acciones de refresco del shell.</summary>
public sealed class ShellActionExecutor : IActionExecutor
{
    public ActionKind Kind => ActionKind.Shell;

    public async Task<ActionResult> ExecuteAsync(CapabilityAction action, ActionContext context)
    {
        ArgumentNullException.ThrowIfNull(action);
        ArgumentNullException.ThrowIfNull(context);

        if (action is not ShellAction shellAction)
        {
            return ActionResult.Fail(action.Key, "Acción no es de shell.");
        }

        var validation = ShellPolicy.Validate(shellAction.Operation);
        if (validation is not null)
        {
            return ActionResult.Fail(action.Key, validation, null, Describe(shellAction));
        }

        if (context.Shell is null)
        {
            return ActionResult.Fail(action.Key, "El accesor del shell no está disponible: no se puede aplicar la acción de shell (fail-closed).", null, Describe(shellAction));
        }

        var sessionId = context.Shell.CurrentSessionId;
        if (sessionId < 1)
        {
            return ActionResult.Fail(action.Key, "No se pudo determinar la sesión interactiva (sesión no interactiva).", null, Describe(shellAction));
        }

        if (!context.Mutates)
        {
            return ActionResult.Ok(action.Key, null, $"would-refresh {shellAction.Operation} en sesión {sessionId}", false, Describe(shellAction));
        }

        if (!ShellPolicy.TryGet(shellAction.Operation, out var policy))
        {
            // Ya validado arriba, pero fail-closed por seguridad
            return ActionResult.Fail(action.Key, validation ?? $"Operación de shell no permitida: {shellAction.Operation}", null, Describe(shellAction));
        }

        // Secuencia que muta dentro de Task.Run
        ActionResult? failureResult = null;
        Exception? accessorException = null;

        try
        {
            await Task.Run(() =>
            {
                foreach (var proc in policy.Processes)
                {
                    context.CancellationToken.ThrowIfCancellationRequested();

                    ShellStopOutcome outcome;
                    try
                    {
                        outcome = context.Shell.StopProcess(proc, sessionId, ShellPolicy.StopWait);
                    }
                    catch (Exception ex)
                    {
                        accessorException = ex;
                        failureResult = ActionResult.Fail(action.Key, ex.Message, null, Describe(shellAction));
                        return;
                    }

                    if (outcome == ShellStopOutcome.DidNotStop)
                    {
                        failureResult = ActionResult.Fail(action.Key, $"El proceso '{proc}' no se pudo detener.", null, Describe(shellAction));
                        return;
                    }

                    // NotRunning se tolera
                    if (failureResult is not null || accessorException is not null)
                    {
                        return;
                    }
                }

                if (policy.RestoreShell)
                {
                    context.CancellationToken.ThrowIfCancellationRequested();

                    bool recovered;
                    try
                    {
                        recovered = context.Shell.WaitForShell(sessionId, ShellPolicy.RecoveryWait);
                    }
                    catch (Exception ex)
                    {
                        accessorException = ex;
                        failureResult = ActionResult.Fail(action.Key, ex.Message, null, Describe(shellAction));
                        return;
                    }

                    if (recovered)
                    {
                        return;
                    }

                    if (!context.Shell.IsElevated)
                    {
                        try
                        {
                            context.Shell.StartExplorer(sessionId);
                        }
                        catch (Exception ex)
                        {
                            accessorException = ex;
                            failureResult = ActionResult.Fail(action.Key, ex.Message, null, Describe(shellAction));
                            return;
                        }

                        try
                        {
                            recovered = context.Shell.WaitForShell(sessionId, ShellPolicy.RelaunchWait);
                        }
                        catch (Exception ex)
                        {
                            accessorException = ex;
                            failureResult = ActionResult.Fail(action.Key, ex.Message, null, Describe(shellAction));
                            return;
                        }

                        if (!recovered)
                        {
                            failureResult = ActionResult.Fail(action.Key, "El shell no se restauró tras reiniciar el Explorador.", null, Describe(shellAction));
                            return;
                        }
                    }
                    else
                    {
                        // Elevado: nunca iniciar
                        try
                        {
                            recovered = context.Shell.WaitForShell(sessionId, ShellPolicy.RelaunchWait);
                        }
                        catch (Exception ex)
                        {
                            accessorException = ex;
                            failureResult = ActionResult.Fail(action.Key, ex.Message, null, Describe(shellAction));
                            return;
                        }

                        if (!recovered)
                        {
                            failureResult = ActionResult.Fail(action.Key, "Windows no relanzó el Explorador y EVO no lo inicia desde un proceso elevado", null, Describe(shellAction));
                            return;
                        }
                    }
                }
            }, context.CancellationToken).ConfigureAwait(false);
        }
        catch (OperationCanceledException)
        {
            throw;
        }

        if (accessorException is not null && failureResult is not null)
        {
            return failureResult;
        }

        if (failureResult is not null)
        {
            return failureResult;
        }

        context.Journal.Add(new ShellUndoEntry
        {
            CapabilityId = context.CapabilityId,
            ActionKey = action.Key,
            Description = Describe(shellAction),
            PreviousState = null,
        });

        return ActionResult.Ok(action.Key, null, $"refreshed {shellAction.Operation} en sesión {sessionId}", true, Describe(shellAction));
    }

    public string? ReadCurrentState(CapabilityAction action, ActionContext context)
    {
        if (action is not ShellAction)
        {
            return null;
        }

        if (context.Shell is null)
        {
            return null;
        }

        var sessionId = context.Shell.CurrentSessionId;
        if (sessionId < 1)
        {
            return null;
        }

        try
        {
            return context.Shell.WaitForShell(sessionId, TimeSpan.Zero) ? "ShellRunning" : "ShellNotRunning";
        }
        catch
        {
            return null;
        }
    }

    private static string Describe(ShellAction action) => $"Shell {action.Operation}";
}

/// <summary>Entrada de diario para shell: el rollback no restaura nada.</summary>
public sealed record ShellUndoEntry : UndoJournalEntry
{
    public override UndoEntryOutcome Restore(IUndoContext context)
    {
        ArgumentNullException.ThrowIfNull(context);

        return new UndoEntryOutcome
        {
            ActionKey = ActionKey,
            Description = Description,
            Result = UndoRestoreResult.NotReversible,
        };
    }
}
