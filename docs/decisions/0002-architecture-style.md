# ADR-0002 – Wahl einer MVC-Architektur

**Datum:** 2025-11-20  

## Kontext

Das System „Distributed Weather Dashboard“ besteht aus mehreren Aufgabenbereichen:  
Request-Handling, Datenabruf, Aggregation und Anzeigen einer Weboberfläche. Ziel ist eine skalierbare, transparente und 
fehlertolerante Lösung.  

## Entscheidung

Wir implementieren das System als **MVC-Architektur** mit klar getrennten Schichten:
- **Model** (Fachlogik, Datenabruf und Aggregation)
- **View** (Darstellung der Wetterdaten)
- **Controller** (Request-Handling und Koordination)

Die Anwendung wird intern entlang dieser drei Schichten strukturiert; die Komponenten werden zusätzlich in 
**Tiers** aufgeteilt und laufen in eigenen **Docker-Containern**, um ein verteiltes System zu realisieren.

## Begründung

- Erlaubt **horizontale Skalierung**, da die Tiers containerisiert repliziert werden können (Fetcher).  
- Unterstützt **lose Kopplung** und **einfache Erweiterbarkeit** durch Trennung von View, Controller und Model.  
- Bietet klare Verantwortlichkeiten (View = Darstellung, Controller = Request-Handling, Model = Datenabruf/Aggregation).  
- Unterstützt **Transparenz und Openness** durch eine gut nachvollziehbare Struktur der Aufgabenbereiche.  

## Alternativen

- **Monolithische Architektur**: einfache Implementierung, aber keine Skalierung und schwierige Wartung.  
- **Microservices**: zu komplex für den gegebenen Rahmen; hoher Overhead.  

## Konsequenzen

- Bedarf eine Middleware für die Kommunikation zwischen Komponenten.
- Container-Deployment und Orchestrierung (Kubernetes) bleibt erforderlich.  
