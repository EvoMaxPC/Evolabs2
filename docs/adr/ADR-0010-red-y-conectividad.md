# ADR-0010 — Sección 11: red y conectividad y alcance de la incorporación

- **Estado**: Aceptado
- **Decide**: incorporar 11 capacidades con sectionId 11 (5 Implemented y 6 Specified), declarar R1 para mecanismos que requieren descubrimiento en ejecución, conflictsWith simétrico para IPv6/Teredo, Improves con R2 para LLMNR y restricciones anónimas, Reduces con RestorePoint para OpenSSH, sin agregar comandos a CommandAllowlist y registrar ausencias con búsquedas
- **Contexto de código**: `src/Evo.Core/Models/CapabilityRules.cs` (reglas R1-R3), `src/Evo.Core/Actions/CommandAllowlist.cs` (sin cambios en esta etapa), `catalog/capabilities/section11_network.json` (sección 11), `tools/ledger_extract/verify_catalog_coverage.py` (DECLARED_SOURCES), `inventory/ledger/inventory-reconciliation.tsv` (líneas 368-394), `inventory/ledger/upstream-capability-map.tsv` (11 entradas pending de sección 11)
- **Relacionado**: ADR-0003 (reversibilidad y restauración), ADR-0008 (acción shell) y ADR-0009 (sección 13, Improves con R2). Las líneas de Atlas Network Settings, SMB Bandwidth Throttling, File Sharing y otras quedan pending y no se duplican si ya están cubiertas en otras secciones (DECLARED_SOURCES).

## Contexto

La sección 11 del inventario (red y conectividad) mezcla ajustes de DNS y de pila IPv6/Teredo, paneles de red, servidor OpenSSH, y tweaks de Atlas para LLMNR y SMB (acceso anónimo, enumeración anónima y throttling). El inventario tiene 27 líneas (368-394) con encabezados WinUtil y AtlasOS. El motor solo expresa registro y comandos de una lista cerrada; muchos ítems requieren descubrir adaptadores o interfaces en ejecución, instalar capacidades de Windows, crear reglas de firewall o cambiar bindings, por lo que no se pueden expresar con valores fijos. Tres capacidades escriben el mismo valor DisabledComponents y deben declararse en conflicto. Dos ítems mejoran la postura de seguridad y uno la reduce, por lo que exigen justificación R2 y clasificación de impacto diferenciada.

## Decisión

### 1. Once capacidades con sectionId 11

Se incorporan 11 capacidades con sectionId 11: 5 Implemented (registro puro) y 6 Specified. Las Implemented son network.ipv6.prefer-ipv4, network.llmnr.disable, network.smb.anonymous-access.restrict, network.smb.anonymous-enumeration.restrict y network.smb.bandwidth-throttling.disable. Las Specified son network.dns.servers, network.file-sharing, network.ipv6.disable, network.panel.connections, network.ssh-server.enable y network.teredo.disable.

### 2. Specified por descubrimiento en ejecución (R1)

Queda Specified todo ítem cuyo mecanismo requiere descubrir adaptadores o interfaces en ejecución, instalar capacidades de Windows, crear reglas de firewall o cambiar bindings (R1). Afecta a network.dns.servers (descubre adaptadores Up y registra DoH con Set-DnsClientServerAddress y netsh), network.file-sharing (bindings ms_msclient/ms_server/ms_lltdio/ms_rspndr y NetBT por interfaz), network.ipv6.disable y network.teredo.disable (desenlace de protocolo por adaptador y netsh teredo), y network.ssh-server.enable (instala OpenSSH.Server y crea regla sshd TCP 22). El motor no expresa esos mecanismos con valores fijos, por lo que se clasifican Specified y se declara R1 en su nota.

### 3. IPv6/Teredo sobre el mismo valor con conflictsWith simétrico

Las tres capacidades de IPv6/Teredo escriben el mismo valor HKLM\SYSTEM\CurrentControlSet\Services\Tcpip6\Parameters\DisabledComponents (32 para preferir IPv4, 255 para deshabilitar IPv6, 1 para Teredo) y se declaran conflictsWith simétrico entre sí. Ninguna tiene privilegio TrustedInstaller.

### 4. Ítems ya cubiertos no se duplican

Los ítems del inventario ya cubiertos por capacidades de otras secciones (NTP, Winget, NetworkDiscovery, LanmanWorkstation, Bluetooth, DefaultAtlasNetwork) se declaran en DECLARED_SOURCES de verify_catalog_coverage.py y no se duplican en la sección 11. La sección 11 solo incorpora los 11 IDs nuevos listados en el punto 1.

### 5. Improves con R2 y Reduces con RestorePoint

Deshabilitar LLMNR y restringir accesos y enumeración anónimos se declaran Improves con párrafo Justificacion R2 que cita el vector de suplantación o acceso nulo y la referencia STIG cuando aplica. Habilitar OpenSSH se declara Reduces con riesgo High, RestorePoint y SummaryAndRestorePoint porque amplía la superficie de acceso remoto con token completo sin UAC.

### 6. Sin cambios en CommandAllowlist

No se agregan comandos a CommandAllowlist.Default porque ninguna capacidad Implemented de la sección ejecuta comandos; las cinco Implemented son solo registro y la prueba DefaultAllowlistEqualsImplementedCatalogCommands sigue pasando sin cambios.

### 7. Ausencias registradas con búsquedas

Las ausencias del pin se registran con las búsquedas hechas: grep -rIliE sobre AM para hotspot/tethering/icssvc/MobileHotspot/driver update y grep -rniE para hotspot/tethering/icssvc y network.*driver, que solo devuelven Update-Drivers y toggles de pausa/actualización, sin evidencia de Mobile Hotspot Compatibility, DNS and Network Configuration ni Update Network Drivers como ítems propios.

## Consecuencias

- Las capacidades Specified quedan pendientes de una acción que descubra adaptadores/interfaces, instale capacidades de Windows o gestione firewall/bindings.
- El valor DisabledComponents queda con tres escritores en conflicto simétrico; el motor impide aplicar dos a la vez.
- Las capacidades Improves quedan con justificación R2 verificable en su TechnicalNote y las Reduces con RestorePoint.
- No hay cambios en CommandAllowlist; la lista sigue igual a los comandos de las capacidades Implemented de todo el catálogo.

## Alternativas descartadas

- Expresar network.dns.servers y network.file-sharing con valores fijos de registro: requiere descubrir adaptadores en ejecución; R1 lo impide.
- Modelar network.ssh-server.enable con acciones de servicio y firewall: requiere instalar capacidad de Windows y regla sshd, no expresable con acciones actuales.
- Una acción nueva del motor para abrir paneles (ncpa.cpl): fuera del alcance de una etapa de catálogo; se deja Specified con privilegio User.
- Asignar TrustedInstaller a alguna capacidad de la sección: ninguna lo requiere y se verificó que ninguna quede con ese privilegio.
