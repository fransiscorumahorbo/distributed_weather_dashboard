# ADR-0002 - Wahl einer serviceorientierten Architektur (SOA)

**Datum:** 2025-10-24  

## Kontext

Das System „Distributed Weather Dashboard“ besteht aus mehreren Aufgabenbereichen:  
Datenabruf, Analyse und Aggregation. Ziel ist eine skalierbare, transparente und fehlertolerante Lösung.  

## Entscheidung

Wir implementieren das System als **serviceorientierte Architektur (SOA)** mit klar getrennten, lose gekoppelten Services:
- **Aggregator** (REST API, zentrale Koordination)
- **Analyzer** (gRPC Services, verteilte Analyse)
- **Fetcher** (Teil des Analyzers, externer API-Zugriff)

Jeder Service läuft in einem eigenen Container und kommuniziert über definierte Schnittstellen.

## Begründung

- Erlaubt **horizontale Skalierung** (Analyzer können multipliziert werden)
- Unterstützt **lose Kopplung** und **einfache Erweiterbarkeit** (neue Analyzer = neue Quelle)
- Bietet klare Verantwortlichkeiten (Single Responsibility Principle)
- Unterstützt **Transparenz und Openness** gemäß Zielen verteilter Systeme

## Alternativen

- **Monolithische Architektur**: einfache Implementierung, aber keine Skalierung und schwierige Wartung.
- **Microservices mit Event Streaming**: zu komplex für den gegebenen Rahmen; hoher Overhead.

## Konsequenzen

- Erhöhter Kommunikationsaufwand (RPC)
- Notwendigkeit einer Orchestrierung (Kubernetes)
- Bessere Wartbarkeit, einfache Erweiterung, höhere Skalierbarkeit