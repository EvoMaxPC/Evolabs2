# ADR-0005 — Expresividad del motor: claves, tareas y servicios

- **Estado**: Aceptado (ampliado en la etapa 10 con ejecución restringida de comandos)
- **Decide**: qué operaciones del pin puede aplicar el motor sin romper ADR-0003
  (reversibilidad honesta) y cómo se deshacen exactamente
- **Contexto de código**: `src/Evo.Core/Actions/CapabilityAction.cs`
  (`RegistryDeleteKey`, `TaskCreate`), `src/Evo.Core/Actions/ConcreteActions.cs`
  (`RegistryDeleteKeyAction`, `TaskCreateAction`),
  `src/Evo.Core/System/IRegistryAccessor.cs` (`IRegistryTreeReader`,
  `IRegistryKeyCreator`), `src/Evo.Core/System/ITaskAccessor.cs`
  (`CreateTask`, `DeleteTask`, `TaskDefinition`),
  `src/Evo.Engine/Executors/RegistryDeleteKeyExecutor.cs`,
  `src/Evo.Engine/Executors/RegistryCreateKeyExecutor.cs`,
  `src/Evo.Engine/Executors/TaskCreateExecutor.cs`,
  `src/Evo.Engine/Executors/ServiceActionExecutor.cs`,
  `src/Evo.Engine/Undo/UndoJournal.cs`,
  `src/Evo.Testing/FakeRegistryAccessor.cs`, `src/Evo.Testing/FakeTaskAccessor.cs`
- **Sustituye**: los huecos de expresividad declarados en `docs/reports/paso10.md`
  (`DeleteKey` omitido, tarea `AutoRegBackup` no expresable, `w32tm`/`lfsvc` sin
  acción de servicio)

## Contexto

Hasta el paso 10 el motor tenía cinco tipos de acción y una regla tácita: **sólo
se declara lo que se sabe deshacer**. Eso dejó tres huecos escritos y medidos:

1. **Borrado de clave completa.** Atlas usa `Operation = 'DeleteKey'` (por
   ejemplo, `Toggles/Interface/Home.psd1`). El motor sólo sabía borrar *valores*,
   así que esas líneas se omitían y se declaraban en la descripción.
2. **Crear una tarea.** `WPFFeatureRegBackup` registra la tarea `AutoRegBackup`
   con `Register-ScheduledTask`. El motor sólo sabía habilitar o deshabilitar una
   tarea **existente**.
3. **Crear una clave vacía.** Atlas usa `Operation = 'AddKey'` (por ejemplo,
   `Interface/Home.psd1` y `qol/shell/disable-network-location-wizard.psd1`).
   El motor sólo sabía escribir valores, así que la clave no se creaba.
4. **Arrancar o parar un servicio.** El enum `ServiceOperation` ya tenía `Start`
   y `Stop`, pero ninguna capacidad los usaba y el deshacer sólo restauraba el
   estado cuando la operación no era `SetStartupType` (caso que nunca se daba).

Los tres primeros huecos afectan a capacidades ya publicadas:
`explorer.home.hide`, `system.registry-backup.enable`, `system.time.ntp-servers`
y `system.location.consent-deny`. El cuarto (`AddKey`) se cerró en el paso 12 y
es la sección 6 de este documento.

## Decisión

### 1. Las acciones nuevas, con contrato cerrado

- **`registryDeleteKey`** (`RegistryDeleteKeyAction`): `hive`, `keyPath`,
  `recursive` (por defecto `false`, que es lo que hace el pin), `order`,
  `description`. El discriminador JSON es exactamente `registryDeleteKey`.
- **`taskCreate`** (`TaskCreateAction`): `taskPath`, `taskName`, `execute`,
  `arguments`, `trigger` (`Daily` | `OnLogon`), `triggerAt` (`HH:mm` con
  `Daily`), `userId` (`System` en el pin), `runLevel` (`Highest` | `Limited`),
  `taskDescription`, `overwrite` (por defecto `false`).
- **`registryCreateKey`** (paso 12, `RegistryCreateKeyAction`): `hive`,
  `keyPath`, `order`, `description`. Se detalla en §6.

Las acciones **no** llevan `line`: la línea del pin va en la `provenance` de la
capacidad, como en las oleadas 2 y 3 (`CapabilityAction` es polimórfica y su
contrato se mantiene cerrado; el cargador estricto ignora propiedades
desconocidas, pero el generador no las escribe).

### 2. Borrado de clave: instantánea antes de borrar (fail-closed)

En `ExecutionMode.Execute` y sólo si la clave existe, el ejecutor:

1. exige que el accesor implemente `IRegistryTreeReader` (subclaves y valores);
   si no, **falla sin borrar**;
2. toma una instantánea recursiva (`RegistryKeySnapshot`: valores con su
   `RegistryValueKind` y su dato, subclaves, ramas vacías);
3. si la instantánea lanza o supera `RegistrySnapshotLimits`
   (profundidad 16, 4096 valores, 1024 claves), **falla sin borrar**;
4. borra y guarda `RegistryDeleteKeyUndoEntry` con la instantánea.

El deshacer recrea cada clave (también las vacías, vía `IRegistryKeyCreator`),
cada valor con su tipo y su dato, en el orden del árbol. En `DryRun` y `Audit`
no se muta nada y se informa de lo que se borraría. Si la clave no existe, la
acción es un **no-op registrado** y el deshacer no crea nada.

### 3. Creación de tarea: la inversa es borrar la creada

- Si la tarea **no existía**: se crea y el diario la borra
  (`DeleteTask`).
- Si existía y `overwrite = false`: **falla sin tocar nada** (no se pisa una
  tarea ajena en silencio).
- Si existía y `overwrite = true`: se captura el estado previo
  (habilitada/deshabilitada) y el deshacer la devuelve a ese estado, **no** la
  borra.

Una creación que lanza no deja entrada en el diario: no se promete un deshacer
de algo que no se aplicó.

### 4. Servicios: tipo de inicio y estado de ejecución, por separado

- `SetStartupType` cambia **sólo** el tipo: `StatusChanged = false`.
- `Start` / `Stop` cambian **sólo** el estado: `StartupTypeChanged = false`.
- Un fallo al arrancar o al parar devuelve `ActionResult.Fail` y el coordinador
  revierte en LIFO lo ya aplicado de la capacidad.
- El deshacer restaura primero el tipo de inicio y después el estado: al revés,
  arrancar un servicio que quedó `Disabled` falla con `ERROR_SERVICE_DISABLED`.

### 4-bis. El ORDEN de las acciones de servicio es semántico

Como el diario se deshace en **LIFO**, la última acción es la primera en
revertirse. Para dejar un servicio «parado y deshabilitado» con deshacer correcto
hay que declarar **primero la parada y después el tipo de inicio**:

```
Stop(1) → SetStartupType Disabled(2)   → rollback: startup(2), then start(1)   OK
SetStartupType Disabled(1) → Stop(2)   → rollback: stop(2), then startup(1)   arranca
                                         con el servicio aún deshabilitado → 1058
```

`Stop` sobre un servicio ya parado es inocuo, así que el orden elegido no añade
efectos. `location_service_actions()` lo emite así desde el paso 11 y
`FakeServiceAccessor.StartService` imita el 1058 para que el orden equivocado
falle en los tests.

### 5. Lo que NO cambia

- **Comandos y procesos siguen sin inversa.** `CommandUndoEntry.Restore` no hace
  nada, y así se declara. Por eso `w32tm /config /update` y `w32tm /resync` **no
  se ejecutan**: se escriben en la descripción y en la procedencia de
  `system.time.ntp-servers`.
- No se inventan accesores reales de Windows en este paso (REQ-004): las
  interfaces se amplían y los fakes las implementan; el ejecutor real de
  `IRegistryTreeReader` sobre el registro llega con la capa de sistema.
- No se cambia `SecurityImpact` de ninguna capacidad sin evidencia del pin.

### 6. Creación de clave: el deshacer borra sólo lo que ella creó

`registryCreateKey` (`RegistryCreateKeyAction`) tiene contrato cerrado: `hive`,
`keyPath`, `order`, `description`. **No** lleva `line` (va en la procedencia),
no admite patrones ni recursión, y el validador rechaza `keyPath` vacío o con
comodín (`R-ACTION`).

`RegistryCreateKeyExecutor`, en `ExecutionMode.Execute`:

1. Si el accesor no implementa `IRegistryKeyCreator` → **falla sin tocar nada**:
   no se promete un deshacer que no se sabe hacer.
2. Si la clave **ya existe** → **no-op registrado**, sin mutación y **sin entrada
   de diario**. Crear algo que existe no es un cambio, y borrarlo al deshacer
   destruiría estado previo (`ExistedBefore` no se escribe porque no hubo nada
   que deshacer).
3. Si **no existe** → se crea, se comprueba que existe y el diario apunta
   `RegistryCreateKeyUndoEntry` con `PreviousState = "absent"`; el deshacer la
   **borra, y no de forma recursiva**. Una clave que existía y tenía subárbol no
   pasa nunca por este camino, así que el deshacer no puede borrar datos ajenos.

En `DryRun` y `Audit` se informa `would-create` (o `would-create: ya existía
(no-op)`) y no se muta nada. `ReadCurrentState` devuelve `present`/`absent`
**antes** de crear, que es justo de lo que depende el deshacer.

Con esto, dos `AddKey` del pin son capacidades: `explorer.home.restore` (§10) y
`system.network.location-wizard.disable` (§9). El tercero —
`qol/taskbar/config-pins.ps1:11` — sigue declarado como hueco: crea `Taskband`,
escribe `FavoritesVersion=3` y borra dos valores, todo en una clave que no
existe de fábrica; publicarlo entero es del siguiente paso, no de este.

### 7. Comandos externos de ejecución restringida

`CommandAction` se ejecuta únicamente si el par exacto (`fileName`, `arguments`
completos y ordenados) coincide con `CommandAllowlist.Default`, lista compilada
inmutable. No se permiten comodines, coincidencia parcial ni ejecutables
suministrados por ruta. `ignoreExitCode` por defecto es `false`; `successExitCodes`
por defecto es `[0]`; `timeoutSeconds` por defecto es `600` y admite valores de
1 a 3600. Si `ignoreExitCode` es verdadero, prevalece sobre la lista de códigos.
La validación del catálogo aplica la allowlist a todas las acciones de
capacidades `Implemented`; el ejecutor y el runner vuelven a verificarla para
cerrar el paso de ejecución.

La capacidad `repair.dism-restore-health` ejecuta el vector de WinUtil
(`/online /cleanup-image /restorehealth`). La variante de Atlas
`RepairWindowsComponents.ps1:14` agrega `/NoRestart`; esa variante no se expresa
en el catálogo ni se incluye en la allowlist. Es un límite conocido de la
expresión del catálogo: no se permite sustituir ni ampliar el vector aprobado.

El runner Windows resuelve el binario desde `System32` (o `Sysnative` cuando
corresponde), construye `ProcessStartInfo.ArgumentList`, fija
`UseShellExecute=false`, drena stdout/stderr simultáneamente, limita cada salida
a 32 Ki caracteres y decodifica como UTF-8 con detección BOM. Nunca construye una
línea de shell a partir de argumentos. La cancelación y el timeout terminan el
proceso y sus descendientes; se devuelve error y el coordinador hace rollback de
las acciones reversibles anteriores. La acción de comando no posee inversa:
`CommandUndoEntry` informa `NotReversible` y no simula restauración. Un comando
solo se incorpora a la allowlist tras revisión de su par exacto.

## Consecuencias

- **Positivas**: cuatro capacidades cierran su hueco sin bajar la promesa de
  deshacer, y el paso 12 cierra el de `AddKey` para dos de las tres apariciones;
  los que quedan (`config-pins`, comandos) están escritos con su motivo.
- **Negativas / límites declarados**:
  - La instantánea se toma **en memoria**: una clave enorme no se borra
    (fail-closed) en vez de intentarlo con riesgo de perder el deshacer.
  - Un borrado recursivo puede borrar la clave padre si se queda vacía (el
    accesor borra la clave y su subárbol, y una clave sin valores no tiene por
    qué sobrevivir); el diario devuelve el subárbol pedido, no la clave padre.
    Medido en `Wave4EngineTests.DeleteKey_RestoresTheWholeSubtreeWithTypesAndData`
    con el fake, que sí se comporta así.
  - Crear una tarea registra la tarea, no valida después que Windows la acepte
    (eso es del accesor real).
- **Pruebas**: `tests/Evo.Engine.Tests/Wave4EngineTests.cs` (ejecutar, deshacer
  exacto, dry-run, clave inexistente, instantánea que falla, límite superado,
  fallo a mitad con reversión, puerta de punto de restauración; y para la
  creación: `CreateKey_CreatesTheEmptyKeyAndUndoDeletesIt`,
  `CreateKey_ExistingKeyIsANoOpAndUndoDoesNotDeleteIt`,
  `CreateKey_DryRunDoesNotMutate`, `CreateKey_WithoutKeyCreatorFailsClosed`,
  `CreateKey_GoesThroughTheRestorePointGate`,
  `CreateKey_ReadCurrentStateReportsPresence`) y
  `tests/Evo.Catalog.Tests/Wave4CatalogTests.cs` (validador acepta/rechaza,
  incluidas las creaciones mal formadas).
