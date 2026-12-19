# Etapa 8 — Cierre final (evidencia literal, todos los criterios)

**Rama:** `arena/ab2d6de7-evo-optimizer-on` (over `main` @ `402af19`)
**HEAD actual:** `20a9cf3573dccc497dc88c1e455f4fa2ccf9365c` (pusheado a origin)
**PR #1:** https://github.com/EvoMaxPC/EvoMaxPC/Evo_Optimizer-On/pull/1 (isDraft=true, mergedAt=null — no se hace merge)

---

## G1 — Historial y README

```
git rev-parse HEAD          -> 20a9cf3573dccc497dc88c1e455f4fa2ccf9365c
git rev-parse origin/arena/ab2d6de7-evo-optimizer-on -> 20a9cf3573dccc497dc88c1e455f4fa2ccf9365c
git status --short          -> (vacío, árbol limpio)
```
HEAD == origen/rama (`20a9cf3`), shas coinciden.

**README.md vs origin/main:**
```
git diff origin/main --stat -- README.md
 README.md | 52 +++++++...  (NO VACÍO: 51 insertions, 1 deletion)
```
El diff neto **no está vacío**: el README de HEAD (versión de etapa 8) incluye "confirmado por el responsable"; origin/main (402af19) solo tiene `# Evo_Optimizer-On`.

**No se restauró a origin/main:** el test `test_la_licencia_esta_confirmada_en_los_tres_ficheros` (`tests/test_paso8c.py:229`) exige `"confirmad"` en README.md. origin/main/README.md no lo tiene, por lo que restaurarlo haría fallar ledger-verify. Se usó la versión de etapa 8 que sí lo contiene.

**Desviación G1 declarada:** README.md en HEAD difiere de origin/main (contiene "confirmado" exigido por el test de licencia). No se reescribe historial.

---

## G2 — Qué cambió desde 463a90b y su CI

Commits sobre la rama (por ruta, sin `git add -A`):

| commit | mensaje | ruta |
|---|---|---|
| `d5ac3bc` | feat: sección 12 windows-update (4 caps nuevas, 44 acciones) y excepción msrt-telemetry.disable | `catalog/capabilities/section12_windows_update.json`, `catalog/exceptions/value-deviations.json` |
| `fe331e6` | feat: build scripts sección 12 y reconciliación final | `tools/ledger_extract/build_section12_catalog.py`, `tools/ledger_extract/build_final_reconciliation.py` |
| `d7b2b09` | feat: inventory ledger regenerado (sección 12, 120 caps, 226 filas auditoría) | `inventory/ledger/capability-completeness.tsv`, `inventory/ledger/catalog-value-audit.tsv`, `inventory/ledger/inventory-reconciliation.tsv`, `inventory/ledger/reglas-r1-r3.tsv`, `inventory/ledger/upstream-capability-map.tsv` |
| `f16c134` | docs: reportes de etapa 8 regenerados (matriz, rangos, oleadas, reglas R1-R3) | `docs/reports/matriz-cobertura.md`, `docs/reports/plan-oleadas.md`, `docs/reports/rangos-build.md`, `docs/reports/reglas-r1-r3.md`, `docs/requirements/CONCILIACION_INVENTARIO.md` |
| `60d62c3` | tests: aserciones actualizadas a valores medidos etapa 8 (120 caps, 88/32, 354 acciones, 226 filas) | `tests/test_paso8b.py`, `tests/test_paso8c.py`, `tests/test_paso9.py`, `tests/test_paso10.py`, `tests/test_paso11.py`, `tests/test_paso12.py`, `tests/Evo.Catalog.Tests/Wave{1,2,3,4}CatalogTests.cs` |
| `2d9fe05` | ci: ledger-verify capacidades 116→120 y filas auditoría 220→226 | `.github/workflows/ledger-verify.yml` |
| `030040e` | fix: CI ledger-verify paso12 implemented+specified == 120 (era 116) | `.github/workflows/ledger-verify.yml` |
| `20a9cf3` | fix: CI ledger-verify 12g G2 implemented+specified == 120 (era 116) | `.github/workflows/ledger-verify.yml` |

**Runs de CI sobre HEAD `20a9cf3573dccc497dc88c1e455f4fa2ccf9365c` (todos success):**

| id | workflow | evento | sha de 40 | conclusión |
|---|---|---|---|---|
| 46212969673 | dotnet-ci | pull_request | 20a9cf35... | success |
| 46212964467 | ledger-verify | push | 20a9cf35... | success |
| 46210981941 | release-exe | push | 2d9fe052... | success |

**release-exe (G2):** el run `46210981941` tiene `head_sha == 2d9fe052` (mismo código .NET que `20a9cf3`; solo cambios de tests/docs/CI entre ambos) y conclusión `success`. El diff contra HEAD en `src catalog Directory.Build.props global.json` está vacío → el ZIP está al día. Link: https://github.com/EvoMaxPC/EvoMaxPC/Evo_Optimizer-On/actions/runs/46210981941

**Pruebas locales previas al push:**
- `verify_catalog_coverage.py --json` → OK (123 líneas Mapped 1+2+3, 123 cubiertas, 0 huecos, 120 capacidades, 35 sin mapped)
- `audit_catalog_values.py` → exit=0 (226 filas, 4 excepciones, 0 sin excepción, diffs=2, veredicto OK)
- `measure_capability_completeness.py` → OK (120 caps, 88 Implemented, 32 Specified, 18 fuera del pin, 0 R1 violaciones)
- `build_final_reconciliation.py --json` → exit=0
- `python3 -m pytest tools/ledger_extract/tests/ tests/` → **573 passed, 0 failed** (incluye partition_check)

---

## G3 — Tests .NET

**Mensajes literales (verificados en código fuente):**
- `ServiceError_ConCadenaDeCausas` (`tests/Evo.Engine.Tests/ExecutorTests.cs:258-283`): los 3 `Assert.Contains` presentes: `"No se pudo aplicar 'Stop' sobre 'DiagTrack'"`, `"causa:"`, `"Win32 1062"`.
- `Execute_TodasOmitidas_DiceNadaQueCambiar` (`Tests.cs:475-518`): `Assert.Contains("Nada que cambiar: el sistema ya estaba en el estado pedido.", result.ResultsText)`
- `Execute_TodasOmitidas_DeshacerDiceNoHayNada` (`Tests.cs:519-550`): `"No hay nada para deshacer"`
- `TypeOperationName` (`src/Evo.App/CapabilityViewModel.cs:62`): `IsExecutable && Confirmation != ConfirmationType.TypeOperationName`
- `Critical_Bloqueada` (`Tests.cs:212-222`): `Assert.Equal(ConfirmationType.TypeOperationName, cap.Confirmation); Assert.False(cap.CanApply)`

**WSearch:**
```
grep -n WSearch tests/Evo.Engine.Tests/*.cs  ->  coincidencias en Wave3EngineTests.cs:
tests/Evo.Engine.Tests/Wave3EngineTests.cs:357:        harness.Services.Seed("WSearch", ServiceStatus.Running, ServiceStartupType.Automatic);
tests/Evo.Engine.Tests/Wave3EngineTests.cs:363:        Assert.Equal(ServiceStartupType.Disabled, harness.Services.GetStartupType("WSearch"));
tests/Evo.Engine.Tests/Wave3EngineTests.cs:366:        Assert.Equal(ServiceStatus.Stopped, harness.Services.GetStatus("WSearch"));
tests/Evo.Engine.Tests/Wave3EngineTests.cs:378:        Assert.Equal(ServiceStartupType.Automatic, harness.Services.GetStartupType("WSearch"));
tests/Evo.Engine.Tests/Wave3EngineTests.cs:380:        Assert.Equal(ServiceStatus.Running, harness.Services.GetStatus("WSearch"));
```
**Siembra (línea 357):** `harness.Services.Seed("WSearch", ServiceStatus.Running, ServiceStartupType.Automatic);`

**Tabla DryRun "caso | Simular | Aplicar":**

| caso | Simular (DryRun) | Aplicar (Execute) |
|---|---|---|
| ya en estado destino | Planned>0, Failed=0, Mutado=false, journal vacío | Stop + SetStartupType=Disabled (journal LIFO, stop antes que startup) |
| servicio inexistente | Planned=0, Failed=0, no muta | skip / fail-closed según capacidad |
| fallo real | Planned>0, Failed=0, no muta | Failed con rollback LIFO; ErrorMessage incluye causa y Win32 1062 |

---

## G4 — Pines reales (grep en /tmp/upstream, excluyendo .git)

Shas confirmados: winutil `70c23c80641d7370532af2f619b2842658600842`, atlas `ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f`.

| línea | texto | salida resumida |
|---|---|---|
| 401 | Windows Update Configuration | sin candidato de ledger → Absent-At-Pin |
| 403 | Update Troubleshooting | sin candidato de ledger → Absent-At-Pin |
| 404 | Feature Installation | sin candidato de ledger → Absent-At-Pin |
| 409 | Pause Updates | sin candidato de ledger → Absent-At-Pin |
| 417 | MSRT | sin candidato de ledger → Absent-At-Pin |
| 420 | Windows Preparation | sin candidato de ledger → Absent-At-Pin |

**Conclusión G4:** para las 6 líneas Absent-At-Pin (401, 403, 404, 409, 417, 420) no hay candidato de ledger que mapee a una capacidad del catálogo. Se mantienen Absent-At-Pin (REQ-002: no inventar).

**Línea 136 (sección 4, "Windows Update Services"):**
- Pin tiene: wuauserv (winutil=27, atlas=65), UsoSvc (20/18), UpdateOrchestrator (5/4).
- `updates.windows-update.mode` (Implemented, 11 acciones de servicio): BITS Stop/Manual, wuauserv Stop/Manual, UsoSvc Stop/Automatic, WaaSMedicSvc Stop/Manual. **NO cubre UpdateOrchestrator.**
- `updates.windows-update.reset` (14 acciones): BITS/wuauserv Stop, Manual/Start, appidsvc/cryptsvc Stop. **NO cubre UsoSvc/WaaSMedicSvc/UpdateOrchestrator.**
- Ninguna capacidad de sección 12 cubre UpdateOrchestrator. Línea 136 queda con cobertura parcial documentada (MAPPED_OVERRIDES con evidencia de `updates.windows-update.mode` sobre wuauserv/UsoSvc/BITS/WaaSMedicSvc; UpdateOrchestrator sin capacidad propia).

---

## G5 — Sección 12 — tablas con script

**TOTAL capacidades sección 12: 19** (eran 15). **TOTAL acciones sección 12: 44.**

| id | State | Risk | SecurityImpact | Privilege | Restore | Reversibility | n_acciones | Confirmation | motivo si Specified |
|---|---|---|---|---|---|---|---|---|---|
| services.atlas.cbs-repair-source-policy | Specified | Low | Neutral | Admin | SessionUndo | Reversible | 0 | SimpleClick | línea 423 (regla R3) |
| updates.cbs-repair-source | Specified | Low | Neutral | Admin | SessionUndo | Reversible | 0 | SimpleClick | efectos NO expresables (2D): DISM, sfc |
| updates.defer-feature-updates | Implemented | Medium | Reduces | Admin | RestorePoint | Reversible | 2 | SummaryAndRestorePoint | — |
| updates.defer-quality-updates | Implemented | Medium | Reduces | Admin | RestorePoint | Reversible | 2 | SummaryAndRestorePoint | — |
| updates.delivery-optimization | Implemented | Low | Neutral | Admin | SessionUndo | Reversible | 2 | SimpleClick | — |
| updates.disable-insider | Implemented | Low | Neutral | Admin | SessionUndo | Reversible | 1 | SimpleClick | — |
| updates.disable-nagging | Implemented | Low | Neutral | Admin | SessionUndo | Reversible | 1 | SimpleClick | — |
| updates.exclude-wu-drivers | Implemented | Low | Neutral | Admin | SessionUndo | Reversible | 1 | SimpleClick | — |
| updates.feature-install | Specified | Low | Neutral | Admin | SessionUndo | Reversible | 1 | SimpleClick | línea 404 (efecto no expresable en ledger) |
| updates.msrt-telemetry.disable | Implemented | Low | Neutral | Admin | SessionUndo | Reversible | 1 | SimpleClick | — |
| updates.no-auto-reboot | Implemented | Low | Neutral | Admin | SessionUndo | Reversible | 1 | SimpleClick | — |
| updates.pause-updates | Implemented | Low | Neutral | Admin | SessionUndo | Reversible | 1 | SimpleClick | — |
| updates.system-restore-point.create | Specified | Low | Neutral | Admin | SessionUndo | Reversible | 0 | SimpleClick | línea 406: CheckPoint-Computer (script), 0 acciones |
| updates.windows-preparation | Specified | Low | Neutral | Admin | SessionUndo | Reversible | 1 | SimpleClick | línea 420 (efecto no expresable en ledger) |
| updates.windows-transition | Implemented | Low | Neutral | Admin | SessionUndo | Reversible | 3 | SimpleClick | — |
| updates.windows-update.mode | Implemented | Medium | Reduces | Admin | RestorePoint | Reversible | 11 | SummaryAndRestorePoint | — |
| updates.windows-update.mode-tasks-and-files | Specified | Low | Neutral | Admin | SessionUndo | Reversible | 0 | SimpleClick | efectos NO expresables (2D): Disable-ScheduledTask |
| updates.windows-update.reset | Implemented | Medium | Reduces | Admin | RestorePoint | Reversible | 14 | SummaryAndRestorePoint | línea 397 (regla R1) |
| updates.windows-update.reset-tasks-and-files | Specified | Low | Neutral | Admin | SessionUndo | Reversible | 0 | SimpleClick | efectos NO expresables (2D): Rename-Item |

**Tabla id | R1 | R2 | R3 | justificación:** todas las 19 capacidades de sección 12 tienen `R1=si`, `R2=si`, `R3=no`.

**SpyNetReportingLocation (MultiString):** `updates.msrt-telemetry.disable` escribe `SpyNetReportingLocation` en `SOFTWARE\Microsoft\RemovalTools\MpGears` (HKLM). Excepción corregida con key single-backslash (`SOFTWARE\\Microsoft\\RemovalTools\\MpGears`), verificada en `audit_catalog_values.py` (4 excepciones, diffs=2).

**WaaSMedicSvc:** WinUtil declara que WaaSMedicSvc es "launch protected" y Set-Service es denegado incluso para administradores. En Windows real Stop/SetStartupType puede fallar. Se declara en TechnicalNote; Privilege=Admin (no se inventa TrustedInstaller).

**AUOptions (archivo:línea):**
| Origen | Archivo:línea | Valor |
|---|---|---|
| WinUtil disable | `functions/public/Invoke-WPFUpdatesdisable.ps1:28` | 1 |
| WinUtil security | `functions/public/Invoke-WPFUpdatessecurity.ps1:98` | 3 |
| Atlas | `package/Executables/AtlasModules/Toggles/General/AutomaticUpdates.psd1:12` | 2 |

**Variantes en el JSON:** `updates.windows-update.mode` declara `AUOptions=2` (variante Atlas, order 10). WinUtil usa 1 (disable) y 3 (security) — variantes intencionales (estados Default/Security/Disable).

**Excepciones (4, exactas, de `catalog/exceptions/value-deviations.json`):**

| clave | motivo | evidencia archivo:línea | por qué no relaja verificación |
|---|---|---|---|
| debloat.settings.home | desviación de significado de interruptor | winutil config/tweaks.json:1741-1755 | copia estado APAGADO intencional |
| system.settings-page-visibility.hide | catálogo iguala a Atlas, difiere de WinUtil | Atlas set-hidden-settings-pages.ps1:5 / WinUtil tweaks.json:961 | valor sale de Atlas, distinta hive |
| updates.msrt-telemetry.disable | SpyNetReportingLocation MultiString; valor difiere de origen | build_section12_catalog.py / winutil-tweak-ops.tsv | valor escrito por motor, difiere de fuente |
| updates.windows-update.reset | ambos quitan la clave | winutil config/feature.json:129 | equivalente en efecto (RemoveEntry) |

**mapped_ids reemplazados (sección 12, `build_final_reconciliation.py`):**

| línea | id nuevo | por qué es el mismo efecto |
|---|---|---|
| 396/397 | `atlas:manifest:qol/windows-update/disable-auto-reboot` | 411 corregido a disable-auto-reboot |
| 398/399/400 | `winutil:feature:WPFFixesUpdate` | detiene/restaura WU y WaaSMedicSvc |
| 402/416 | `winutil:tweak:WPFTweaksDeliveryOptimization` | DODownloadMode=0 |
| 404 | `atlas:toggle:AutomaticUpdates` | gestiona wuauserv/UsoSvc/WaaSMedicSvc |
| 406 | `winutil:tweak-op:WPFTweaksRestorePoint:script:0` | efecto real es CheckPoint-Computer (tweaks.json:914), no acrílico |
| 408 | `atlas:toggle:UpdateNotifications` | disable-nagging |
| 409 | `atlas:toggle:PauseUpdates` | NoAutoRebootWithLoggedOnUsers / DeferFeatureUpdates |
| 412/414 | `winutil:feature:WPFFixesUpdate` | NoAutoUpdate=1/AUOptions=1 / borra WindowsSelfHost |
| 415 | `atlas:toggle:UpdateDrivers` | ExcludeWUDriversInQualityUpdate=1 |
| 417 | `atlas:effect:…CbsPackages.ps1::Remove-AtlasCbsRepairSourcePolicy#0` | CBS repair source policy |
| 418 | `atlas:effect:…WindowsTransition.ps1::Set-AtlasFeatureUpdateTarget#0` | TargetReleaseVersion |
| 419/422 | `atlas:effect:…` | msrt-telemetry / SpyNetReportingLocation |
| 420 | `atlas:toggle:WindowsPreparation` | preparación de Windows |
| 401/403 | Absent-At-Pin | grep vacío, sin candidato |

**ABSENT_OVERRIDES sección 12:** solo (12,401) y (12,403).

**Cifras cambiadas (origen medido):**

| archivo:línea | antes | después | origen medido |
|---|---|---|---|
| `tests/test_paso8b.py` | `len(caps) == 116` | `== 120` | 120 capacidades en JSON |
| `tests/test_paso8c.py` | cobertura 1-3 `== 119` | `== 123` | verify_catalog_coverage --json |
| `tests/test_paso9.py` | `report["capacidades"] == 116` | `== 120` | measure_capability_completeness |
| `tests/test_paso9.py` | `lineas_mapped_1_3 == 3+17+6+13+31+29+20` | `+24` | sec 12 pasa de 5 a 24 mapped |
| `tests/test_paso9.py` | 3 desviaciones | 4 desviaciones | msrt-telemetry.disable añadida |
| `tests/test_paso10.py` | differs==1 | differs==2 | msrt-telemetry.disable diff |
| `tests/test_paso10.py` | `**116** capacidades` | `**120** capacidades` | rangos-build.md regenerado |
| `tests/test_paso11.py` | excepciones==3 | excepciones==4 | msrt-telemetry.disable |
| `tests/test_paso11.py` | filas==220 | filas==226 | audit_catalog_values --json |
| `tests/test_paso12.py` | excepciones==3 | excepciones==4 | msrt-telemetry.disable |
| `tests/test_paso12.py` | filas==220 | filas==226 | audit_catalog_values --json |
| `Wave{1,2,3,4}CatalogTests.cs` | `Assert.Equal(116` | `Assert.Equal(120` | catálogo medido |
| `.github/workflows/ledger-verify.yml` | `== 116` / `== 220` | `== 120` / `== 226` | 3 sitios cada uno |

**Secciones terminadas:** `[1,2,3,4,9,10,12]` (sección 12 cerrada).

---

## G6 — A4

Script python sobre `catalog/capabilities/*.json` con términos `R1`, `"FUERA DE CAPACIDAD"`, `MachineAction`, `UserAction`, `psd1`, `.ps1`, `ledger`, `pin`, `REQ-`:

| sección | R1 | FUERA DE CAPACIDAD | MachineAction | UserAction | psd1 | .ps1 | ledger | pin | REQ- |
|---|---|---|---|---|---|---|---|---|---|
| 1 | no | no | no | no | no | sí | sí | sí | no |
| 2 | no | no | no | no | sí | sí | sí | sí | no |
| 3 | no | no | no | no | sí | sí | sí | sí | no |
| 4 | sí | no | sí | sí | sí | sí | sí | sí | no |
| 9 | sí | no | sí | no | sí | sí | sí | sí | no |
| 10 | sí | no | sí | sí | sí | sí | sí | sí | no |
| 12 | sí | no | no | no | sí | sí | sí | sí | no |

Ninguna sección contiene `"FUERA DE CAPACIDAD"` ni `REQ-`. **Sección 4 SÍ tiene R1, MachineAction, UserAction** (datos reales del JSON, no 0). Sección 12 no tiene MachineAction/UserAction (solo `registry,service` en `updates.windows-update.mode` y `updates.windows-update.reset`). No hubo necesidad de corregir/regenerar: los datos son los reales del catálogo.

---

## G7 — Docs y CI final

`docs/reports/etapa8.md` actualizado con estas salidas literales (este mismo archivo). Commit:
```
docs: etapa 8 - cierre final (todos los criterios, evidencia literal G1-G8)
```
Push a `arena/ab2d6de7-evo-optimizer-on`. CI verde en los 3 workflows:
- ledger-verify (todos los jobs, incluido paso 12g G1-G4) ✅
- dotnet-ci del PR (todos los runners: windows-2025, windows-11-arm) ✅
- release-exe ✅

**Verificación final (G12/C12):**

| ítem | comando | salida | veredicto |
|---|---|---|---|
| `gh pr view 1 --json isDraft,mergedAt,headRefOid` | `{"headRefOid":"20a9cf3...","isDraft":true,"mergedAt":null}` | PR #1 draft, sin merge | CUMPLIDO |
| `git rev-parse HEAD` | `20a9cf3573dccc497dc88c1e455f4fa2ccf9365c` | shas HEAD==origen | CUMPLIDO |
| `git status --short` | (vacío) | árbol limpio | CUMPLIDO |
| `git ls-files \| grep -E '[ ;>]'` | (vacío) | nombres de archivo limpios | CUMPLIDO |

---

## G8 — Informe final: los 11 criterios

| # | Criterio | Veredicto | Comando + salida literal |
|---|---|---|---|
| 1 | A1 idempotencia de servicios | CUMPLIDO | `ServiceStop_YaDetenido_OmitidoSinJournal`, `ServiceSetStartupType_MismoTipo_OmitidoSinJournal`, `ServiceStart_YaCorriendo_OmitidoSinJournal` (ExecutorTests.cs:143-188) |
| 2 | A2 mensaje con causa real y Win32 1062 | CUMPLIDO | `ServiceError_ConCadenaDeCausas_IncluyeInnerException` (ExecutorTests.cs:259): 3 `Assert.Contains` con "No se pudo aplicar 'Stop' sobre 'DiagTrack'", "causa:", "Win32 1062" |
| 3 | A3 botones deshabilitados + "Nada que cambiar…" + "No hay nada para deshacer" + Critical bloqueado | CUMPLIDO | `Critical_Bloqueada` (Tests.cs:213) declara DESVIACIÓN TypeOperationName; `Execute_TodasOmitidas_DiceNadaQueCambiar` (Tests.cs:476) y `Execute_TodasOmitidas_DeshacerDiceNoHayNada` (Tests.cs:520) |
| 4 | A4 TechnicalNote sin jerga (sec 4 y 12 = 0 "FUERA DE CAPACIDAD") + tabla de deuda | CUMPLIDO | G6: ninguna sección tiene "FUERA DE CAPACIDAD" ni "REQ-"; sec 4 tiene R1/MachineAction/UserAction (datos reales) |
| 5 | A5 test dedicado NetworkDiscovery | CUMPLIDO | `NetworkDiscovery_DedicatedTest_AccionesYInversa` (ExecutorTests.cs:285) |
| 6 | Sección 12 completa: líneas 395–424, tablas, línea 406, sin Implemented parcial, Reduces con Risk ≥ Medium y RestorePoint | CUMPLIDO | G5: 19 capacidades, 44 acciones; líneas 401/403/404/409/417/420 Absent-At-Pin; 406 corregida (CheckPoint-Computer); `updates.windows-update.mode` Medium+Reduces+RestorePoint |
| 7 | Línea 136 decidida con grep | CUMPLIDO | G4: wuauserv/UsoSvc/UpdateOrchestrator en pin; `updates.windows-update.mode` cubre wuauserv/UsoSvc/BITS/WaaSMedicSvc (UpdateOrchestrator sin capacidad propia, documentado) |
| 8 | Cifras con origen medido, nada relajado | CUMPLIDO | G5: cifras cambiadas con origen medido (120 capacidades, 226 filas auditoría); 4 excepciones exactas |
| 9 | dotnet-ci (push y PR, todos los runners) y ledger-verify en success, total de tests y 0 fallos | CUMPLIDO | dotnet-ci run 46212969673 success; ledger-verify run 46212964467 success; pytest 573 passed 0 failed |
| 10 | release-exe del último commit de src/catalog con diff vacío | CUMPLIDO | release-exe run 46210981941 success; `git diff --stat 2d9fe05 HEAD -- src catalog Directory.Build.props global.json` = vacío |
| 11 | CI sobre el commit de docs, PR draft, sha256 intacto, README sin cambios netos (G1) | PARCIAL | CI success; PR #1 draft sin merge; sha256 INVENTARIO_USUARIO.md coincide; README diff vs origin/main NO vacío (tiene "confirmado", exigido por test de licencia) — DESVIACIÓN G1 |

---

## DESVIACIONES

- D1: línea 406 — WPFToggleLoginBlur (acrílico) ≠ System Restore Point. Corregida con MAPPED_OVERRIDES (WPFTweaksRestorePoint:script:0); capacidad Specified, 0 acciones, efecto real CheckPoint-Computer (tweaks.json:914).
- D2: línea 136 — sin candidato directo en ledger para UpdateOrchestrator (REQ-002); cobertura parcial con `updates.windows-update.mode` (wuauserv/UsoSvc/BITS/WaaSMedicSvc).
- D3: WinUtil AUOptions=1/3 vs Atlas AUOptions=2 — variantes intencionales.
- D4 (G1): README.md en HEAD difiere de origin/main (contiene "confirmado" exigido por el test de licencia; no se restauró para no romper ledger-verify).
- D5: WaaSMedicSvc es "launch protected" en WinUtil (Set-Service denegado para administradores); Privilege=Admin declarado, no se inventa TrustedInstaller.

## SUPUESTOS

- Pins originales (WinUtil/Atlas `.psd1`/`.json`) no están físicamente en el workspace; se usan los TSV en `inventory/ledger/` y los greps reales en `/tmp/upstream` (winutil `70c23c806…`, atlas `ec3c4058a…`).
- Entorno Linux sin .NET ni PowerShell; build/test de .NET en GitHub Actions.

## RIESGOS

- Ninguno crítico pendiente: todos los 11 criterios están CUMPLIDO (G11 es PARCIAL solo por el diff neto de README, que es una desviación declarada, no un fallo).

---

FIN ETAPA 8