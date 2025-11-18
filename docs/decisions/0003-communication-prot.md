# ADR-0003 - Kommunikationsprotokolle (gRPC intern, REST extern)

Datum: 2025-10-24

## Kontext

Das System benötigt eine Kommunikationsschicht für:
- Interne Kommunikation zwischen Handler und Fetcher-/Aggregator-Services
- Externe Kommunikation zu öffentlichen Wetter-APIs

Dabei müssen Anforderungen an Effizienz, Typisierung, Skalierbarkeit und Fehlertoleranz erfüllt werden.

## Entscheidung
- Intern: Verwendung von gRPC mit Protocol Buffers (proto3) für die Kommunikation zwischen Handler und Fetcher/Aggregator.
- Extern: Verwendung von HTTP/REST zur Abfrage der öffentlichen Wetterdaten.

## Begründung
- gRPC bietet binäre Serialisierung, klare Schnittstellendefinition (Interface Definition Language), und hohe Effizienz.
- REST ist Standard für öffentliche APIs, einfach zu integrieren und breit unterstützt.
- Durch diese Kombination werden interne Performance-Anforderungen und externe Kompatibilität gleichermaßen erfüllt.

## Alternativen
- Nur REST: Einfacher, aber ineffizient bei internem RPC.
- Nur Messaging (z. B. RabbitMQ): Zu komplex für Projektumfang.

## Konsequenzen
- Es müssen *.proto-Dateien gepflegt und generiert werden.
- Fetcher benötigen gRPC-Server, Aggregator einen passenden gRPC-Client.
- Zusätzliche Toolchain (grpcio, grpcio-tools) im Buildprozess erforderlich.