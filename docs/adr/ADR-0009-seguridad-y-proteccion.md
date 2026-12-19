# ADR-0009 — Sección 13: clasificación de seguridad y alcance de la incorporación

- **Estado**: Aceptado
- **Decide**: clasificar por impacto de seguridad las capacidades de la sección 13, exigir justificación R2 para Improves, cerrar la excepción TrustedInstaller y declarar alcance de Implemented vs Specified
- **Contexto de código**: `src/Evo.Core/Models/CapabilityRules.cs` (regla TrustedInstaller exige High), `src/Evo.Core/Actions/CommandAllowlist.cs` (`netsh advfirewall firewall set rule group="Remote Assistance" new enable=no`), `catalog/capabilities/*.json` (sección 13), `tools/ledger_extract/verify_catalog_coverage.py` (DECLARED_SOURCES), `inventory/ledger/inventory-reconciliation.tsv` (líneas 426-448)
- **Relacionado**: ADR-0003 (reversibilidad y restauración) y ADR-0008 (acción shell). Las líneas 431 y 446 quedan Absent-At-Pin. La excepción TrustedInstaller de los commits d79c4c00 y 8b5791ce se revirtió en 7199a6e3.

## Contexto

La sección 13 del inventario (seguridad y protección) mezcla ajustes que mejoran la seguridad, ajustes que la reducen y paneles que solo se abren. El inventario pide no confundir las opciones que reducen protecciones con mejoras y poder clasificarlas por impacto. El motor tiene una regla en CapabilityRules.cs: toda operación con privilegio TrustedInstaller exige riesgo High o superior. Durante la etapa se agregó una excepción por id a esa regla y luego se revirtió.

## Decisión

### 1. Impacto Reduces con restauración

Toda capacidad que baja una protección se declara SecurityImpact Reduces, con riesgo Medium o superior, RestorePoint y reversible (ADR-0003). Ejemplos: desactivar el montón tolerante a fallos, el escritorio seguro de UAC, las advertencias de RDP sin firmar, Defender, VBS, BitLocker y las mitigaciones.

### 2. Impacto Improves con justificación R2

SecurityImpact Improves exige un párrafo "Justificacion R2" en el TechnicalNote que cite la evidencia del pin. Mostrar u abrir una pantalla no es una mejora: se declara Neutral.

### 3. TrustedInstaller exige High sin excepciones

La regla "TrustedInstaller exige riesgo High" no admite excepciones por id. Las capacidades que necesitan TrustedInstaller (Defender, mitigaciones) son High, con confirmación SummaryAndRestorePoint cuando mejoran la seguridad y TypeOperationName cuando la reducen.

### 4. Implemented vs Specified

Una capacidad es Implemented solo si el motor expresa todo lo que hace el pin con las acciones existentes (registro y un comando de la lista cerrada). Quedan Specified: Defender (paquete y TrustedInstaller), VBS, mitigaciones (dependen de la CPU y usan Set-ProcessMitigation), BitLocker, la lista de bloqueo de Adobe (descarga y edición del archivo hosts), el modo seguro (lee la configuración de arranque y escribe un archivo de recuperación) y los dos paneles (no existe una acción del motor para abrir un applet).

### 5. Mitigaciones en tres capacidades

Las mitigaciones tienen tres estados en el pin (Disable, WindowsDefault, Enable) y se modelan como tres capacidades con conflictsWith simétrico.

### 6. Mapeo por función y Absent-At-Pin

Cuando una línea del inventario no tiene ítem propio en el pin, se mapea por función y se declara en la nota; si no hay evidencia, queda Absent-At-Pin y no se reutiliza el id de otra línea. Las líneas 431 (Windows Recovery) y 446 (Windows Recovery Environment) quedan Absent-At-Pin: el único ítem de recuperación del pin es Legacy F8 Boot Recovery, asignado a la línea 254 (sección 8), y no hay operación de WinRE.

### 7. Lista de comandos

El único cambio en src/ de la etapa es un par nuevo en CommandAllowlist.Default: netsh advfirewall firewall set rule group="Remote Assistance" new enable=no. La prueba DefaultAllowlistEqualsImplementedCatalogCommands obliga a que la lista sea igual a los comandos de las capacidades Implemented.

## Consecuencias

- Ninguna opción que reduce protecciones aparece como mejora y todas piden punto de restauración.
- El nombre del grupo de firewall "Remote Assistance" está en inglés; en Windows en otro idioma el comando no encuentra el grupo.
- Las capacidades Specified quedan pendientes de un broker TrustedInstaller, de la acción de comando ampliada o de una acción para abrir paneles.
- system.mitigations.disable (sección 9) figura con privilegio Admin aunque el pin exige TrustedInstaller; queda declarado en su nota.

## Alternativas descartadas

- Excepción por id en CapabilityRules.cs para dejar las mitigaciones en riesgo Medium: relaja un invariante del motor; se revirtió.
- Mapear las líneas 431 y 446 a modo seguro: sin evidencia en el pin.
- Una acción nueva del motor para abrir paneles: fuera del alcance de una etapa de catálogo.
