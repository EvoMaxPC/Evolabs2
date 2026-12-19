using Evo.Core.Confirmation;
using Evo.Core.Enums;
using System.Text;
using System.Threading;
using System.Threading.Tasks;
using System.Windows;

namespace Evo.App;

/// <summary>Proveedor de confirmación para WPF con diálogo real.</summary>
/// <remarks>
/// Muestra un <see cref="System.Windows.MessageBox"/> con el nombre de la
/// capacidad, el riesgo y el resumen de acciones. Devuelve false si el
/// usuario elige "No". Las capacidades <see cref="ConfirmationType.None"/>
/// nunca llegan aquí porque el motor no pide confirmación para ellas.
/// </remarks>
public sealed class WpfConfirmationProvider : IConfirmationProvider
{
    public Task<ConfirmationResponse> ConfirmAsync(
        ConfirmationRequest request,
        CancellationToken cancellationToken = default)
    {
        // El motor ahora llama desde un hilo de fondo (Task.Run), así que el diálogo debe ir al hilo de la ventana.
        var dispatcher = Application.Current?.Dispatcher;
        if (dispatcher != null && !dispatcher.CheckAccess())
        {
            return dispatcher.InvokeAsync(() => ShowDialog(request), System.Windows.Threading.DispatcherPriority.Normal, cancellationToken).Task;
        }

        return Task.FromResult(ShowDialog(request));
    }

    private static ConfirmationResponse ShowDialog(ConfirmationRequest request)
    {
        var mensaje = new StringBuilder();
        mensaje.AppendLine($"¿Desea aplicar '{request.CapabilityName}'?");
        mensaje.AppendLine($"Riesgo: {request.Risk}");
        mensaje.AppendLine($"Tipo de confirmación: {request.Type}");
        if (request.Summary is not null)
        {
            foreach (var linea in request.Summary)
                mensaje.AppendLine($"- {linea}");
        }

        var resultado = MessageBox.Show(
            mensaje.ToString(),
            $"Confirmar: {request.CapabilityName}",
            MessageBoxButton.YesNo,
            MessageBoxImage.Warning);

        return resultado == MessageBoxResult.Yes
            ? ConfirmationResponse.Approve()
            : ConfirmationResponse.Reject("el usuario rechazó la operación");
    }
}
