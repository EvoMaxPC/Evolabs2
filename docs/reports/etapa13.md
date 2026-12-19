# Etapa 13 — Aplicar, Simular y Deshacer asíncronos

## 1. RESUMEN
En la etapa 13 `Simular`, `Aplicar` y `Deshacer` dejaron de bloquear la ventana. `MainViewModel` expone `IsBusy` y los métodos `SimulateAsync`, `ApplyAsync` y `UndoAsync` con `CancellationToken`. El trabajo pesado (`IsAvailableAsync`, `EngineCoordinator.ExecuteAsync`, `UndoJournal.RollbackAsync`) corre en `Task.Run` y la ventana queda usable. Se agregó barra de progreso indeterminada y botón Cancelar, y `WpfConfirmationProvider` usa `Dispatcher` para mostrar el diálogo desde el hilo de fondo. Los métodos sincrónicos se eliminaron y los tests usan las variantes `Async`.

## 2. CAMBIOS POR ARCHIVO
- `src/Evo.App/MainViewModel.cs`: agrega `IsBusy`, reemplaza `Simulate`/`Apply`/`Undo` por `SimulateAsync`/`ApplyAsync`/`UndoAsync` con `CancellationToken`, `Task.Run`, manejo de `OperationCanceledException` y rechazo de segunda operación con mensaje de ocupación.
- `src/Evo.App/MainWindow.xaml`: agrega `ProgressBar` `BusyBar` indeterminada y `Button` `CancelButton` en el `StackPanel` superior.
- `src/Evo.App/MainWindow.xaml.cs`: convierte `Simulate_Click`, `Apply_Click`, `Undo_Click` a `async void` con `try/catch` y `finally`, crea `CancellationTokenSource`, llama a los métodos `Async`, implementa `SetBusy`, `Cancel_Click` y bloqueo de `Closing` cuando `IsBusy` es verdadero.
- `src/Evo.App/WpfConfirmationProvider.cs`: lleva el `MessageBox` al hilo de la ventana con `Dispatcher.InvokeAsync` y agrega `using` de `System.Threading` y `System.Threading.Tasks`.
- `tests/Evo.App.Tests/AsyncApplyTests.cs`: archivo nuevo con 5 pruebas `ApplyAsync_DevuelveElControlAntesDeQueTermineElPuntoDeRestauracion`, `ApplyAsync_SinProteccionDelSistema_RechazaSinMutar`, `ApplyAsync_ConTokenCancelado_NoLanzaExcepcion`, `IsBusy_EsVerdaderoDuranteLaOperacionYFalsoAlTerminar`, `ApplyAsync_RechazaUnaSegundaOperacionMientrasHayUnaEnCurso`.
- `tests/Evo.App.Tests/Tests.cs`: actualiza los tests que usaban `Simulate`/`Apply`/`Undo` para usar `await SimulateAsync`/`ApplyAsync`/`UndoAsync` con métodos `async Task`.
- `tests/Evo.App.Tests/UndoTests.cs`: actualiza los tests de deshacer para usar `await ApplyAsync`/`SimulateAsync`/`UndoAsync`.
- `tests/Evo.Windows.Tests/UndoRealRegistryTest.cs`: actualiza el test con registro real para usar `await ApplyAsync`/`UndoAsync`.
- `docs/reports/etapa13.md`: informe de la etapa 13.

## 3. EVIDENCIA DE CI
- BASE: `bb978b6aed583fd869e6285b38b664ff24fe2540` (main, merge PR #4).
- Código (último commit antes del informe): `bb437f1a5d89fb06a79a3dd3e49794341d70e7a4` (fix: corregir firma OnClosing para CancelEventHandler).
- `dotnet-ci` push `47732170508` success para `bb437f1a5d89fb06a79a3dd3e49794341d70e7a4`.
- `dotnet-ci` pull_request `47732175072` success para `bb437f1a5d89fb06a79a3dd3e49794341d70e7a4`.
- `ledger-verify` push `47732170474` success para `bb437f1a5d89fb06a79a3dd3e49794341d70e7a4`.
- `Publish exe` push 47732170632 success para `bb437f1a5d89fb06a79a3dd3e49794341d70e7a4`.
- dotnet: total 417 passed 417 failed 0 en windows-2025 y total 417 passed 417 failed 0 en windows-11-arm.
- pytest: 601 passed, 0 failed.

## 4. CIFRAS (antes/después)
| Métrica | Antes (bb978b6a) | Después (bb437f1a) |
|---|---:|---:|
| Capacidades | 144 | 144 |
| Implemented | 94 | 94 |
| Specified | 50 | 50 |
| dotnet total | 412 | 417 |
| dotnet passed | 412 | 417 |
| dotnet failed | 0 | 0 |
| pytest | 601 | 601 |
| rangos-build.md | 94/50 | 94/50 |

## 5. DESVIACIONES
- async void en los manejadores de la ventana: `Simulate_Click`, `Apply_Click` y `Undo_Click` son `async void` como única excepción permitida, con `try/catch (Exception)` que muestra el mensaje en `ResultsText` y `finally` que libera la ventana. `SetBusy` deshabilita `SectionsList`, muestra `BusyBar` y habilita `CancelButton`.
- Task.Run para sacar el trabajo del hilo de la ventana: `IsAvailableAsync`, `coordinator.ExecuteAsync` y `journal.RollbackAsync` corren dentro de `await Task.Run(async () => ...)`. El token no se pasa a `Task.Run`, se pasa a `coordinator.ExecuteAsync`. `Deshacer` no usa el token, la vuelta atrás nunca se cancela. `OperationCanceledException` se captura y se agrega "Operación cancelada.".
- El botón Cancelar cancela Aplicar y Simular pero no Deshacer, y al cancelar el ejecutor mata el proceso del comando en curso: `Cancel_Click` llama `_cts?.Cancel()`; el `ProcessCommandRunner` observa el token y, al cancelarse, mata el proceso del comando y todo su árbol (`Kill(entireProcessTree: true)`).
- No se puede cerrar la ventana durante una operación: `Closing` con `e.Cancel = true` y `MessageBox` que explica que hay una operación en curso y debe esperar.
- Dispatcher en WpfConfirmationProvider: el diálogo se invoca con `Application.Current.Dispatcher.InvokeAsync` porque el motor llama desde el hilo de fondo; se agregaron `using System.Threading` y `System.Threading.Tasks`.
- Los métodos sincrónicos se eliminaron y los tests usan los Async: `Simulate`/`Apply`/`Undo` ya no existen, los tests de `Evo.App.Tests` y `Evo.Windows.Tests` fueron migrados a `await SimulateAsync`/`ApplyAsync`/`UndoAsync` con métodos `async Task` sin perder `Assert` ni pruebas.
- El botón Cancelar queda habilitado durante Deshacer pero no hace nada, porque la vuelta atrás nunca se cancela: `UndoAsync` recibe el token y no lo usa.
- `SimulateAsync` y `ApplyAsync` repiten unas 45 líneas (armado del plan, del coordinador, del diario y del contexto) que antes estaban en `ExecuteCapability`, método que se eliminó. Queda como deuda de limpieza: extraer un método privado común en una etapa posterior.
- Cambió el orden de los rechazos en `ApplyAsync`: ahora la comprobación de tareas programadas va antes que la del punto de restauración, y antes era al revés. Para una capacidad con tareas programadas y sin Protección del sistema, el mensaje ahora es "no disponible todavía (tareas programadas)".
- La prueba `ApplyAsync_ConTokenCancelado_NoLanzaExcepcion` solo comprueba que no se lanza excepción; no comprueba qué mensaje queda ni que no haya cambios en el registro.

## 6. NO VERIFICADO
No hay prueba automática de la ventana en CI. El comportamiento real de la ventana, el Dispatcher, la barra de progreso `BusyBar` y el botón Cancelar en Windows real no se verifica en el runner. Requiere ejecución manual en escritorio.

## 7. PRUEBA EN VM (pendiente del usuario)
Solo en máquina virtual con snapshot, nunca en equipo real. Para probar Aplicar: crear snapshot, abrir la ventana, elegir una capacidad que requiera punto de restauración, pulsar Aplicar y comprobar que la ventana responde mientras corre, pulsar Cancelar y verificar que aparece "Operación cancelada.", intentar cerrar durante la operación y comprobar que se bloquea con aviso. Luego completar una operación sin cancelar y verificar que IsBusy vuelve a falso y el resultado aparece.
