# ADR-0013 — Sección 6: optimización gaming

- **Estado**: Aceptado
- **Decide**: incorporar 12 capacidades con sectionId 6 (1 con evidencia de 4 accesos .url y 11 propias de EVO), corregir el ledger para líneas 178, 180, 181, 184, 185, 186, 188, 189, 192, 193, 194 como Mapped nuevos y corregir 187, 191 y 195, dejando línea 190 con confianza media y línea 195 según caso (c), sin nuevas capacidades Irreversible y con PresentMon MIT permitido pero NO VERIFICADO en versión y origen
- **Contexto de código**: `catalog/capabilities/section6_gaming.json` (sección 6, 12 capacidades Specified, 0 acciones, DEFAULT_BUILDS 19045 22631 26100 26200, LF, UTF-8 sin BOM, 3 espacios, orden por id), `tools/ledger_extract/build_section6_catalog.py` (generador determinista, assert_pin de 4 .url con rel_line URL=, ledger_refs atlas:other:...), `tools/ledger_extract/build_final_reconciliation.py` (MAPPED_OVERRIDES para 178, 180, 181, 184, 185, 186, 187, 188, 189, 190, 191, 192, 193, 194, 195 y CONFIDENCE_OVERRIDES para 190 media, evo_map extendido para 197–206), `tools/ledger_extract/verify_catalog_coverage.py` (COMPLETED_SECTIONS suma 6, LEDGER_ID con espacios para atlas:other, DECLARED_SOURCES no necesario), `inventory/ledger/inventory-reconciliation.tsv` (líneas 176 a 207, 18 Mapped, 11 EVO-Exclusive, 3 Informative-Header, 0 Absent-At-Pin), `docs/reports/etapa22.md`
- **Relacionado**: ADR-0003 (reversibilidad), ADR-0005 (expresividad del motor), ADR-0011 (sección 5 reutilización), ADR-0012 (sección 7 memoria). La etapa no toca `src/` y no define firmas de interfaces gaming; las firmas se definen al implementar módulos de juegos, procesos y servicio elevado.

## Contexto

La sección 6 del inventario (optimización gaming) tiene 32 líneas nominales 176 a 207 con encabezados WinUtil y AtlasOS. Incluye Game Mode, MPO, Ultimate Performance, Visual Effects, Service Host Splitting, End Task, Fullscreen Optimizations, Game Bar, Game DVR, CPU Idle, Timer Resolution, MMCSS, Process Priority, Power Saving, Windows Background Apps, Driver Configuration, NVIDIA Display Container, Process Explorer, más bloque EVO CLEAN con 10 requisitos propios (uno es encabezado) y nota metodológica. Doce líneas figuraban Absent-At-Pin siendo existentes en el pin (tweaks de WinUtil y toggles/manifiestos de Atlas), tres tenían mapeo erróneo a artefactos de tests o a tweak de WinUtil equivocado, y una (195 Process Explorer) tenía provenance que citaba solo atlas:effect sin toggle. El pin solo trae 4 accesos .url para Driver Configuration, no descarga herramientas de terceros. Once líneas EVO describen automatización de perfil gaming, detección de juego, control de procesos y servicios, y métricas FPS que requieren PresentMon.

## Decisión

### 1. Reconciliación: 12 líneas Absent-At-Pin pasan a Mapped y se corrigen 187, 191 y 195 con confianza media en 190

Las líneas 178, 180, 181, 184, 185, 186, 188, 189, 190, 192, 193, 194 pasan de Absent-At-Pin a Mapped con ids reales del ledger y capacidades que la cubren. Líneas 187, 191 y 195 corrigen mapeo previo erróneo. Línea 190 queda con confianza media por ser interpretación. Línea 195 queda según caso (c) aplicado en P22-5: la provenance original citaba atlas:effect:ProcessExplorer-Package.ps1 sin toggle, se agregó atlas:toggle:ProcessExplorer a los ledger_refs.

| línea | texto | id del pin | capacidades que la cubren (estado) |
|---|---|---|---|
| 178 | MPO. | winutil:tweak:WPFMultiplaneOverlay | graphics.mpo.disable-compat, graphics.mpo.disable-full, graphics.mpo.enable (Implemented, sección 5) |
| 180 | Visual Effects. | winutil:tweak:WPFTweaksDisplay | performance.visual-effects.best-performance (Implemented, sección 5) |
| 181 | Service Host Splitting. | winutil:tweak:WPFTweaksSvcHostSplitting | services.winutil.svchostsplit (Specified, sección 4) |
| 184 | Fullscreen Optimizations. | atlas:toggle:FSOGameBar | performance.fso-game-bar.disable, performance.fso-game-bar.enable (Specified, sección 5) |
| 185 | Game Bar. | atlas:manifest:performance/disable-game-bar | performance.game-bar.disable (Implemented, sección 5) |
| 186 | Game DVR. | atlas:manifest:performance/disable-game-bar + atlas:toggle:FSOGameBar | performance.game-bar.disable y performance.fso-game-bar.* (disable-game-bar.psd1 escribe GameDVR_Enabled=0, AppCaptureEnabled=0 y AllowGameDVR=0) |
| 187 | CPU Idle. | atlas:toggle:CpuIdle + atlas:toggle:CpuIdleContextMenu | performance.cpu-idle.disable, performance.cpu-idle.enable, performance.cpu-idle.context-menu-add, performance.cpu-idle.context-menu-remove (Specified, sección 5) — corrige mapeo al test Atlas.InstallState.Tests.ps1 |
| 188 | Timer Resolution. | atlas:toggle:TimerResolution | performance.timer-resolution.disable, performance.timer-resolution.enable (Specified, sección 5) |
| 189 | MMCSS. | atlas:manifest:performance/config-mmcss | performance.mmcss.responsiveness (Implemented, sección 5) |
| 190 | Process Priority. | atlas:manifest:performance/system/win32-priority-separation + atlas:toggle:RunWithPriority | performance.priority-separation.foreground y performance.run-with-priority.add/remove (Implemented/Specified, sección 5) — confianza media (el inventario dice "Process Priority" y el pin no tiene ítem con ese nombre: es interpretación) |
| 191 | Power Saving. | atlas:toggle:PowerSaving | power.saving.disable, power.saving.enable (Specified, sección 5) — corrige mapeo a WPFToggleS3Sleep que es de WinUtil |
| 192 | Windows Background Apps. | atlas:toggle:BackgroundApps | performance.background-apps.disable, performance.background-apps.enable, performance.background-apps.disable-winutil (Implemented, sección 5) |
| 193 | Driver Configuration. | 4 ids atlas:other:package/Executables/AtlasDesktop/6. Advanced Configuration/Driver Configuration/*.url | gaming.driver-tools.links (Specified, sección 6, solo enlaces) |
| 194 | NVIDIA Display Container. | atlas:toggle:NVidiaDisplayContainer + atlas:toggle:NVidiaDisplayContainerContextMenu | services.atlas.nvidiadisplaycontainer (Specified, sección 4) |
| 195 | Process Explorer. | atlas:toggle:ProcessExplorer | repair.process-explorer-install-removal (Specified, sección 14) — caso (c) aplicado |

Líneas 177, 179, 182 ya estaban correctamente Mapped y no se tocaron.

### 2. Línea 193: el pin solo trae 4 accesos directos .url; se declara una capacidad Specified de solo enlaces

La capacidad gaming.driver-tools.links se declara con variants Atlas y Evo, Safe, User, None, NothingToRestore, None, sin acciones, dependsOn vacío, conflictsWith vacío. Provenance cita los 4 .url con línea y URL medida (rel_line sobre "URL="): AutoGpuAffinity.url:2 https://github.com/valleyofdoom/AutoGpuAffinity, GoInterruptPolicy.url:2 https://github.com/spddl/GoInterruptPolicy, Interrupt Affinity Tool.url:2 https://www.techpowerup.com/download/microsoft-interrupt-affinity-tool, MSI Utility V3.url:2 https://forums.guru3d.com/threads/windows-line-based-vs-message-signaled-based-interrupts-msi-tool.378044. Se verifica con assert_pin que cada .url contiene su URL. Ledger_refs son los 4 ids atlas:other:...url. TechnicalNote aclara que el pin solo trae accesos directos .url (no registro, no servicios, no scripts), qué hace cada herramienta NO VERIFICADO (solo se infiere del nombre), las herramientas no se redistribuyen y Specified porque el motor no tiene acción para abrir enlaces.

### 3. Líneas 197–206: 11 capacidades Specified con variants Evo y sin acciones, con lectura separada de mutación y protección de procesos

Las capacidades 197 a 206 (Preparación automática, Perfil ON/OFF, Detección del juego, Reducción de secundarias, Control de procesos, Suspensión de servicios, Restauración, Perfil por juego, Registro FPS y Comparación) se incorporan como Specified, variants Evo, actions vacío, supportedBuilds DEFAULT_BUILDS, securityImpact Neutral, privilege Admin. No existe origen en pines y el motor no tiene todavía módulos de juegos, procesos ni servicio elevado. La provenance declara requisito propio sin origen, la technicalNote cita línea 207 que aclara que no son afirmaciones de que Atlas o WinUtil las implementen, y declara REQ-004 con módulo propio detrás de interfaces pendiente. Cada technicalNote termina con su frase NO VERIFICADO. Clasificación medida: 197 Medium RestorePoint Reversible Summary con dependsOn gaming.game.detect, gaming.profile.enable, memory.ram.gaming-prepare; 198 enable Medium RestorePoint Reversible Summary, disable Low SessionUndo Reversible SimpleClick, conflictos simétricos; 199 Safe None NothingToRestore None solo lectura; 200 Medium RestorePoint con dependsOn memory.background-apps.manage y procesos protegidos nunca propuestos; 201 Medium RestorePoint con dependsOn memory.processes.detect-unneeded y criterio de protegido NO VERIFICADO; 202 Medium RestorePoint sin dependencias con servicios no propuestos sin verificar efecto; 203 Low None NothingToRestore SimpleClick con dependsOn memory.session.restore y detección de fin de juego NO VERIFICADO, restaura solo lo cambiado en sesión; 204 Low SessionUndo con dependsOn gaming.game.detect y gaming.profile.enable y formato NO VERIFICADO; 205 Low SimpleClick con PresentMon ETW MIT y versión/origen NO VERIFICADO; 206 Safe None con dependsOn gaming.fps.log y formato NO VERIFICADO. Esta separación asegura que detectar es solo lectura, pausar/cerrar/detener son operaciones aparte con confirmación y restauración, y nunca se propone proteger sistema.

### 4. FPS: PresentMon (ETW), licencia MIT, permitido incluirlo por decisión de arquitectura; versión y origen NO VERIFICADO

La captura de FPS se hace con PresentMon (ETW), herramienta de terceros con licencia MIT que la decisión de arquitectura permite incluir. La capacidad gaming.fps.log declara en technicalNote que la captura se hace con PresentMon y que versión y origen NO VERIFICADO, permisos ETW y método de cálculo del 1% bajo NO VERIFICADO. No se asume versión ni origen de descarga; se documenta licencia y permiso de inclusión.

### 5. Consecuencias y límites: ninguna de las 12 es ejecutable hasta que existan los módulos y sin Irreversible nueva

Ninguna de las 12 capacidades nuevas es ejecutable hasta que existan los módulos de procesos, servicios y FPS y Evo.Service; todas quedan Specified con 0 acciones y sin capacidad Irreversible nueva (total Irreversible permanece 17). La única reversión de perfil gaming y restauración de sesión quedan declaradas pero no ejecutan hasta implementación.

## Reservas

(a) Las 11 capacidades EVO (197–206, con 198 doble) y la de enlaces (193) no son ejecutables: no tienen acciones y requieren módulos de juegos, procesos, servicio elevado y PresentMon; su diseño de pasos exactos, ajustes de perfil, reconocimiento de juego, lista de pausables, criterio de protegido, servicios ofrecidos, detección de fin de juego y formato de registro queda NO VERIFICADO y para implementación futura.

(b) Línea 190 Process Priority queda con confianza media: el inventario dice "Process Priority" y el pin no tiene un ítem con ese nombre, se interpreta como la suma de win32-priority-separation (Win32PrioritySeparation=38) y RunWithPriority (submenú exefile), ambas capacidades existentes en sección 5.

(c) Línea 195 Process Explorer queda según caso (c) aplicado en P22-5: la provenance original de repair.process-explorer-install-removal citaba solo atlas:effect:package/Executables/AtlasModules/Scripts/Operations/ProcessExplorer-Package.ps1 sin toggle; se agregó atlas:toggle:ProcessExplorer a los ledger_refs del generador build_section14_catalog.py, verificado con show.py de ProcessExplorer.psd1:2 Name ProcessExplorer y ProcessExplorer.ps1:20 Install-AtlasProcessExplorer.

(d) services.atlas.nvidiadisplaycontainer (sección 4) tiene privilegio User y una Description que no menciona la advertencia del pin (el Panel de control de NVIDIA y la mayoría de las funciones del controlador dejan de funcionar mientras está desactivado; el pin declara Elevation Admin): no se tocó en esta etapa, queda para revisión de textos y valores.

(e) Los mapeos de líneas 184–192 y 194 se hicieron por nombre y efecto del pin verificado con greps y cat -n sobre /tmp/upstream; las capacidades ya estaban clasificadas en etapas anteriores (sección 5 y 4) y se reutilizan sin reclasificar.

(f) El equivalente de la carpeta AtlasDesktop para la indexación mínima es NO VERIFICADO: MachineState.ps1:65-94 incluye AtlasDesktopPath del propio pin; EVO CLEAN no la crea, su equivalente queda NO VERIFICADO como se declaró en P22-4.

(g) Los tests C# solo los valida el CI (no hay dotnet en el sandbox); los filtros de Wave1 y Wave4 se actualizaron manualmente y se verificaron por inspección.

## Consecuencias

- Catálogo pasa a 265 capacidades (146 Implemented, 119 Specified), 447 acciones, 14 secciones terminadas, sección 6 con 12 capacidades Specified. Verificación da 268 Mapped cubiertas sin huecos y 18 Mapped en sección 6.
- Ledger global: 588 filas, Mapped 274, Absent-At-Pin 201, Informative-Header 71, EVO-Exclusive 37, Mapped-To-App 5. Sección 6: 32 líneas, 18 Mapped, 11 EVO-Exclusive, 3 Informative.
- Las 12 capacidades quedan con provenance trazable a pines fijados 70c23c80641d7370532af2f619b2842658600842 y ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f y con technicalNote que declara NO VERIFICADO donde corresponde.
- No se añade deuda de Irreversible; el motor sigue sin acción para abrir enlaces ni para PresentMon hasta módulo dedicado.

## Alternativas descartadas

- Descargar o redistribuir herramientas de terceros de Driver Configuration: descartado, solo enlaces a fuentes oficiales.
- Modelar Driver Configuration como Implemented con descarga: descartado porque motor no tiene acción de descarga ni acuerdo de licencia para redistribuir.
- Unir 190 en una sola capacidad: descartado, son dos efectos distintos (registro Win32PrioritySeparation y submenú RunWithPriority) y se mantienen capacidades separadas ya existentes.
- Dar confianza alta a 190: descartado, el nombre del inventario no existe como ítem único en el pin, se deja media.
- Mapear 191 a WPFToggleS3Sleep: descartado, es de WinUtil y el bloque es AtlasOS, se corrige a atlas:toggle:PowerSaving.
- Implementar EVO gaming con acciones directas sin interfaces: descartado por REQ-004.

