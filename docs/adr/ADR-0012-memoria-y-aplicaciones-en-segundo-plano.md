# ADR-0012 — Sección 7: memoria y aplicaciones en segundo plano

- **Estado**: Aceptado
- **Decide**: incorporar 15 capacidades con sectionId 7 (2 Implemented y 13 Specified, 2 acciones registry), ledger corregido para líneas 211, 212, 215, 218, 220, 222, 223, 224, 225, 226 y 227 con TOTAL 17, y dejar 9 capacidades propias de EVO (229 a 237) como Specified sin acciones detrás de interfaces REQ-004
- **Contexto de código**: `catalog/capabilities/section7_memory_background.json` (sección 7, 15 capacidades), `tools/ledger_extract/build_section7_catalog.py` (generador determinista, DEFAULT_BUILDS 19045 22631 26100 26200, LF, UTF-8 sin BOM, 3 espacios, orden por id), `tools/ledger_extract/build_final_reconciliation.py` (MAPPED_OVERRIDES para 211, 212, 215, 218, 220, 221, 222, 223, 224, 225, 226 y ABSENT_OVERRIDES para 227 con TOTAL 17, CONFIDENCE_OVERRIDES para 216 media), `tools/ledger_extract/verify_catalog_coverage.py` (COMPLETED_SECTIONS suma 7, DECLARED_SOURCES para 7 211 212 215 218 219 220 221 222 223 224 225 226), `inventory/ledger/inventory-reconciliation.tsv` (líneas 208 a 237, 16 Mapped, 1 Absent-At-Pin, 10 EVO-Exclusive, 2 Informative-Header), `docs/reports/etapa21.md`
- **Relacionado**: ADR-0003 (reversibilidad y restauración, Irreversible, NothingToRestore, RestorePoint), ADR-0005 (expresividad del motor, interfaces y fakes), ADR-0011 (sección 5, reutilización y hardware), ADR-0010 (sección 11, Mapped con evidencia). La etapa no toca `src/` y no define firmas de interfaces; las firmas se definen al implementar módulos de memoria y procesos.

## Contexto

La sección 7 del inventario (memoria y aplicaciones en segundo plano) tiene 30 líneas nominales 208 a 237 con encabezados WinUtil y AtlasOS. Incluye Background Apps, Widgets, Consumer Features, Windows AI, svchost splitting, Service Management, configuración de inicio, Background Apps Atlas, CPU Idle, Sleep Study, App Store Archiving, Automatic Maintenance, Windows Search Indexing, Service Host Splitting, Scheduled Tasks seleccionadas, Startup Delay y Application Startup Configuration, más bloque EVO CLEAN con 9 requisitos propios sin origen en pines. El motor solo expresa registro, servicio, comando de lista cerrada, bcd, tarea, borrado de clave y creación de clave; no tiene acciones para paquetes Appx ni para gestión de procesos. Varias líneas describen funciones genéricas con texto amplio y requieren evidencia medida en los pines (búsqueda exhaustiva en Atlas y WinUtil, recuento TOTAL). Nueve líneas EVO no tienen contraparte en pines y deben modelarse como requisitos propios sin acciones hasta contar con módulos específicos.

## Decisión

### 1. Las 9 capacidades propias de EVO (229 a 237) se incorporan como Specified con variants Evo y sin acciones

Las capacidades 229 a 237 (Escaneo de consumo de RAM, Ranking por memoria, Detección de procesos innecesarios, Detección de residentes, Gestión de inicio, Gestión de segundo plano, Liberación de memoria, Preparación para gaming, Restauración) se incorporan con `state` Specified, `variants` con valor Evo, `actions` vacío, `conflictsWith` vacío, `supportedBuilds` DEFAULT_BUILDS, `securityImpact` Neutral. No existe origen en pines WinUtil ni Atlas para estas funciones, y el motor no tiene todavía módulos de memoria ni de procesos. La provenance declara requisito propio sin origen, la technicalNote cita REQ-004 y la necesidad de módulo propio detrás de interfaces. Esta etapa no toca `src/` y no define firmas de interfaces; las firmas se definen al implementar módulos. Clasificación medida: 229-232 Safe NothingToRestore None Admin sin confirmación, 233 Low SessionUndo Reversible, 234 Medium RestorePoint Reversible Summary, 235 Low NothingToRestore, 236 Medium RestorePoint Reversible con dependsOn sobre 235 y 234, 237 Low NothingToRestore.

### 2. Acceso al sistema solo por interfaces con fakes y simulación, sin definir firmas en esta etapa

Toda interacción con sistema para memoria y procesos (lectura de procesos y memoria, cierre o pausa de procesos, administración de entradas de inicio) se hará detrás de interfaces propias con fakes en Evo.Testing y modo simulación. Esta decisión aplica REQ-004 y sigue el patrón de ADR-0005. En esta etapa no se definen firmas concretas de esas interfaces; las firmas se definen al implementar los módulos correspondientes. La technicalNote de cada capacidad EVO declara que requiere módulo propio detrás de interfaces y que el motor todavía no ejecuta.

### 3. Escanear, ordenar y detectar (229 a 232) son solo lectura con Safe y sin confirmación ni restauración

229 Escaneo de consumo de RAM, 230 Ranking por memoria, 231 Detección de procesos innecesarios y 232 Detección de residentes son operaciones de solo lectura que informan sin modificar estado. Por ello se clasifican Safe, confirmation None, restore None, reversibility NothingToRestore, privilege Admin. Detectar nunca cierra nada; la decisión de cerrar o pausar es operación aparte (234 Gestión de segundo plano y 236 Preparación para gaming) que sí requiere confirmación Summary y restauración RestorePoint. Esta separación evita que una capacidad de lectura se confunda con una de mutación.

### 4. Procesos protegidos nunca propuestos para cierre, lista definida al implementar módulo

El sistema nunca propone para cierre los procesos críticos de Windows ni los servicios esenciales. La lista concreta de procesos protegidos se define al implementar el módulo de detección (criterio de diseño, no dato de pines). La technicalNote de 231 declara que la lista de protegidos nunca se propone para cerrar, con referencia a ADR-0012 como criterio de diseño. Esta reserva protege contra cierres que comprometan estabilidad.

### 5. Liberar memoria se limita a mecanismos documentados de Windows que no cierran procesos, mecanismo exacto NO VERIFICADO

La capacidad 235 Liberar memoria mediante mecanismos apropiados se limita a mecanismos documentados de Windows que no cierran procesos, por ejemplo reducir el conjunto de trabajo de procesos de usuario. Quedan excluidos matar procesos, vaciar de forma continua la lista de espera y todo mecanismo no documentado. Es criterio de diseño; el mecanismo exacto se verifica al implementar el módulo y en esta etapa queda marcado como NO VERIFICADO. La provenance no cita pin, la technicalNote remite a REQ-004 y a verificación futura.

### 6. Cerrar proceso no recupera estado interno, por eso 234 y 236 son Medium con resumen previo y 237 reanuda sin prometer datos no guardados

Cerrar un proceso no recupera su estado interno ni datos no guardados. Por ello 234 Gestión de segundo plano y 236 Preparación para gaming se clasifican Medium con confirmation Summary y restore RestorePoint, con nota de cierre sin recuperación de estado interno. La capacidad 237 Restauración reanuda o relanza lo pausado o cerrado de forma temporal y recupera ajustes temporales, pero no promete recuperar datos no guardados de aplicaciones. 236 declara dependsOn sobre 235 y 234 y se deshace con 237. Esta cadena explica la composición y la reversión sin sobrepromesa.

### 7. Atlas Indexing (223) con tres estados Specified High y fusión con system.search-indexing.disable tal como quedó en P21-3

La línea 223 Windows Search Indexing se resuelve con 6 capacidades: 3 de Atlas en sección 7 (background.search-indexing.disable, minimal, full) y 1 de WinUtil en sección 9 (system.search-indexing.disable) más las dos de archivo de Indexing que completan el bloque. Las tres de Atlas se modelan como Specified High SummaryAndRestorePoint RestorePoint Reversible TrustedInstaller con actions vacío. Origen medido: Indexing.psd1 líneas 10 Disable StateValue 0, 17 Minimal StateValue 1, 24 Enable StateValue 2 y Indexing.ps1 8 Disable-AtlasSearchIndexing, 34 Select-AtlasFullIndexingState, y MachineState.ps1 líneas 4 Minimal y Disable con operaciones Stop, CleanPolicies, Add-AtlasIndexPath, Set-AtlasIndexConfiguration, RespectPowerModes. Cada estado cita ledger_refs atlas:toggle:Indexing y línea 223. Fusión: Atlas añade ocultación de página cortana-windowssearch vía Atlas.Shell, gestión de alcance de rastreo vía Atlas.Search y respeto de modo energía, mientras WinUtil solo pone WSearch en Disabled y detiene servicio sin ocultar página. Por diferencia de efecto se mantienen capacidades separadas con conflicto simétrico: minimal y full declaran conflictsWith hacia system.search-indexing.disable y entre sí, y system.search-indexing.disable declara conflictsWith hacia minimal y full siguiendo el patrón de etapa 20 (system.hibernation.hide con power.hibernation.enable), ordenado por id; disable Atlas confluye en parada de servicio pero con visibilidad distinta y no entra en conflicto con system.search-indexing.disable. La línea 223 queda Mapped con mapped_ids winutil:tweak:WPFTweaksDisableSearchIndexing y atlas:toggle:Indexing y ledger cubierto.

### 8. Widgets Remove (211) Specified por falta de acción Appx, clasificación copiada de debloat.copilot.remove

La línea 211 Widgets Remove se modela con debloat.widgets.remove Specified High SummaryAndRestorePoint None Irreversible Admin Neutral con variants Evo y WinUtil y supportedBuilds 22631 26100 26200. Origen: WPFTweaksWidget config tweaks.json línea 61 con InvokeScript que detiene procesos Widget, elimina Microsoft.WidgetsPlatformRuntime y MicrosoftWindows.Client.WebExperience con Remove-AppxPackage AllUsers y reinicia Explorer. El motor no tiene acción para paquetes Appx, por lo que queda Specified. Clasificación copiada de precedente usado en P21-3: debloat.copilot.remove Specified High SummaryAndRestorePoint None Irreversible Admin Neutral 22631 26100 26200 variants Evo WinUtil Atlas, por ser eliminación de paquetes Appx para todos los usuarios. Provenance y technicalNote citan efectos del script y declaran NO VERIFICADO sobre presencia de paquetes en 19045.

### 9. Líneas 225 y 227 con evidencia medida y números

Línea 225 Scheduled Tasks seleccionadas: Mapped a atlas:manifest:debloat/disable-scheduled-tasks con capacidad privacy.ceip.tasks Implemented. Evidencia medida: Scripts Tweaks debloat disable-scheduled-tasks.psd1 y manifiesto atlas-manifest performance debloat disable-scheduled-tasks. El pin deshabilita tareas CEIP y la capacidad ya existente privacy.ceip.tasks cita ese manifiesto con estado Implemented, por lo que la línea queda cubierta sin crear capacidad nueva. Confidence alta.

Línea 227 Application Startup Configuration: Absent-At-Pin con confidence alta y rationale que documenta búsqueda exhaustiva en pin Atlas con regex CurrentVersion Run StartupApproved startup con TOTAL 17 coincidencias, ninguna corresponde a configuración de aplicaciones al inicio del usuario. Medición P21-3 2 horas: 6 coincidencias en Initialize-NewUser y resto en scripts de inicialización, ninguna es clave de inicio de usuario. Sin candidato en ledgers y sin requisito EVO, no hay nada que mapear. Esta es la única línea Absent-At-Pin de la sección 7.

### 10. Texto del inventario no se edita, 8 líneas Absent-At-Pin corregidas con ids reales del ledger

El texto del inventario no se edita. Las 8 líneas que figuraban Absent-At-Pin siendo existentes en el pin se corrigieron con ids reales del ledger: 212 Consumer Features a winutil:tweak:WPFTweaksConsumerFeatures cubierto por debloat.content.delivery, 215 Service Management a winutil:tweak:WPFTweaksServices cubierto por services.winutil.* con 5 servicios, 218 Background Apps Atlas a atlas:toggle:BackgroundApps cubierto por performance.background-apps.*, 220 Sleep Study a atlas:toggle:SleepStudy cubierto por power.sleep-study.*, 222 Automatic Maintenance a atlas:manifest:performance/config-automatic-maintenance cubierto por performance.maintenance.no-wake, 224 Service Host Splitting a atlas:manifest:performance/system/disable-service-host-split cubierto por performance.svchost-split.disable, 225 Scheduled Tasks a atlas:manifest:debloat/disable-scheduled-tasks, 226 Startup Delay a atlas:manifest:qol/startup-shutdown/disable-startup-delay cubierto por startup.startup-delay.disable. Además 211 y 221 y 219 ya tenían correcciones previas y 216 queda con confianza media por texto genérico. Total sección 7 pasa de 7 Mapped a 16 Mapped y de 10 Absent a 1 Absent.

## Consecuencias

- Catálogo pasa a 253 capacidades con 146 Implemented y 107 Specified, 447 acciones, sección 7 con 15 capacidades y 2 acciones registry de App Store Archiving. Verificación da 250 Mapped cubiertas sin huecos y 16 Mapped en sección 7.
- Las 9 capacidades EVO quedan no ejecutables hasta implementar módulos con interfaces y fakes, pero ya están versionadas con provenance y technicalNote que citan REQ-004.
- Widgets y Indexing quedan con clasificación trazable a pines y con conflictos verificables por validador.
- Ledger refleja evidencia medida con TOTAL 17 y con ids reales de winutil y atlas, sin relajar validaciones.
- Matriz de cobertura suma 262 Mapped y 54 items WinUtil mapeados, 42 toggles Atlas y 13 entradas de manifiesto.

## Alternativas descartadas

- Implementar capacidades EVO con acciones directas sin interfaces: descartado por REQ-004, que exige acceso al sistema solo por interfaces con fakes y simulación.
- Modelar lectura y mutación en una sola capacidad: descartado porque lectura es Safe sin confirmación y mutación es Medium con resumen previo, mezclarlas rompería matriz de riesgo.
- Ampliar allowlist de comandos con SetTimerResolution o lanzadores Atlas para 235: descartado hasta pieza propia con licencia verificada, 235 queda limitada a mecanismos documentados NO VERIFICADO.
- Unir Atlas Indexing y WinUtil Indexing en una sola capacidad: descartado por diferencia de efecto (Atlas oculta página y configura alcance, WinUtil solo detiene servicio), se mantienen separadas con conflicto.
- Dejar 8 líneas Absent-At-Pin: descartado porque pins contienen tweaks con evidencia medida y ledger confirma ids, se corrigen a Mapped.
- Editar texto de inventario: descartado por regla de no edición de inventario, se corrige solo mapeo.
