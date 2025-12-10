# ADR-0003 - Kommunikationsprotokolle (RPC intern, REST extern)

Datum: 2025-10-24

## Kontext

Die Middlware soll Kommunikation für folgende Fälle ermöglichen:
- Interne Kommunikation zwischen Komponenten innerhalb der Applikation
- Externe Kommunikation zu öffentlichen Wetter-APIs und Endnutzern

Für die interne Kommunikation wird ein RPC-Mechanismus benötigt, um Remote-Aufrufe zwischen den Services zu ermöglichen 
(Request/Response-Semantik, klar definierte Endpunkte, Fehlerbehandlung).

## Entscheidung
- Intern: Verwendung einer selbst implementierten, leichtgewichtigen RPC-Schicht für die Kommunikation zwischen Controller 
und Fetcher/Aggregator.
- Extern: Verwendung von HTTP zur Abfrage der öffentlichen Wetterdaten.

Es wird bewusst kein externes RPC-Framework (z. B. gRPC) eingesetzt.

## Begründung
- Kein Einarbeitungs- und Tooling-Overhead durch gRPC/Protobuf.
- Last und Komplexität sind gering, einfache eigene RPC-Schicht ist ausreichend. 
- Volle Kontrolle über Schema, Fehlerverhalten, Logging und Monitoring.
- Weniger Abhängigkeiten, einfacherer Build- und Deploy-Prozess.

## Alternativen
- gRPC: performant und strikt typisiert, aber mehr Einarbeitung und Toolchain, für unser Scale nicht nötig. 
- Messaging: hohe Entkopplung und Skalierbarkeit, aber deutlich höhere Architekturkomplexität und Overkill für einfache Request/Response-Fälle.

## Konsequenzen
- Eigene RPC-Spezifikation muss gepflegt werden.
- Keine gRPC-/Protobuf-Toolchain nötig; stattdessen eigene Mechanismen für Versionierung, Fehlerbehandlung, Logging/Tracing.
