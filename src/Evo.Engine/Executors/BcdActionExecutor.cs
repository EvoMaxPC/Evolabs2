using Evo.Core.Actions;
using Evo.Core.System;
using Evo.Engine.Execution;
using Evo.Engine.Undo;

namespace Evo.Engine.Executors;

/// <summary>Ejecutor de acciones BCD (bcdedit).</summary>
public sealed class BcdActionExecutor : IActionExecutor
{
    public ActionKind Kind => ActionKind.Bcd;

    public Task<ActionResult> ExecuteAsync(CapabilityAction action, ActionContext context)
    {
        ArgumentNullException.ThrowIfNull(action);
        ArgumentNullException.ThrowIfNull(context);

        if (action is not BcdAction bcdAction)
        {
            return Task.FromResult(ActionResult.Fail(action.Key, "Acción no es de BCD."));
        }

        var validation = BcdPolicy.Validate(bcdAction.Entry, bcdAction.Element, bcdAction.Operation, bcdAction.Value);
        if (validation is not null)
        {
            return Task.FromResult(ActionResult.Fail(action.Key, validation));
        }

        // 3) Sin accesorio -> fail-closed
        if (context.Bcd is null)
        {
            return Task.FromResult(ActionResult.Fail(action.Key, "El accesor BCD no está disponible: no se puede aplicar la acción BCD (fail-closed).", null, Describe(bcdAction)));
        }

        // 4) Leer valor actual (también en DryRun)
        string? current;
        try
        {
            current = context.Bcd.GetValue(bcdAction.Entry, bcdAction.Element);
        }
        catch (Exception ex)
        {
            return Task.FromResult(ActionResult.Fail(action.Key, $"No se pudo leer el valor actual de '{bcdAction.Element}': {ex.Message}", null, Describe(bcdAction)));
        }

        // 5) Valor actual no restaurable
        if (current is not null && !BcdPolicy.IsValueAllowed(bcdAction.Entry, bcdAction.Element, current))
        {
            return Task.FromResult(ActionResult.Fail(action.Key, $"El valor actual '{current}' del elemento '{bcdAction.Element}' no es restaurable: valor actual no restaurable.", current, Describe(bcdAction)));
        }

        // 6) Omitida: Set mismo valor (equivalente) o Delete con ausente
        if (bcdAction.Operation == BcdOperation.Set)
        {
            if (current is not null && BcdPolicy.AreEquivalent(bcdAction.Entry, bcdAction.Element, current, bcdAction.Value!))
            {
                return Task.FromResult(ActionResult.Ok(action.Key, current, current, false, Describe(bcdAction)));
            }
        }
        else // Delete
        {
            if (current is null)
            {
                return Task.FromResult(ActionResult.Ok(action.Key, null, null, false, Describe(bcdAction)));
            }
        }

        // 7) DryRun / Audit: no mutar
        if (!context.Mutates)
        {
            if (bcdAction.Operation == BcdOperation.Set)
            {
                return Task.FromResult(ActionResult.Ok(action.Key, current, $"would-set {bcdAction.Entry} {bcdAction.Element}={bcdAction.Value}", false, Describe(bcdAction)));
            }
            else
            {
                return Task.FromResult(ActionResult.Ok(action.Key, current, $"would-delete {bcdAction.Entry} {bcdAction.Element}", false, Describe(bcdAction)));
            }
        }

        // 8) Mutar dentro de try/catch
        try
        {
            if (bcdAction.Operation == BcdOperation.Set)
            {
                context.Bcd.SetValue(bcdAction.Entry, bcdAction.Element, bcdAction.Value!);
            }
            else
            {
                context.Bcd.DeleteValue(bcdAction.Entry, bcdAction.Element);
            }
        }
        catch (Exception ex)
        {
            return Task.FromResult(ActionResult.Fail(action.Key, $"No se pudo aplicar la acción BCD '{bcdAction.Element}': {ex.Message}", current, Describe(bcdAction)));
        }

        context.Journal.Add(new BcdUndoEntry
        {
            CapabilityId = context.CapabilityId,
            ActionKey = action.Key,
            Description = Describe(bcdAction),
            PreviousState = current,
            Entry = bcdAction.Entry,
            Element = bcdAction.Element,
            PreviousValue = current,
        });

        string? next = bcdAction.Operation == BcdOperation.Set ? bcdAction.Value : null;
        return Task.FromResult(ActionResult.Ok(action.Key, current, next, true, Describe(bcdAction)));
    }

    public string? ReadCurrentState(CapabilityAction action, ActionContext context)
    {
        if (action is not BcdAction bcdAction)
        {
            return null;
        }

        if (context.Bcd is null)
        {
            return null;
        }

        try
        {
            return context.Bcd.GetValue(bcdAction.Entry, bcdAction.Element);
        }
        catch
        {
            return null;
        }
    }

    private static string Describe(BcdAction action) =>
        action.Operation == BcdOperation.Set
            ? $"BCD {action.Entry} {action.Element} = {action.Value}"
            : $"BCD borrar {action.Entry} {action.Element}";
}
