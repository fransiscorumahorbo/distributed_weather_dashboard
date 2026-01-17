# ADR-0005 - Fehlerbehandlung & Resilienz (Retry, Circuit Breaker, Cache)

Datum: 2025-10-25

## Kontext

Die externen Wetter-APIs sind potenziell unzuverlässig (Rate Limits, Netzwerkfehler).
Das System muss robust reagieren, ohne dass der Nutzer Fehler direkt bemerkt.

## Entscheidung
- Retry-Mechanismus: Max. 3 Wiederholversuche mit exponentiellem Backoff (Start: 200 ms).
- Circuit Breaker: Nach 5 aufeinanderfolgenden Fehlern wird der API-Zugriff für 60 Sekunden blockiert.
- Caching: Ergebnisse werden 60/900 Sekunden im Memory-Cache gehalten (TTL = 60 s oder 900s).

## Begründung
- Diese Kombination verhindert unnötige API-Last, verbessert Antwortzeiten und erhöht Stabilität.
- Nutzer erhalten auch bei Teilausfällen noch aggregierte Ergebnisse.
- Falls alle APIs ausfallen, wird eine Fehlermeldung angezeigt.
- ACKs und Timeouts werden berücksichtigt für at-least-once Semantik.

## Alternativen
- Keine Fehlerbehandlung -> Unnötige Fehlanfragen, Timeouts, Nutzerfrust.
- Globale Sperren -> Würden gesamte Services blockieren, auch bei Teilausfällen.

## Konsequenzen
- Implementierung zusätzlicher Middleware-Logik im WDP nötig.
- Zustandsverwaltung (offen/geschlossen) für Circuit Breaker pro API.
- Lokaler Cache reicht für unsere Anforderungen, ist aber nicht optimal, da die Skalierung keine bessere Performance bringt.
- Logging der Fehlerraten erforderlich.
