# ADR-0005 - Fehlerbehandlung & Resilienz (Retry, Circuit Breaker, Cache)

Datum: 2025-10-25

## Kontext

Die externen Wetter-APIs sind potenziell unzuverlässig (Rate Limits, Netzwerkfehler).
Das System muss robust reagieren, ohne dass der Nutzer Fehler direkt bemerkt.

## Entscheidung
- Retry-Mechanismus: Max. 3 Wiederholversuche mit exponentiellem Backoff (Start: 200 ms).
- Circuit Breaker: Nach 5 aufeinanderfolgenden Fehlern wird der API-Zugriff für 60 Sekunden blockiert.
- Caching: Ergebnisse werden 60 Sekunden im Memory-Cache gehalten (TTL = 60 s).

## Begründung
- Diese Kombination verhindert unnötige API-Last, verbessert Antwortzeiten und erhöht Stabilität.
- Nutzer erhalten auch bei Teilausfällen noch aggregierte Ergebnisse.

## Alternativen
- Keine Fehlerbehandlung -> Unnötige Fehlanfragen, Timeouts, Nutzerfrust.
- Globale Sperren -> Würden gesamte Services blockieren, auch bei Teilausfällen.

## Konsequenzen
- Implementierung zusätzlicher Middleware-Logik im Fetcher nötig.
- Zustandsverwaltung (offen/geschlossen) für Circuit Breaker pro API.
- Logging der Fehlerraten erforderlich.
