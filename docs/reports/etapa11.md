# ETAPA 11 — servicio real de punto de restauración

## 1. RESUMEN

Estado: completado. Se implementó el backend WMI `SystemRestore` en `root\default` con `System.Management` 8.0.0 y la clase `WindowsRestorePointService` que expone `IRestorePointService`. La creación usa `CreateRestorePoint(Description, 12, 100)` con tipo `MODIFY_SETTINGS` y evento `BEGIN_SYSTEM_CHANGE`. Antes de crear se pone `SystemRestorePointCreationFrequency` en 0 y se restaura en `finally`. `IsAvailable` verifica política `DisableSR` y `IsReachable`. El `Id` es el `SequenceNumber` verificado. `MainWindow` usa el servicio real y `MainViewModel` muestra el mensaje nuevo cuando la protección no está disponible. `AcceptNoRestorePoint` no se expone en UI.

## 2. CAMBIOS POR ARCHIVO

- `src/Evo.Windows/Evo.Windows.csproj`: agrega `System.Management` 8.0.0.
- `src/Evo.Windows/ISystemRestoreBackend.cs`: nuevo, interfaz `ISystemRestoreBackend` y record `RestorePointInfo`.
- `src/Evo.Windows/SystemManagementRestoreBackend.cs`: nuevo, implementa WMI con `ManagementClass` y `ManagementObjectSearcher`.
- `src/Evo.Windows/WindowsRestorePointService.cs`: nuevo, `WindowsRestorePointService` con `IsAvailableAsync` y `CreateAsync` con `Task.Run`, `ConfigureAwait(false)` y verificación de punto nuevo.
- `src/Evo.App/MainWindow.xaml.cs`: reemplaza `FakeRestorePointService { Available = false }` por `new WindowsRestorePointService()` y comentario actualizado.
- `src/Evo.App/MainViewModel.cs`: cambia mensaje de `Requiere punto de restauración: pendiente` a `Requiere punto de restauración y la Protección del sistema no está disponible`.
- `docs/adr/ADR-0004-puntos-de-restauracion.md`: estado pasa a `Aceptado (etapa 11)` y agrega secciones Evidencia, Decisión etapa 11, Límites y Validación en VM.
- `tests/Evo.Windows.Tests/WindowsRestorePointServiceTests.cs`: nuevo, 14 tests con fakes para política, backend, frecuencia, cancelación, truncado, interbloqueo y servicio real.
- `tests/Evo.App.Tests/Tests.cs`: actualiza mensaje pendiente y agrega `Apply_SinPuntoDisponible_MuestraElMensajeNuevo`.
- `tests/test_paso8d.py`: renombra test a `test_el_adr_0004_esta_aceptado_y_declara_la_llamada_real` y exige `System.Management` y `SystemRestorePointCreationFrequency`.

## 3. EVIDENCIA DE CI

- SHA código: `78f4144203ad51af1d524c08e86f01f565330f6f` (`git log -1 --format=%H -- src tests`), HEAD `48440243c9fa60d8ada6d3fb43b7ee5f8b752d0d`.
- `dotnet-ci` pull_request 47156223335 success para 48440243c9fa60d8ada6d3fb43b7ee5f8b752d0d y 47155341051 success para 78f41442, `ledger-verify` push 47156203679 success para 48440243c9fa60d8ada6d3fb43b7ee5f8b752d0d.
- Runners Windows: `windows-2025` y `windows-11-arm` con `total=403 passed=403 failed=0` en cada uno (medido en `ci-report` `runs/47156223335-dotnet-<runner>/test-summary.txt` y `runs/47155341051-dotnet-<runner>/test-summary.txt` con 388 antes y 403 después).
- Pytest: `599 passed, 2 warnings` en local y en `ci-report` `ci-out/pytest.txt` del run 47156203679 y 47155341043.

## 4. CIFRAS (antes/después)

| Métrica | Antes | Después |
| --- | ---: | ---: |
| Tests .NET por runner | 388 | 403 |
| Pytest | 599 | 599 |
| Capacidades | 144 | 144 |
| Implemented | 91 | 91 |
| Specified | 53 | 53 |
| Stub | 0 | 0 |
| Acciones totales | 358 | 358 |

Capacidades 144 / Implemented 91 / Specified 53 / acciones 358 sin cambios. El aumento de tests .NET de 388 a 403 corresponde a los 14 tests de `WindowsRestorePointServiceTests` más 1 test nuevo en `Evo.App.Tests`.

## 5. DESVIACIONES

(a) Backend WMI con System.Management 8.0.0 en lugar del Checkpoint-Computer del pin de WinUtil (tweaks.json:914 usa powershell.exe, aquí se usa ManagementClass root\default:SystemRestore).
(b) El servicio no habilita la Protección del sistema con Enable-ComputerRestore; WinUtil sí lo hace en tweaks.json:911 si no hay puntos, aquí IsAvailable devuelve false y el motor aborta.
(c) SystemRestorePointCreationFrequency se pone en 0 antes de crear y se restaura en finally (o se borra si no existía), fuera del diario de deshacer; el valor temporal no es una acción del catálogo.
(d) IsAvailable es verificación aproximada por política DisableSR y backend IsReachable; la autoridad es crear y verificar que aparezca un nuevo SequenceNumber con misma descripción.
(e) La UI queda ocupada durante la creación porque MainViewModel llama IsAvailableAsync().GetAwaiter().GetResult() de forma síncrona en el hilo de ventana; el servicio evita interbloqueo con Task.Run y ConfigureAwait(false).
(f) Mensaje cambiado de Requiere punto de restauración: pendiente a Requiere punto de restauración y la Protección del sistema no está disponible; antes: "Requiere punto de restauración: pendiente (cap.rp2)." después: "Requiere punto de restauración y la Protección del sistema no está disponible (cap.rp2)." y nuevo test Apply_SinPuntoDisponible_MuestraElMensajeNuevo verifica el nuevo texto.
(g) Test renombrado de test_el_adr_0004_esta_propuesto_y_no_implementa_la_llamada_real a test_el_adr_0004_esta_aceptado_y_declara_la_llamada_real; antes exigía "Estado**: propuesto" y solo FakeRestorePointService.cs, después exige "Estado**: Aceptado" y System.Management, SystemRestorePointCreationFrequency, NO VERIFICADO y ambas implementaciones FakeRestorePointService.cs y WindowsRestorePointService.cs.
(h) Ninguna cifra fija de catálogo cambió, antes=después en 144/91/53/358; el único cambio de cifra es el total de tests .NET de 388 antes a 403 después medido en ci-report, y el test de mensaje actualizado antes=pendiente después=nuevo texto.

## 6. NO VERIFICADO

- Nombre y valor exacto WMI `SystemRestore.CreateRestorePoint` con `RestorePointType=12` (`MODIFY_SETTINGS`) y `EventType=100` (`BEGIN_SYSTEM_CHANGE`) en `root\default` no verificado en este repositorio ni en runners Server 2025/ARM.
- Comportamiento ante límite de frecuencia de Windows: retorno 0 sin crear punto visible, detectado por verificación posterior; valor por defecto de `SystemRestorePointCreationFrequency` en 24H2/25H2 no verificado.
- Detección exacta de protección activa en `C:` solo por política `DisableSR` y `IsReachable`; estado por volumen del proveedor no consultado directamente no verificado.
- Tiempo de creación del punto (segundos a minutos) y timeout de 5 minutos no verificado en CI.
- Comportamiento en Windows 10 22H2 no verificado; todo lo anterior validado en VM del usuario, no en CI.

## 7. PRUEBA EN VM (pendiente del usuario)

1. Preparar VM Windows 11 24H2 y Windows 10 22H2 con snapshot limpio y Protección del sistema activada en `C:` (uso 5%).
2. Ejecutar `Get-ComputerRestorePoint | Format-Table SequenceNumber,Description,CreationTime` y anotar máximo SequenceNumber.
3. Abrir EVO CLEAN y aplicar capacidad High con `Restore=RestorePoint`; debe crear punto y mostrar `Punto de restauración: <id>` en `ResultsText` y en resumen con `RestorePointId`.
4. Ejecutar de nuevo `Get-ComputerRestorePoint` y verificar nuevo punto con SequenceNumber mayor y Description `EVO CLEAN — <capability.Id>`.
5. Restaurar snapshot, desactivar Protección (o poner `DisableSR=1`), reiniciar si requiere, aplicar misma capacidad; la app debe mostrar `Requiere punto de restauración y la Protección del sistema no está disponible (<capability.Id>).` y no mutar (diario vacío).
6. Repetir en 22H2 y documentar diferencias de códigos y tiempos; dejar `AcceptNoRestorePoint` sin UI hasta ADR nuevo.
