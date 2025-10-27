# Architektur-Dokumentation – Distributed Weather Dashboard
*(nach ARC42, Version 2024)*

---

## 1. Einführung und Ziele

### 1.1 Problemdefinition und Zielsetzung

Das Projekt **Distributed Weather Dashboard** dient der Entwicklung eines verteilten Systems zur Sammlung, Analyse und Aggregation von Wetterdaten.  
Ziel ist es, anhand eines realistischen Anwendungsfalls die Prinzipien verteilter Systeme praktisch umzusetzen - insbesondere **Kommunikation über RPC**, **Lastverteilung** (Load Sharing), **Orchestrierung mehrerer Services** und **Integration einer externen REST-API**.

Ziel des Projekts ist es, ein **verteiltes, modular aufgebautes System** zu entwickeln, das:

1. Wetterdaten von einer öffentlichen REST-API (z. B. OpenWeatherMap) abruft,  
2. diese Daten in unabhängigen Analysekomponenten verarbeitet,  
3. die Ergebnisse in einem zentralen Aggregator zusammenführt und  
4. eine leichtgewichtige Webschnittstelle zur Abfrage der Resultate bereitstellt.

Das zentrale Problem besteht darin, **diese Datenverarbeitung transparent, skalierbar und fehlertolerant über mehrere Dienste zu verteilen**.  
Dabei sollen zentrale Prinzipien verteilter Systeme praktisch erprobt werden, insbesondere:

- **Shared Resources** – gemeinsamer Zugriff mehrerer Services auf Ressourcen (z. B. API, Cache, Datenbank)  
- **Openness** – Nutzung offener Schnittstellen und Standards (z. B. REST, gRPC)  
- **Transparency** – Verteilungstransparenz: Nutzer und Anwendungen sollen nicht wahrnehmen, dass sie mit einem verteilten System interagieren  
- **Scaling** – horizontale Skalierbarkeit durch parallele Ausführung und dynamische Erweiterbarkeit von Services

Das Projekt dient somit nicht nur der Entwicklung einer funktionalen Anwendung, sondern vor allem dem **praktischen Verständnis der grundlegenden Konzepte verteilter Systeme**.

---

### 1.2 Qualitätsziele

| Ziel                    | Beschreibung                                                    |
|-------------------------|-----------------------------------------------------------------|
| **Wartbarkeit**         | Klare modulare Struktur und lose Kopplung zwischen den Services |
| **Transparenz**         | Nachvollziehbare Datenflüsse und Logging der Kommunikation      |
| **Skalierbarkeit**      | Möglichkeit, Analyzer-Services dynamisch zu erweitern           |
| **Nachvollziehbarkeit** | Dokumentation aller Designentscheidungen im Repository          |
| **Zuverlässigkeit**     | Stabile Kommunikation trotz verteiltem Aufbau                   |

---

### 1.3 Stakeholder

| **Stakeholder**                                 | **Ziele / Interessen**                                                                                                                     | **Spezifische Anforderungen & Erwartungen**                                                                                                                                                            |
|-------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Projektteam (Entwickler)**                    | Erfolgreiche Umsetzung eines verteilten Systems; Anwendung der im Modul erlernten Konzepte                                                 | - Verständliche und modular aufgebaute Architektur<br>- Möglichkeit, Konzepte wie gRPC, Skalierung und Fehlertoleranz praktisch zu implementieren<br>- Nachvollziehbare Entwicklungs- und Testprozesse |
| **Betreuer / Dozent**                           | Nachvollziehbare technische Umsetzung nach den Prinzipien verteilter Systeme und gut strukturierte Dokumentation mit methodischem Vorgehen | - Klare Dokumentation nach ARC42-Standard<br>- Sichtbare Anwendung der Themen *Shared Resources*, *Openness*, *Transparency*, *Scaling*<br>- Präsentierbare, funktionsfähige Demonstration             |
| **Nutzer / Tester**                             | Nutzung eines stabilen, einfachen Dashboards zur Anzeige aggregierter Wetterdaten                                                          | - Schnelle und zuverlässige API-Antwortzeiten<br>- Einheitliche Schnittstelle unabhängig von der internen Verteilung (Verteilungstransparenz)<br>- Fehlertolerantes Verhalten bei API-Ausfällen        |
| **Externe API-Provider (z. B. OpenWeatherMap)** | Bereitstellung von Wetterdaten über standardisierte REST-Schnittstellen                                                                    | - Einhaltung von Nutzungsbedingungen und Abfragelimits<br>- Korrekte Authentifizierung und API-Request-Formate<br>- Caching zur Reduktion unnötiger Anfragen                                           |
| **Infrastruktur / HAW ICC**                     | Bereitstellung der verteilten Ausführungsumgebung für das Projekt                                                                          | - Containerisierte Deployment-Struktur (Docker)<br>- Ressourcen- und Netzwerkanforderungen klar definiert<br>- Skalierbares Setup, das auf mehreren Knoten lauffähig ist                               |

---

### 1.4 User Stories

| **ID**    | **User Story**                                                                                                                        | 
|-----------|---------------------------------------------------------------------------------------------------------------------------------------|
| **US-01** | Als Nutzer möchte ich, dass das System automatisch meine Lokation erkennt und die aktuellen Wetterdaten meiner Lokation anzeigt.      |
| **US-02** | Als Nutzer möchte ich nach einer Stadt suchen und mir die Wetterdaten anzeigen lassen.                                                |
| **US-03** | Als Nutzer möchte ich über das Dashboard mir die Wetterdaten über den ganzen Tag anschauen.                                           |
| **US-04** | Als Nutzer möchte ich die aktuellen  Wetterdaten wie Temperatur, Niederschlag und Luftfeuchtigkeit sehen.                             | 
| **US-05** | Als Nutzer möchte ich die Verlaufsdaten der letzten Stunden einsehen können.                                                          |
| **US-06** | Als Nutzer möchte ich verständliche Einheiten und Bezeichnungen wie °C, % und mm Regen sehen.                                         |
| **US-07** | Als Entwickler möchte ich neue Quellen für Wetterdaten (APIs) hinzufügen oder austauschen können.                                     |  
| **US-08** | Als Entwickler möchte ich Testdaten einspeisen können, um die Datenverarbeitung unabhängig von der externen API zu testen.            |

#### 1.4.1 Use Cases

Alle Use Cases sind unter [`/docs/usecases.md`](usecases.md/) zu finden.

| **Use Case ID** | **Titel**                                         | **Link**                                                                            |
|-----------------|---------------------------------------------------|-------------------------------------------------------------------------------------|
| UC-01           | Wetterdaten am aktuellen Standort anzeigen        | [UC-01](./usecases.md#use-case-1-wetterdaten-am-aktuellen-standort-anzeigen)        |
| UC-02           | Wetterdaten einer Stadt suchen und anzeigen       | [UC-02](./usecases.md#use-case-2-wetterdaten-einer-stadt-suchen-und-anzeigen)       |
| UC-03           | Tages- und Verlaufsdaten anzeigen                 | [UC-03](./usecases.md#use-case-3-tages--und-verlaufsdaten-anzeigen)                 |
| UC-04           | Neue Wetterdatenquellen hinzufügen                | [UC-04](./usecases.md#use-case-4-neue-wetterdatenquellen-hinzufügen)                |
| UC-05           | Testdaten einspeisen und Datenverarbeitung prüfen | [UC-05](./usecases.md#use-case-5-testdaten-einspeisen-und-datenverarbeitung-prüfen) |

---

### 1.5 Funktionale Anforderungen

| **ID**    | **Beschreibung**                                                                                                                                                   | **Priorität** | **Abgeleitet aus** |
|-----------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------|---------------|--------------------|
| **FA-01** | Das System erkennt automatisch den Standort des Nutzers (z. B. über IP-Geolokation oder Browser-API) und zeigt die entsprechenden Wetterdaten an.                  | Hoch          | US-01              |
| **FA-02** | Das System ermöglicht die Eingabe einer Stadt über ein Suchfeld und ruft die zugehörigen Wetterdaten über die externe REST-API ab.                                 | Hoch          | US-02              |
| **FA-03** | Das Dashboard zeigt Wetterdaten im zeitlichen Verlauf eines Tages an (z. B. stündliche Messwerte).                                                                 | Mittel        | US-03              |
| **FA-04** | Das System stellt aktuelle Wetterwerte wie Temperatur, Niederschlag und Luftfeuchtigkeit in Echtzeit dar.                                                          | Hoch          | US-04              |
| **FA-05** | Das System bietet die Möglichkeit, Verlaufsdaten der letzten Stunden anzuzeigen (z. B. Durchschnitts- oder Minimal-/Maximalwerte).                                 | Mittel        | US-05              |
| **FA-06** | Alle dargestellten Wetterwerte werden mit verständlichen und einheitlichen Einheiten (°C, %, mm Regen) angezeigt.                                                  | Hoch          | US-06              |
| **FA-07** | Das System erlaubt Entwicklern, neue Wetterdatenquellen (z. B. zusätzliche APIs) über eine klar definierte Schnittstelle hinzuzufügen oder auszutauschen.          | Mittel        | US-07              |
| **FA-08** | Das System bietet Entwicklern die Möglichkeit, Testdaten lokal oder über eine Simulation einzuspeisen, um die Verarbeitung unabhängig von externen APIs zu testen. | Mittel        | US-08              |
| **FA-09** | Bei erfolgreicher Abfrage speichert das System die Wetterdaten temporär im Cache, um wiederholte API-Abfragen zu vermeiden.                                        | Mittel        | US-02, US-03       |
| **FA-10** | Das System aktualisiert die angezeigten Wetterdaten in regelmäßigen Abständen automatisch (z. B. alle 60 Sekunden).                                                | Mittel        | US-01, US-04       |

---

## 2. Randbedingungen

### 2.1 Technische Randbedingungen

- Programmiersprache: **Python 3.12**
- Kommunikation: **gRPC** (Remote Procedure Call)
- API-Anbindung: **REST (Schnittstelle zu OpenWeatherMap)**
- Deployment: **Containerbasiert (Docker)**  
- Entwicklungsplattform: **HAW Informatik Compute Cloud (ICC)**
- Versionsverwaltung: **GitLab Repository**
- Dokumentation: **Markdown / ARC42**

---

### 2.2 Organisatorische Randbedingungen

- Teamgröße: 2 Teilnehmer  
- Dauer: 1 Semester  
- Abgabeformat: funktionaler Prototyp + wissenschaftliche Dokumentation  
- Präsentationen: alle 3 Wochen  
- Wöchentliche Projektberichte (abwechselnd durch Teammitglieder)  
- Mindestens 2 Berichte pro Person für PVL  
- Code und Doku müssen konsistent sein  

---

### 2.3 Konzeptionelle Randbedingungen

- Orientierung an Lehrinhalten „Verteilte Systeme“   
- Architekturprinzipien: lose Kopplung, Transparenz, Offenheit, Skalierbarkeit  
- Entwicklungsprozess: iterativ-inkrementell (Scrum-ähnlich)  
- Dokumentationsmethode: ARC42-Struktur als „living documentation“  

---

## 3. Kontextabgrenzung

Das folgende PlantUML-Diagramm zeigt den fachlichen und technischen Kontext des Systems
*Distributed Weather Dashboard*.


![Kontextabgrenzung](diagrams/context.png)

---

## 4. Lösungsstrategie

Dieses Kapitel beschreibt die grundlegenden Architekturentscheidungen, die maßgeblich das Design des Systems „Distributed Weather Dashboard“ prägen.  
Die Entscheidungen wurden auf Basis der funktionalen Anforderungen (Kap. 1) sowie der nicht-funktionalen Qualitätsziele (Kap. 10) getroffen.  
Ziel ist die Entwicklung eines verteilten, skalierbaren und transparenten Systems zur Aggregation von Wetterdaten aus mehreren externen Quellen.

---

## 4.1 Detaillierte technische Analyse

| Kategorie                      | Entscheidung / Begründung                                                                                                                                               |
|--------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Umgebung**                   | Das System wird containerisiert auf der HAW Informatik Compute Cloud (ICC) betrieben. Die Services laufen in separaten Docker-Containern, orchestriert über Kubernetes. |
| **Programmiersprache**         | Python 3.12 - wegen breiter Unterstützung für REST/gRPC.                                                                                                                |
| **Kommunikation intern**       | gRPC mit Protocol Buffers (proto3). Vorteil: Binäres, typisiertes Protokoll mit geringem Overhead für Service-zu-Service-Kommunikation.                                 |
| **Kommunikation extern**       | HTTP/REST zu öffentlichen Wetter-APIs.                                                                                                                                  |
| **Frameworks & Libraries**     | Flask (Aggregator REST API), grpcio / grpcio-tools (interne RPCs), requests (HTTP-Zugriffe).                                                                            |
| **Build & Deployment**         | Docker Compose (lokal), Kubernetes (Deployment auf ICC).                                                                                                                |
| **CI/CD-Tooling**              | GitLab CI mit automatischen Linter-Checks (flake8), Unit-Tests (pytest) und Build-Pipeline (Docker).                                                                    |
| **Persistenz**                 | Keine dauerhafte Datenhaltung (stateless Design). Caching über In-Memory Dictionary (TTL = 60 s).                                                                       |
| **Netzwerktopologie**          | Stern-Topologie: Aggregator als zentraler Koordinator <-> mehrere Analyzer über gRPC <-> externe APIs über HTTPS.                                                       |

Das Deployment erfolgt auf der HAW Informatik Compute Cloud (ICC), welche Quoten zur fairen Ressourcenverteilung durchsetzt.  
Jeder Nutzer verfügt standardmäßig über:

| Ressource            | Limit         |
|----------------------|---------------|
| CPU-Kerne            | 8             |
| Arbeitsspeicher      | 4 GB          |
| Cloud-Speicher       | 100 GB        |
| Pods                 | 50            |
| Services             | 10            |
| Persistent Volumes   | 5             |

#### Auswirkungen auf das Systemdesign
- **Skalierbarkeit:** Die Anzahl parallel lauffähiger Analyzer-Instanzen ist durch die Quoten begrenzt. Tests zur horizontalen Skalierung werden daher im Rahmen von 1–4 Analyzer-Instanzen durchgeführt.  
- **Ressourceneffizienz:** Alle Container werden bewusst leichtgewichtig gehalten (Python-Base-Image, kein persistenter Speicher).  
- **Requests & Limits:** Jedes Deployment enthält explizite Ressourcenanforderungen, um planbare Performance zu gewährleisten (z.B. **0.2 CPU, 512 MiB RAM** pro Analyzer).

---

## 4.2 Lösungsmethoden und Architekturprinzipien

Das System folgt einer **serviceorientierten Architektur (SOA)** mit klar getrennten, unabhängig skalierbaren Services:

1. **Aggregator-Service**  
   - Bietet die REST-Schnittstelle `/weather?city=<city>` für Nutzer oder externe Systeme.  
   - Verteilt eingehende Anfragen parallel an mehrere Analyzer.  
   - Führt Ergebnisse zusammen (Aggregation, Mittelwerte, Quellenangaben).  

2. **Analyzer-Services (3 Instanzen)**  
   - Jeder Analyzer ist spezialisiert auf eine externe Wetterquelle.  
   - Kommuniziert mit Aggregator über gRPC.   

3. **Fetcher-Komponente (intern in Analyzer)**  
   - Verantwortlich für REST-Kommunikation mit externer API, inklusive Retry + Circuit Breaker.  
   - Caching (TTL 60 s).  

Diese Struktur unterstützt **Shared Resources (API-Keys, Infrastruktur)**,  
**Openness (einfache Integration weiterer Analyzer)**,  
**Transparency (Quellenangabe im Ergebnis)**  
und **Scaling (horizontale Skalierung der Analyzer)**.

Außerdem folgt jeder Service intern einer mehrschichtigen Architektur:
- **Präsentationsschicht:** REST/gRPC Endpunkte
- **Geschäftslogik:** Datenverarbeitung, Aggregation
- **Datenzugriff:** Externe API-Kommunikation, Caching

Dadurch wird eine lose Kopplung und hohe Kohäsion erreicht.

---

## 4.3 Vorgehensmodell und Organisation

| Aspekt                     | Entscheidung                                                                                      |
|----------------------------|---------------------------------------------------------------------------------------------------|
| **Vorgehensmodell**        | Iterativ-inkrementell (Scrum-ähnlich) mit wöchentlichen Sprints.                                  |
| **Artefakte**              | Jede Woche: Report (Reflexion + Fortschritt), ARC42-Dokumentation im Repository, CI-Status.       |
| **Review-Zyklen**          | Jede 3. Woche: Präsentation und Review durch Betreuer.                                            |
| **Dokumentation**          | „Living Documentation“ in Markdown, automatisch versioniert im Git-Repository (`/docs/arc42.md`). |
| **Entscheidungsnachweise** | Architekturentscheidungen werden in `/docs/decisions/` als ADR-Dateien dokumentiert.              |

---

## 4.4 Technologische Eckpfeiler

| Technologischer Baustein       | Zweck / Nutzen                                                                  |
|--------------------------------|---------------------------------------------------------------------------------|
| **gRPC / Protobuf**            | Hochperformante, typisierte RPC-Kommunikation zwischen Aggregator und Analyzer. |
| **REST / HTTP**                | Standardisierte externe API-Zugriffe (externe Wetterdienste).                   |
| **Docker / Kubernetes (ICC)**  | Portables Deployment, horizontale Skalierung und Lastverteilung.                |
| **CI/CD Pipeline (GitLab)**    | Automatisierte Builds, Tests, Linting und Dokumentationsprüfung.                |

---

## 4.5 Verknüpfung mit Qualitätszielen

| Qualitätsziel                   | Szenario                                                                     | Lösungsansatz                                              | Verweis               |
|---------------------------------|------------------------------------------------------------------------------|------------------------------------------------------------|-----------------------|
| **Skalierbarkeit**              | Bei hoher Anfragezahl kann das System weitere Analyzer-Container hinzufügen. | Kubernetes Deployment + horizontale Skalierung.            | -> Kap. 10 (NFA-05)   |
| **Transparenz**                 | Nutzer erhält Wetterdaten inkl. Quellenangabe und Aggregationsdetails.       | Aggregator liefert „source breakdown“ im JSON-Ergebnis.    | -> Kap. 2 & 6         |
| **Fehlertoleranz**              | Eine API fällt aus, zwei liefern Daten -> System bleibt funktionsfähig.      | Retry-Mechanismus + Circuit Breaker + Partial Results.     | -> Kap. 10 (NFA-04)   |
| **Offenheit / Erweiterbarkeit** | Integration neuer APIs mit minimalem Aufwand.                                | Standardisiertes gRPC-Interface `ComputeForCity()`.        | -> Kap. 5             |
| **Shared Resources**            | Nutzung gemeinsamer Ressourcen (Container, Load Balancer, API Keys).         | Gemeinsame Infrastruktur auf ICC mit zentralem Monitoring. | -> Kap. 7             |

---

## 5. Bausteinsicht

---

## 6. Laufzeitsicht

---

## 7. Verteilungssicht

---

## 8. Querschnittliche Konzepte

---

## 9. Architekturentscheidungen

Die wichtigsten Architekturentscheidungen werden im Ordner  
[`/docs/decisions`](./decisions/) dokumentiert.

| ID       | Entscheidung                                                 | Link                                               |
|----------|--------------------------------------------------------------|----------------------------------------------------|
| ADR-0001 | Wahl der Sprache & Kommunikation (Python + gRPC)             | [ADR-0001](./decisions/0001-use-python-grpc.md)    |
| ADR-0002 | Wahl einer serviceorientierten Architektur (SOA)             | [ADR-0002](./decisions/0002-architecture-style.md) |
| ADR-0003 | Kommunikationsprotokolle (gRPC intern, REST extern)          | [ADR-0003](./decisions/0003-communication-prot.md) |
| ADR-0004 | Containerisierung & Deployment (Kubernetes auf ICC)          | [ADR-0004](./decisions/0004-deployment.md)         |
| ADR-0005 | Fehlerbehandlung & Resilienz (Retry, Circuit Breaker, Cache) | [ADR-0005](./decisions/0005-error-handling.md)     |
| ADR-0006 | CI/CD Pipeline und Qualitätssicherung                        | [ADR-0006](./decisions/0006-ci-cd.md)              |

---

## 10. Qualitätsanforderungen

Die Qualitätssicherung des Systems *Distributed Weather Dashboard* erfolgt anhand messbarer nicht-funktionaler Anforderungen (NFA).  
Jede Anforderung ist prüfbar, mit Testkriterien versehen und auf den Endpunkt `/weather?city=<city>` bezogen.  

| ID         | Qualitätsziel                           | Beschreibung / Zielwert                                                                                                                             |
|------------|-----------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------|
| **NFA-01** | **Antwortzeit (Performance)**           | 95 %-Quantil der Antwortzeit (P95) ≤ 2,0 Sekunden unter moderater Last (10 gleichzeitige Nutzer).                                                   |
| **NFA-02** | **Durchsatz (Throughput)**              | Mindestens 50 Anfragen pro Minute können stabil beantwortet werden, ohne Fehlermeldungen.                                                           |
| **NFA-03** | **Verfügbarkeit (Availability)**        | Das System ist zu mindestens 99 % der Zeit erreichbar.                                                                                              |
| **NFA-04** | **Fehlertoleranz (Resilienz)**          | Bei Ausfall der externen Wetter-API: maximal 3 Wiederholversuche mit exponentiellem Backoff; Circuit Breaker öffnet nach 5 Fehlern für 60 Sekunden. |
| **NFA-05** | **Skalierbarkeit (Horizontal Scaling)** | Verdopplung der Analyzer-Instanzen (1 -> 2 -> 4) reduziert die durchschnittliche Verarbeitungszeit um mindestens 20 %.                              |
| **NFA-06** | **Cache-Effizienz**                     | Der Fetcher-Cache (TTL = 60 s) erreicht bei wiederholten Abfragen derselben Stadt eine Trefferquote ≥ 70 %.                                         |
| **NFA-07** | **Beobachtbarkeit (Observability)**     | Jede Anfrage besitzt eine eindeutige `request_id`                                                                                                   |

---

### 10.1 Risiko- und Priorisierungsmatrix

| Kategorie                        | Zugehörige NFAs                                                    | Risiko bei Nichterfüllung                                                                       | Priorität       |
|----------------------------------|--------------------------------------------------------------------|-------------------------------------------------------------------------------------------------|-----------------|
| **Leistung / Performance**       | NFA-01 (Antwortzeit), NFA-02 (Durchsatz), NFA-06 (Cache-Effizienz) | System reagiert zu langsam oder überlastet; Nutzer verlieren Vertrauen oder brechen Nutzung ab. | Hoch            |
| **Zuverlässigkeit / Stabilität** | NFA-03 (Verfügbarkeit), NFA-04 (Fehlertoleranz)                    | System ist häufig nicht erreichbar oder bricht bei externen Fehlern zusammen.                   | Sehr hoch       |
| **Skalierbarkeit / Effizienz**   | NFA-05 (Skalierbarkeit)                                            | Steigende Last kann nicht bewältigt werden; Ressourcen werden ineffizient genutzt.              | Hoch            |
| **Wartbarkeit / Monitoring**     | NFA-07 (Beobachtbarkeit)                                           | Fehler lassen sich schwer nachverfolgen; längere Ausfallzeiten und höhere Wartungskosten.       | Mittel bis hoch |
---

## 11. Risiken und technische Schulden

---

## 12. Glossar

| Begriff        | Bedeutung                                                  |
|----------------|------------------------------------------------------------|
| **gRPC**       | Framework für Remote Procedure Calls zwischen Services     |
| **REST-API**   | Schnittstelle zur Abfrage von Wetterdaten                  |
| **Aggregator** | Zentraler Service zur Koordination und Ergebnisaggregation |
| **Analyzer**   | Service zur Berechnung von Wetterstatistiken               |
| **Fetcher**    | Service zum Abruf externer Wetterdaten                     |
| **ICC**        | Informatik Compute Cloud (HAW) - Ausführungsumgebung       |
| **ARC42**      | Standardisierte Architektur-Dokumentationsvorlage          |
| **FA**         | Funktionale Anforderung                                    |
| **NFA**        | Nicht-funktionale Anforderung                              |
| **P95**        | 95 %-Quantil (Performance-Metrik)                          |
| **TTL**        | Time To Live (Cache-Gültigkeitsdauer)                      |
