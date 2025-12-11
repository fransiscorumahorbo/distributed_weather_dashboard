# Architektur-Dokumentation – Distributed Weather Dashboard Middleware
*(nach ARC42, Version 2024)*

---

## 1. Einführung und Ziele

### 1.1 Problemdefinition und Zielsetzung

Die Middleware von **Distributed Weather Dashboard** dient der Kommunikation zwischen den Knoten des verteilten Systems.  


---

### 1.2 Stakeholder

| **Stakeholder**              | **Ziele / Interessen**                                                                                                                     | **Spezifische Anforderungen & Erwartungen**                                                                                                       |
|------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------|
| **Projektteam (Entwickler)** | Erfolgreiche Umsetzung eines verteilten Systems; Anwendung der im Modul erlernten Konzepte                                                 | - Verständliche und modular aufgebaute Architektur<br>- Möglichkeit, Konzepte wie gRPC, Skalierung und Fehlertoleranz praktisch zu implementieren |
| **Betreuer / Dozent**        | Nachvollziehbare technische Umsetzung nach den Prinzipien verteilter Systeme und gut strukturierte Dokumentation mit methodischem Vorgehen | - Nachvollziehbares Projektmanagement nach SE-Methodiken<br>- Präsentierbare, funktionsfähige Demonstration                                       |
| **Externe API-Provider**     | Bereitstellung von Wetterdaten über standardisierte Schnittstellen                                                                         | - Einhaltung von Nutzungsbedingungen und Abfragelimits<br>- Korrekte Authentifizierung und API-Request-Formate                                    |
| **Infrastruktur / HAW ICC**  | Bereitstellung der verteilten Ausführungsumgebung für das Projekt                                                                          | - Containerisierte Deployment-Struktur (Docker)<br>- Ressourcen- und Netzwerkanforderungen klar definiert                                         |

---

### 1.3 User Stories

| **ID**    | **User Story**                                                                                                      | 
|-----------|---------------------------------------------------------------------------------------------------------------------|
| **US-01** | Als Knoten möchte ich mit einem anderen Knoten im verteilten System asynchron kommunizieren können.                 |
| **US-02** | Als Knoten möchte ich mit externen APIs kommunizieren können.                                                       |
| **US-03** | Als Knoten möchte ich mit dem Nutzer kommunizieren können.                                                          | 

#### 1.4 Use Cases

Alle Use Cases sind unter [`/docs/usecases.md`](usecases_middleware.md/) zu finden.

| **Use Case ID** | **Titel**                               | **Link**                                                                         |
|-----------------|-----------------------------------------|----------------------------------------------------------------------------------|
| UC-01           | Kommunikation zwischen internen Knoten  | [UC-01](./usecases_middleware#use-case-1-kommunikation-zwischen-internen-knoten) |
| UC-02           | Kommunikation mit externen APIs         | [UC-02](./usecases_middleware#use-case-2-kommunikation-mit-externen-apis)        |
| UC-03           | Kommunikation mit dem Nutzer            | [UC-03](./usecases_middleware#use-case-3-kommunikation-mit-dem-nutzer)           |

---

### 1.5 Funktionale Anforderungen

| **ID**    | **Beschreibung**                                                                                               | **Priorität** | **Abgeleitet aus**  |
|-----------|----------------------------------------------------------------------------------------------------------------|---------------|---------------------|
| **FA-01** | Die Middleware muss asynchrone Funktionsaufrufe zwischen Knoten im verteilten System ermöglichen.              | Hoch          | US-01               |
| **FA-02** | Die Middleware muss die synchrone Kommunikation mit externen Wetter-APIs unterstützen.                         | Hoch          | US-02               |
| **FA-03** | Die Middleware muss die synchrone Kommunikation mit dem Nutzer über HTTP ermöglichen.                          | Hoch          | US-03               |
| **FA-04** | Die Middleware muss sicherstellen, dass die Funktionsaufrufe an die richtigen Empfänger weitergeleitet werden. | Hoch          | US-01, US-02, US-03 |

---

## 2. Randbedingungen

### 2.1 Technische Randbedingungen

- Deployment: **Containerbasiert (Docker)**  
- Entwicklungsplattform: **HAW Informatik Compute Cloud (ICC)**

---

### 2.2 Organisatorische Randbedingungen

- Teamgröße: 2 Teilnehmer  
- Dauer: 1 Semester  
- Abgabeformat: funktionaler Prototyp + wissenschaftliche Dokumentation  
- Präsentationen: alle 3 Wochen  
- Wöchentliche Projektberichte (abwechselnd durch Teammitglieder)  
- Mindestens 2 Berichte pro Person für PVL   

---

## 3. Kontextabgrenzung

### 3.1 Fachlicher Kontext

| Kommunikationspartner         | Eingaben an Middleware                                        | Ausgabe von Middleware             |
|-------------------------------|---------------------------------------------------------------|------------------------------------|
| Knoten des verteilten Systems | Funktionsaufrufe mit Parametern (z.B. Stadtname, Koordinaten) | Weiterleiten an Zielknoten         |
| Externe Wetter-APIs           | API-Antworten auf Knoten-Requests                             | Weiterleiten an richtigen Knoten   |
| Nutzer                        | Anfrage für Wetterdaten                                       | Weiterleiten an Knoten des Systems |

### 3.2 Technischer Kontext

![Technischer Kontext](./diagrams/technical_context_middleware.png)

| Nachbar / Umgebung           | Typ                       | Beschreibung                                                                                                               |
|------------------------------|---------------------------|----------------------------------------------------------------------------------------------------------------------------|
| Computer (Knoten)            | Docker-Container          | Knoten der Applikation                                                                                                     | 
| Middleware                   | Kommunikationsschicht     | Für die Kommunikation im verteilten System zuständig; trennt Applikation und Betriebssystem                                | 
| Local OS                     | Betriebssystem            | Lokales Betriebssystem eines Knotens                                                                                       | 
| Python-Interpreter Version 3 | Laufzeitumgebung          | Interpreter, in dem die Application inkl. Middleware ausgeführt wird und der die Python-Standardbibliothek bereitstellt.   | 
| Docker-Container             | Ausführungsumgebung       | Infrastruktur, in der der Python-Interpreter und die Application inkl. Middleware laufen.                                  | 
| Kubernetes                   | Container-Orchestrierung  | Verwaltung und Orchestrierung der Docker-Container in der HAW ICC.                                                         |

### 3.3 Systemgrenzen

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

---

## 4. Lösungsstrategie

Dieses Kapitel beschreibt die grundlegenden architektonischen, Entwurfs- und technologischen Strategien, die das Design des Systems „Distributed Weather Dashboard“ prägen.  
Die Strategien wurden aus den funktionalen Anforderungen (Kap. 1), den Qualitätszielen (Kap. 10) und den Randbedingungen (Kap. 2) abgeleitet.

---

### 4.1 Architekturprinzipien

| Ziel und Anforderung                                | Architektonischer Ansatz          | Details                                                                |
|-----------------------------------------------------|-----------------------------------|------------------------------------------------------------------------|
| Asynchrone Kommunikation                            | Callback Pattern                  |                                                                        |
| Minimierung der Antwortzeit (NFA-01)                | Asynchrone Kommunikation via gRPC |                                                                        |
| Kommunikation mit externen APIs (FA-02)             | Kommunikation via HTTP            |                                                                        |
| Kommunikation mit dem Nutzer (FA-03)                | Kommunikation via HTTP            |                                                                        |
| Nutzung von verschiedenen Kommunikationsprotokollen | Zwei Middlewares, gRPC & REST     | gRPC für Kommunikation zwischen Knoten; REST für externe APIs & Nutzer |
| Load Balancing & Skalierbarkeit (NFA-04)            | Round-Robin                       |                                                                        |

---

### 4.3 Technologieentscheidungen
- **Sprache:** Python 3.12
- **Deployment:** Docker + Kubernetes (ICC)
- **CI/CD:** GitLab CI mit pytest und flake8
- **Kommunikation:** gRPC über TCP und HTTP
- 
---

### 4.4 Organisationsstrategien
- Iterativ-inkrementelles Vorgehen mit wöchentlichen Sprints  
- Architekturentscheidungen dokumentiert als ADRs  
- „Living Documentation“ in Markdown (ARC42-Struktur)  

---

## 5. Bausteinsicht

![Bausteinsicht](./diagrams/bausteinsicht.png)

### Legende

#### Level 0:

| Baustein       | Beschreibung                                                  |
|----------------|---------------------------------------------------------------|
| **View**       | Layer 1, Web-Oberfläche zur Suche und Anzeige der Wetterdaten |
| **Controller** | Layer 2, Koordination der Anfragen und Kommunikation          |
| **Fetcher**    | Layer 3 (Teil des Models), Datenbeschaffung                   |
| **Aggregator** | Layer 3 (Teil des Models), Aggregation der Wetterdaten        |

#### Level 1:

| Baustein            | Beschreibung                                                                                                                                                                                                                                                                    |
|---------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RequestHandler**  | Nimmt Anfragen der GUI entgegen, bereitet sie mit weiteren Informationen auf (RequestID, Timezone, Lat, Lon); Ruft über FetcherFacade die Roh-Daten ab und lässt Daten von Aggregator aggregieren; Bietet eine Callback-Schnittstelle für den Aggregator und für die Fassade an |
| **FetcherFacade**   | Vereinfachte Schnittstelle für den RequestHandler zur Kommunikation mit den Fetchern; Verteilt Anfragen asynchron an die verschiedenen Fetcher-Instanzen und erhält die Ergebnisse über eine Callback-Schnittstelle                                                             |
| **FetcherServer**   | Dient als Eintrittspunkt für Anfragen vom RequestHandler.                                                                                                                                                                                                                       |
| **Cache**           | Speichert temporär Wetterdaten pro Fetcher zur Reduzierung der API-Last.                                                                                                                                                                                                        |
| **Adapter**         | Implementiert die spezifische Logik zur Kommunikation mit den externen APIs. Nutzt die Informationen des Requests, um mit den externen APIs zu kommunizieren und wandelt die Responses in einheitliche Datenobjekte um.                                                         |
| **CircuitBreaker**  | Schutzschicht zwischen Adapter und externer API. Überwacht die Fehlerraten der API-Anfragen und steuert den Zugriff auf die externen APIs basierend auf dem aktuellen Zustand (geschlossen/offen).                                                                              |


## 6. Laufzeitsicht

### Aktivitätsdiagramme

#### View
![Aktivitätsdiagramm View](./diagrams/runtime/activity_view.png)

#### Model
![Aktivitätsdiagramm Fetcher](./diagrams/runtime/activity_model1.png) <br>
![Aktivitätsdiagramm Aggregator](./diagrams/runtime/activity_model2.png)

### Sequenzdiagramme

#### View
![Sequenzdiagramm View](./diagrams/runtime/runtime_view.png)

#### Controller
![Sequenzdiagramm Controller](./diagrams/runtime/runtime_controller.png)

#### Model
![Sequenzdiagramm Model Fetcher extern](./diagrams/runtime/runtime_model1.png) <br>
![Sequenzdiagramm Model Fetcher intern Case 1](./diagrams/runtime/runtime_model1_case1.png) <br>
![Sequenzdiagramm Model Fetcher intern Case 2](./diagrams/runtime/runtime_model1_case2.png) <br>
![Sequenzdiagramm Model Fetcher intern Case 3](./diagrams/runtime/runtime_model1_case3.png) <br>
![Sequenzdiagramm Model Aggregator](./diagrams/runtime/runtime_model2.png)


---

## 7. Verteilungssicht

---

## 8. Querschnittliche Konzepte

## 8.1 RPC-Kommunikationsarchitektur

Die Middleware implementiert ein **eigenes, leichtgewichtiges RPC-Modell**, da eine vollständige gRPC-Integration für das Projekt nicht notwendig ist und unnötige Komplexität erzeugen würde.

**Zentrale Eigenschaften der RPC-Middleware:**

- **(Meist) Asynchrone Kommunikation** über Nachrichtenobjekte (Request/Callback).
- **Request-IDs** zur Zuordnung mehrerer Antworten zu einem Ursprungsaufruf.
- **Callback-basierte Rücklieferung** von Ergebnissen.
- **Architektur**: Client-Server Modell mit Stub- und Skeleton-Klassen nach Tanenbaum.

Damit bildet die RPC-Middleware das Fundament für alle Aufrufe zwischen den Pods der Applikation.

---

## 8.2 Circuit Breaker Konzept

Externe API-Aufrufe (Bright Sky, OpenMeteo, WeatherAPI) sind unzuverlässig.  
Die Middleware enthält daher einen **Circuit Breaker**, der Fehlerszenarien kontrolliert handhabt.

**Funktionsweise:**

- **Closed** --> API-Aufrufe werden zugelassen.  
- **Open** --> API ist als ausgefallen markiert, alle Aufrufe werden sofort abgeblockt.  
- **Half-Open** --> Testaufruf entscheidet über State-Recovery.

**Konfigurierter Ablauf für unser System:**

| Parameter               | Wert                                  |
|-------------------------|---------------------------------------|
| Maximal erlaubte Fehler | 3                                     |
| Retry-Zeitpunkte        | exponentielles Backoff (2^n Sekunden) |
| Circuit Open Duration   | 60 Sekunden                           |
| Rückgabe im Fehlerfall  | null                                  |

---

## 8.3 Proxy- und Routing-Konzept

### 8.3.1 Reverse Proxy für Nutzeranfragen

Zwischen Benutzer und Middleware befindet sich ein **Reverse Proxy**.

**Aufgaben:**

- Eingehende HTTP-Anfragen annehmen.
- Schutz vor direkten Zugriffen auf interne Komponenten.

---

## 8.4 Fehler- und Ausnahmebehandlung

Systemweite Mechanismen:

- **Timeouts auf jeder RPC-Stufe**
- **Circuit Breaker für externe APIs**  
- **Request-ID überall verpflichtend**  
- **Partial Results möglich**  
- **Logging für alle Fehlerpfade**

---

## 9. Architekturentscheidungen

Die wichtigsten Architekturentscheidungen werden im Ordner  
[`/docs/decisions`](./decisions/) dokumentiert.

| ID       | Entscheidung                                                 | Link                                               |
|----------|--------------------------------------------------------------|----------------------------------------------------|
| ADR-0001 | Wahl der Sprache & Kommunikation (Python + gRPC)             | [ADR-0001](./decisions/0001-use-python-grpc.md)    |
| ADR-0002 | Wahl einer MVC Architektur                                   | [ADR-0002](./decisions/0002-architecture-style.md) |
| ADR-0003 | Kommunikationsprotokolle (gRPC intern, REST extern)          | [ADR-0003](./decisions/0003-communication-prot.md) |
| ADR-0004 | Containerisierung & Deployment (Kubernetes auf ICC)          | [ADR-0004](./decisions/0004-deployment.md)         |
| ADR-0005 | Fehlerbehandlung & Resilienz (Retry, Circuit Breaker, Cache) | [ADR-0005](./decisions/0005-error-handling.md)     |
| ADR-0006 | CI/CD Pipeline und Qualitätssicherung                        | [ADR-0006](./decisions/0006-ci-cd.md)              |

---

## 10. Qualitätsanforderungen

Die Qualitätssicherung des Systems *Distributed Weather Dashboard* erfolgt anhand messbarer nicht-funktionaler Anforderungen (NFA).  
Jede Anforderung ist prüfbar, mit Testkriterien versehen und auf den Endpunkt `/weather?city=<city>&country=<country>` bezogen.  

| ID         | Qualitätsziel                           | Beschreibung / Zielwert                                                                                                                                                            |
|------------|-----------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **NFA-01** | **Antwortzeit (Performance)**           | 95 %-Quantil der Antwortzeit (P95) ≤ 2,0 Sekunden Verarbeitung (von Eingang des HTTP-Request bis vor Absendung des HTTP-Responses) unter moderater Last (10 gleichzeitige Nutzer). |
| **NFA-02** | **Durchsatz (Throughput)**              | Mindestens 50 Anfragen pro Minute können stabil beantwortet werden, ohne Fehlermeldungen.                                                                                          |
| **NFA-03** | **Fehlertoleranz (Resilienz)**          | Bei Ausfall der externen Wetter-API: maximal 3 Wiederholversuche mit exponentiellem Backoff; Circuit Breaker öffnet danach für 60 Sekunden.                                        |
| **NFA-04** | **Skalierbarkeit (Horizontal Scaling)** | Verdopplung der Fetcher-Instanzen (1 -> 2 -> 4) reduziert die durchschnittliche Verarbeitungszeit um mindestens 20 %.                                                              |
| **NFA-05** | **Cache-Effizienz**                     | Der Fetcher-Cache (TTL = 60 s) erreicht bei wiederholten Abfragen derselben Stadt eine Trefferquote ≥ 70 %.                                                                        |

---

### 10.1 Risiko- und Priorisierungsmatrix

| Kategorie                        | Zugehörige NFAs                                                    | Risiko bei Nichterfüllung                                                                       | Priorität       |
|----------------------------------|--------------------------------------------------------------------|-------------------------------------------------------------------------------------------------|-----------------|
| **Leistung / Performance**       | NFA-01 (Antwortzeit), NFA-02 (Durchsatz), NFA-05 (Cache-Effizienz) | System reagiert zu langsam oder überlastet; Nutzer verlieren Vertrauen oder brechen Nutzung ab. | Hoch            |
| **Zuverlässigkeit / Stabilität** | NFA-03 (Fehlertoleranz)                                            | System ist häufig nicht erreichbar oder bricht bei externen Fehlern zusammen.                   | Sehr hoch       |
| **Skalierbarkeit / Effizienz**   | NFA-04 (Skalierbarkeit)                                            | Steigende Last kann nicht bewältigt werden; Ressourcen werden ineffizient genutzt.              | Hoch            |

---

## 11. Risiken und technische Schulden

# Fachliche Risiken

| **Risiko**                                                               | **Beschreibung**                                                                                                                            |
|--------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------------------|
| **Abhängigkeit von externen Wetter-APIs**                                | Rate-Limits, Ausfälle oder API-Änderungen können Funktionen beeinträchtigen oder Ergebnisse verhindern.                                     |


# Technische Risiken

| **Risiko**                                           | **Beschreibung**                                                                                                   |
|------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------|
| **Eigene RPC-Middleware anstelle gRPC**              | Selbstentwickelte Kommunikation erhöht das Risiko von Fehlern in Retry-Logik, Timeouts, Marshalling.               |
| **Komplexität der Callback-basierten Asynchronität** | Gefahr von verlorenen Nachrichten und schwer reproduzierbaren Fehlern.                                             |
| **Falsch konfigurierte Circuit-Breaker**             | Zu früh offen --> viele Partial Results; zu spät offen --> Überlastung oder Rate-Limit-Verletzungen externer APIs. |

---

## 12. Glossar

| Begriff        | Bedeutung                                               |
|----------------|---------------------------------------------------------|
| **gRPC**       | Framework für Remote Procedure Calls zwischen Services  |
| **REST-API**   | Schnittstelle zur Abfrage von Wetterdaten               |
| **Handler**    | Zentrale Koordinationskomponente des Systems            |
| **Aggregator** | Service zur Ergebnisaggregation                         |
| **Fetcher**    | Service zum Abruf externer Wetterdaten                  |
| **ICC**        | Informatik Compute Cloud (HAW) - Ausführungsumgebung    |
| **ARC42**      | Standardisierte Architektur-Dokumentationsvorlage       |
| **FA**         | Funktionale Anforderung                                 |
| **NFA**        | Nicht-funktionale Anforderung                           |
| **P95**        | 95 %-Quantil (Performance-Metrik)                       |
| **TTL**        | Time To Live (Cache-Gültigkeitsdauer)                   |
