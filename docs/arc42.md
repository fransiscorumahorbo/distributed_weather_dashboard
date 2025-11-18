# Architektur-Dokumentation – Distributed Weather Dashboard
*(nach ARC42, Version 2024)*

---

## 1. Einführung und Ziele

### 1.1 Problemdefinition und Zielsetzung

Das Projekt **Distributed Weather Dashboard** dient der Entwicklung eines verteilten Systems zur Sammlung und Aggregation von Wetterdaten.  
Ziel ist es, anhand eines realistischen Anwendungsfalls die Prinzipien verteilter Systeme praktisch umzusetzen.

Ziel des Projekts ist es, ein **modular aufgebautes System** zu entwickeln, das:

1. Wetterdaten von öffentlichen REST-APIs abruft,
2. die Ergebnisse in einem zentralen Aggregator zusammenführt und  
3. eine Webschnittstelle zur Abfrage der Resultate bereitstellt.

---

### 1.2 Stakeholder

| **Stakeholder**              | **Ziele / Interessen**                                                                                                                     | **Spezifische Anforderungen & Erwartungen**                                                                                                       |
|------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------|
| **Projektteam (Entwickler)** | Erfolgreiche Umsetzung eines verteilten Systems; Anwendung der im Modul erlernten Konzepte                                                 | - Verständliche und modular aufgebaute Architektur<br>- Möglichkeit, Konzepte wie gRPC, Skalierung und Fehlertoleranz praktisch zu implementieren |
| **Betreuer / Dozent**        | Nachvollziehbare technische Umsetzung nach den Prinzipien verteilter Systeme und gut strukturierte Dokumentation mit methodischem Vorgehen | - Nachvollziehbares Projektmanagement nach SE-Methodiken<br>- Präsentierbare, funktionsfähige Demonstration                                       |
| **Nutzer**                   | Nutzung eines stabilen, einfachen Dashboards zur Anzeige aggregierter Wetterdaten                                                          | - Schnelle und zuverlässige Anwendung                                                                                                             |
| **Externe API-Provider**     | Bereitstellung von Wetterdaten über standardisierte Schnittstellen                                                                         | - Einhaltung von Nutzungsbedingungen und Abfragelimits<br>- Korrekte Authentifizierung und API-Request-Formate                                    |
| **Infrastruktur / HAW ICC**  | Bereitstellung der verteilten Ausführungsumgebung für das Projekt                                                                          | - Containerisierte Deployment-Struktur (Docker)<br>- Ressourcen- und Netzwerkanforderungen klar definiert                                         |

---

### 1.3 User Stories

| **ID**    | **User Story**                                                                                                                        | 
|-----------|---------------------------------------------------------------------------------------------------------------------------------------|
| **US-01** | Als Nutzer möchte ich nach einer Stadt suchen und mir die Wetterdaten anzeigen lassen.                                                |
| **US-02** | Als Nutzer möchte ich über das Dashboard mir die Wetterdaten über den ganzen Tag anschauen.                                           |
| **US-03** | Als Nutzer möchte ich die aktuellen  Wetterdaten wie Temperatur, Niederschlag und Luftfeuchtigkeit sehen.                             | 
| **US-04** | Als Nutzer möchte ich verständliche Einheiten und Bezeichnungen wie °C, % und mm Regen sehen.                                         |
| **US-05** | Als Entwickler möchte ich neue Quellen für Wetterdaten (APIs) hinzufügen oder austauschen können.                                     |  
| **US-06** | Als Entwickler möchte ich Testdaten einspeisen können, um die Datenverarbeitung unabhängig von der externen API zu testen.            |

#### 1.4 Use Cases

Alle Use Cases sind unter [`/docs/usecases.md`](usecases.md/) zu finden.

| **Use Case ID** | **Titel**                                         | **Link**                                                                            |
|-----------------|---------------------------------------------------|-------------------------------------------------------------------------------------|
| UC-01           | Wetterdaten einer Stadt suchen und anzeigen       | [UC-01](./usecases.md#use-case-1-wetterdaten-einer-stadt-suchen-und-anzeigen)       |
| UC-02           | Tages- und Verlaufsdaten anzeigen                 | [UC-02](./usecases.md#use-case-2-tages--und-verlaufsdaten-anzeigen)                 |
| UC-03           | Neue Wetterdatenquellen hinzufügen                | [UC-03](./usecases.md#use-case-3-neue-wetterdatenquellen-hinzufügen)                |
| UC-04           | Testdaten einspeisen und Datenverarbeitung prüfen | [UC-04](./usecases.md#use-case-4-testdaten-einspeisen-und-datenverarbeitung-prüfen) |

---

### 1.5 Funktionale Anforderungen

| **ID**    | **Beschreibung**                                                                                                                                                   | **Priorität** | **Abgeleitet aus** |
|-----------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------|---------------|--------------------|
| **FA-01** | Das System ermöglicht die Eingabe einer Stadt über ein Suchfeld und ruft die zugehörigen Wetterdaten ab.                                                           | Hoch          | US-01              |
| **FA-02** | Das System stellt aktuelle Wetterwerte wie Temperatur, Niederschlag und Luftfeuchtigkeit dar.                                                                      | Hoch          | US-03              |
| **FA-03** | Alle dargestellten Wetterwerte werden mit verständlichen und einheitlichen Einheiten (°C, %, mm Regen) angezeigt.                                                  | Hoch          | US-04              |
| **FA-04** | Das Dashboard zeigt Wetterdaten im zeitlichen Verlauf eines Tages an (stündliche Messwerte).                                                                       | Hoch          | US-02              |
| **FA-06** | Das System erlaubt Entwicklern, neue Wetterdatenquellen (z. B. zusätzliche APIs) über eine klar definierte Schnittstelle hinzuzufügen oder auszutauschen.          | Hoch          | US-06              |
| **FA-07** | Das System bietet Entwicklern die Möglichkeit, Testdaten lokal oder über eine Simulation einzuspeisen, um die Verarbeitung unabhängig von externen APIs zu testen. | Hoch          | US-07              |
| **FA-08** | Bei erfolgreicher Abfrage speichert das System die Wetterdaten temporär im Cache, um wiederholte API-Abfragen zu vermeiden.                                        | Hoch          | US-01, US-02       |

---

## 2. Randbedingungen

### 2.1 Technische Randbedingungen

- Programmiersprache: **Python 3.12**
- Kommunikation: **gRPC** (Remote Procedure Call)
- API-Anbindung: **RESTful API**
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

### 3.1 Fachlicher Kontext

| Kommunikationspartner                                     | Eingaben an System                                                           | Ausgaben vom System                                                               |
|-----------------------------------------------------------|------------------------------------------------------------------------------|-----------------------------------------------------------------------------------|
| Nutzer (Frontend / API-Client)                            | Anfrage GET /weather?city=<city>&country=<country> mit optionalen Parametern | Aggregierte Wetterdaten (Temperatur, Feuchtigkeit, Quellenangaben) im JSON-Format |
| Externe Wetter-APIs (Open-Meteo, Bright Sky, Weather API) | –                                                                            | Rohdaten zu Wetterparametern für angefragte Stadt (REST-Responses)                |
| Entwicklungsumgebung (ICC)                                | Containerbereitstellung, Netzwerkressourcen                                  | Laufzeitumgebung für verteilte Services (Aggregator, Fetcher)                     |



### 3.2 Technischer Kontext

![Technischer Kontext](./diagrams/technical_context.png)

Legende:
- User Device with Internet Connection: Nutzergerät (Browser oder API-Client)
- ICC Cluster (HAW): Ausführungsumgebung
- Handler Service: Anfrageverwaltung und -verteilung
- Aggregator Service: Aggregation der gefetchten Daten
- Fetcher Services: Verteilte Adapterkomponenten
- External Weather APIs: Öffentliche Wetterdatenquellen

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

#### Auswirkungen auf das Systemdesign
- **Skalierbarkeit:** Die Anzahl parallel lauffähiger Fetcher-Instanzen ist durch die Quoten begrenzt. Tests zur horizontalen Skalierung werden daher im Rahmen von 1 bis 4 Fetcher-Instanzen durchgeführt.  
- **Ressourceneffizienz:** Alle Container werden bewusst leichtgewichtig gehalten (Python-Base-Image, kein persistenter Speicher).  
- **Requests & Limits:** Jedes Deployment enthält explizite Ressourcenanforderungen, um planbare Performance zu gewährleisten (z.B. **0.2 CPU, 512 MiB RAM** pro Fetcher).

### 3.4 Externe Schnittstellen

- In diesem Abschnitt werden die externen Schnittstellen des Systems beschrieben. Hierbei wird unterschieden zwischen der **Nutzer-API** (Frontend) und den **externen Wetter-APIs**.

#### 3.4.1 Nutzer-API (Frontend)

**Zweck:**  
Stellt den Benutzern bzw. externen Clients eine HTTP/REST-Schnittstelle bereit,  
über die aktuelle Wetterdaten abgefragt werden können.  
Diese Schnittstelle wird sowohl vom Webfrontend als auch von Test Clients genutzt.


**Schnittstellenübersicht:**

| **HTTP-Methode** | **Endpoint**                             | **Beschreibung**                                       | **Request-Parameter**                                        | **Verwendetes Protokoll** |
|------------------|------------------------------------------|--------------------------------------------------------|--------------------------------------------------------------|---------------------------|
| `GET`            | `/`                                      | Liefert die Homepage.                                  | /                                                            | HTTP / 1.1                |
| `GET`            | `/weather?city=<city>&country=<country>` | Liefert aktuelle Wetterdaten für die angegebene Stadt. | `city` – Name der Stadt (String) `country` - Name des Landes | HTTP / 1.1                |

**Datenaustausch:**  
- **Request:**  
  - HTTP `GET`-Anfrage an das System 
  - Übergabe von Parametern über die URL (Query-Parameter):  
    - `city` – Name der Stadt *(z. B. "Hamburg“)*  
    - `country` - Name des Landes *(z. B. "Germany)*

- **Response:**  
  - Das System liefert die Antwort im **JSON-Format** mit den angeforderten Wetterdaten.  
  - Die Antwort enthält: Temperatur, Luftfeuchtigkeit und Niederschlag.  
  - Beispiel:  
    ```json
    {
      "city": "Hamburg",
      "country": "Germany",
      "timestamp": "2025-11-12T00:00",
      "localdate": "2025-11-12T06:00",
      "time": ["2025-11-12T00:00", "2025-11-12T01:00", "2025-11-12T02:00", ...],
      "partial" : ["yes", "no"],
      "temperature": [5, 6, 7, 7, ...],
      "humidity": [5, 6, 7, 7, ...],
      "precipitation": [5, 6, 7, 7, ...]
    }
    ```

- **Fehlerfälle:**  
  - `400 Bad Request` – Ungültige oder fehlende Parameter  
  - `404 Not Found` – Keine Daten für die angegebene Stadt verfügbar  
  - `500 Internal Server Error` – Fehler bei der Verarbeitung oder Kommunikation mit externen APIs


#### 3.4.2 Externe Wetter-APIs 

**Zweck:**  
Abruf aktueller und historischer Wetterdaten von externen Quellen.  
Diese Daten werden über die *Fetcher Services* bezogen.

**Authentifizierung:**  
API-Key (abhängig vom jeweiligen Anbieter).  

**Schnittstellenübersicht:**

| **API-Anbieter**                                          | **Basis-URL / Endpoint**                 | **Verwendetes Protokoll** | **Datentyp / Format** | 
|-----------------------------------------------------------|------------------------------------------|---------------------------|-----------------------|
| [Open-Meteo API](external-weather-APIs.md#open-meteo-api) | `https://api.open-meteo.com/v1/forecast` | HTTPS / 1.1               | JSON                  | 
| [Bright Sky API](external-weather-APIs.md#bright-sky-api) | `https://api.brightsky.dev/weather`      | HTTPS / 1.1               | JSON                  | 
| [WeatherAPI](external-weather-APIs.md#weatherapi)         | `https://api.weatherapi.com/v1/forecast` | HTTP / 1.1                | JSON                  | 

**Datenaustausch:**  
- **Request:** 
  - HTTP GET mit Query-Parametern (`lat`, `lon`, `apikey`, `hours`, etc.)  
- **Response:** 
  - JSON-Daten mit aktuellen Wetterdaten.

---

## 4. Lösungsstrategie

Dieses Kapitel beschreibt die grundlegenden architektonischen und technologischen Strategien, die das Design des Systems „Distributed Weather Dashboard“ prägen.  
Die Strategien wurden aus den funktionalen Anforderungen (Kap. 1), den Qualitätszielen (Kap. 10) und den Randbedingungen des ICC-Deployments abgeleitet.

---

### 4.1 Architekturprinzipien
- Serviceorientierte Architektur (SOA) mit Handler-, Aggregator- und Fetcher-Services
- Klare Verantwortlichkeitsverteilung (Single Responsibility)
- Lose Kopplung über gRPC, definierte Schnittstellen über Protobuf
- Interne Dreischichtenstruktur (API, Logik, Datenzugriff)
- Load Balancing und horizontale Skalierung der Fetcher-Services mit Kubernetes

---

### 4.2 Supporting Patterns
| Muster                          | Beschreibung                                                                          |
|---------------------------------|---------------------------------------------------------------------------------------|
| **Adapter Pattern**             | Fetcher implementiert einen Adapter für jede spezifische Wetter-API.                  |
| **Circuit Breaker Pattern**     | Erhöht Resilienz: Retry & Backoff, Verhindern von Überlastung externer APIs (NFA-03). |
| **Caching Pattern (TTL Cache)** | Reduziert API-Last, erhöht Antwortzeiten, erfüllt NFA-05 (≥70 % Cache-Hit-Rate).      |

---

### 4.3 Technologieentscheidungen
- **Sprache:** Python 3.12 (breite Bibliotheksunterstützung, gRPC/Flask)
- **Kommunikation:** REST (extern), gRPC (intern)
- **Deployment:** Docker + Kubernetes (ICC)
- **CI/CD:** GitLab CI mit pytest und flake8

---

### 4.4 Qualitätsstrategien
| Qualitätsziel                | Strategischer Ansatz                                               |
|------------------------------|--------------------------------------------------------------------|
| **Performance (NFA-01)**     | Asynchrone Kommunikation und gRPC zur Minimierung der Latenz       |
| **Resilienz (NFA-03)**       | Retry mit exponentiellem Backoff, Circuit Breaker, Partial Results |
| **Skalierbarkeit (NFA-04)**  | Horizontale Skalierung der Fetcher-Pods                            |
| **Cache-Effizienz (NFA-05)** | In-Memory-Caching (TTL 60 s)                                       |
| **Observability (NFA-06)**   | `request_id`                                                       |

- Für weitere Details siehe Kap. 10 (Qualitätsanforderungen).
---

### 4.5 Organisationsstrategien
- Iterativ-inkrementelles Vorgehen mit wöchentlichen Sprints  
- Architekturentscheidungen dokumentiert als ADRs  
- „Living Documentation“ in Markdown (ARC42-Struktur)  

---

### 4.6 Begründung der Strategien
- Die serviceorientierte Struktur unterstützt die Skalierbarkeit und Offenheit des Systems,  
- die ICC-Cloud erzwingt Containerisierung,  
- gRPC wurde gewählt, um die Latenz in der internen Kommunikation gering zu halten,  
- und Caching verbessert den Durchsatz bei mehrfachen Anfragen derselben Stadt.

---

## 5. Bausteinsicht

### 5.1 Level 0: Systemübersicht

![Systemübersicht](./diagrams/Bausteinsicht_lvl0.png)

#### Bausteine:

| Komponente              | Beschreibung                                                                                           |
|-------------------------|--------------------------------------------------------------------------------------------------------|
| Aggregator              | Zentrale Koordination: empfängt Nutzeranfragen, verteilt sie an Fetcher, aggregiert Ergebnisse.        |
| Fetcher                 | Service zur Datenbeschaffung einer spezifischen Wetterquelle und Umwandlung in einheitlichen Datentyp. |
| External APIs           | Drittanbieter-Wetterquellen.                                                                           |
| Client (User / Browser) | Nutzer, der über /weather?city=<city>&country=<country> Wetterdaten abruft.                            |


### 5.2 Level 1: Bausteinübersicht (Handler + Aggregator + Fetcher)

![Bausteinübersicht](./diagrams/Bausteinsicht_lvl1.png)

#### Bausteine:
- Handler:

| Komponente         | Beschreibung                                                                                                                                                                         |
|--------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| HandlerAPI (Flask) | Stellt den REST-Endpunkt /weather?city=<city> bereit und empfängt Benutzeranfragen.                                                                                                  |
| RequestHandler     | Nimmt eingehende Anfragen entgegen, validiert Parameter und erzeugt eine eindeutige request_id.                                                                                      |
| GRPCClientManager  | Sendet parallel gRPC-Anfragen an alle verfügbaren Fetcher-Services und verwaltet deren Antworten. Sendet Ergebnisse dann an Aggregator, wenn alle Fetcher-Responses angekommen sind. |
| ResponseFormatter  | Formatiert die aggregierten Ergebnisse als JSON-Antwort für den REST-Client.                                                                                                         |

- Aggregator:

| Komponente             | Beschreibung                                                                                      |
|------------------------|---------------------------------------------------------------------------------------------------|
| AggregatorAPI (Flask)  | Stellt den REST-Endpunkt /weather?city=<city>&country=<country> bereit und empfängt Benutzeranfragen.               |
| RequestHandler         | Nimmt eingehende Anfragen entgegen, validiert Parameter und erzeugt eine eindeutige request_id.   |
| GRPCClientManager      | Sendet parallel gRPC-Anfragen an alle verfügbaren Fetcher-Services und verwaltet deren Antworten. |
| ResultAggregator       | Kombiniert die Ergebnisse der Fetcher (Durchschnittswerte, Quellenzusammenführung).               |
| ResponseFormatter      | Formatiert die aggregierten Ergebnisse als JSON-Antwort für den REST-Client.                      |

- Fetcher:

| Komponente            | Beschreibung                                                                                                                                                                                                                                       |
|-----------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| FetcherServer (gRPC)  | Nimmt gRPC-Anfragen vom Handler entgegen und leitet sie an Adapter weiter.                                                                                                                                                                         |
| Adapter               | Liest Daten aus externen Wetterquellen und wandelt sie in ein einheitliches Format um. Erstellt das DTO, welches an den Aggregator gesendet wird. Nutzt Caching und Circuit Breaker, um die Last zu reduzieren und Fehlertoleranz sicherzustellen. |
| WeatherResultDTO      | Definiert das strukturierte Rückgabeformat für den Aggregator.                                                                                                                                                                                     |


### 5.3 Interne Schnittstellen (gRPC-Protobuf)
//TODO

---

## 6. Laufzeitsicht

![Laufzeitsicht](./diagrams/laufzeitsicht.png)

#### Beschreibung am Beispiel eines externen API-Aufrufs:
1. **Anfrageeingang**
   - Nutzer (oder externer Client) sendet eine HTTP-GET-Anfrage an den Aggregator-Endpunkt: GET /weather?city=<city>&country=<country>
   - Die Anfrage wird vom AggregatorAPI (Flask) entgegengenommen.
2. **Anfrageverarbeitung im Aggregator**
   - Der RequestHandler prüft die Parameter und erstellt eine eindeutige request_id.
   - Anschließend übergibt er die Anfrage an den GRPCClientManager.
3. **Verteilung an Fetcher-Services**
   - Der GRPCClientManager sendet parallel gRPC-Requests an alle aktiven Fetcher-Instanzen (z. B. Fetcher 1 = Open-Meteo, Fetcher 2 = Bright Sky, Fetcher 3 = WeatherAPI).
   - Jeder Fetcher verarbeitet die Anfrage unabhängig.
4. **Datensammlung im Fetcher**
   - Der FetcherServer empfängt den gRPC-Aufruf ComputeForCity(city) vom Aggregator.
   - Er leitet diesen an Adapter weiter, der die Anfrage domänenspezifisch verarbeitet und eine externe Anfrage an die Wetter-API sendet.
5. **Datenbeschaffung und Fehlerbehandlung**
   - Der Fetcher prüft zunächst, ob Daten im Cache vorhanden sind (TTL = 60 Sekunden).
     - Wenn Cache-Hit -> Daten werden direkt zurückgegeben.
     - Wenn Cache-Miss -> ein HTTP-Request wird an die zugehörige API gesendet (z. B. Open-Meteo REST-Endpunkt).
   - Bei fehlgeschlagenen Requests greift ein Retry-Mechanismus mit exponentiellem Backoff.
   - Nach fünf aufeinanderfolgenden Fehlern öffnet der Circuit Breaker und blockiert neue Requests für 60 Sekunden.
6. **Rückgabe der Ergebnisse**
   - Der Adapter wandelt die Rohdaten der APIs in ein einheitliches DTO um und sendet es über den FetcherServer über gRPC an den Handler zurück.
7. **Warten auf Antworten**
    - Der GRPCClientManager sammelt die Antworten aller Fetcher.
    - Sobald alle 3 Antworten eingegangen sind (oder Timeouts/Fehler auftreten), werden die Ergebnisse an den Aggregator weitergeleitet.
8. **Aggregation und Antwortaufbereitung**
   - Der AggregatorServer empfängt die gesammelten Fetcher-Ergebnisse und leitet sie an den ResultAggregator weiter.
   - Der ResultAggregator kombiniert sie.
   - Danach wird die aggregierte Antwort an den Handler zurückgesendet.
9. **Antwort an den Nutzer**
   - Der ResponseFormatter formatiert die aggregierten Daten als JSON.
   - Die fertige JSON-Antwort wird vom HandlerAPI mit HTTP 200 OK an den Nutzer gesendet.
   - Jede Antwort enthält:
     - request_id zur Nachverfolgung
     - Wetterdaten (Temperatur, Feuchtigkeit, Quelle)
     - Zeitstempel und beteiligte Fetcher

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
Jede Anforderung ist prüfbar, mit Testkriterien versehen und auf den Endpunkt `/weather?city=<city>&country=<country>` bezogen.  

| ID         | Qualitätsziel                           | Beschreibung / Zielwert                                                                                                                             |
|------------|-----------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------|
| **NFA-01** | **Antwortzeit (Performance)**           | 95 %-Quantil der Antwortzeit (P95) ≤ 2,0 Sekunden Verarbeitung (bis Ergebnis beim Handler ankommt) unter moderater Last (10 gleichzeitige Nutzer).  |
| **NFA-02** | **Durchsatz (Throughput)**              | Mindestens 50 Anfragen pro Minute können stabil beantwortet werden, ohne Fehlermeldungen.                                                           |
| **NFA-03** | **Fehlertoleranz (Resilienz)**          | Bei Ausfall der externen Wetter-API: maximal 3 Wiederholversuche mit exponentiellem Backoff; Circuit Breaker öffnet nach 5 Fehlern für 60 Sekunden. |
| **NFA-04** | **Skalierbarkeit (Horizontal Scaling)** | Verdopplung der Fetcher-Instanzen (1 -> 2 -> 4) reduziert die durchschnittliche Verarbeitungszeit um mindestens 20 %.                               |
| **NFA-05** | **Cache-Effizienz**                     | Der Fetcher-Cache (TTL = 60 s) erreicht bei wiederholten Abfragen derselben Stadt eine Trefferquote ≥ 70 %.                                         |
| **NFA-06** | **Beobachtbarkeit (Observability)**     | Jede Anfrage besitzt eine eindeutige `request_id`                                                                                                   |

---

### 10.1 Risiko- und Priorisierungsmatrix

| Kategorie                        | Zugehörige NFAs                                                    | Risiko bei Nichterfüllung                                                                       | Priorität       |
|----------------------------------|--------------------------------------------------------------------|-------------------------------------------------------------------------------------------------|-----------------|
| **Leistung / Performance**       | NFA-01 (Antwortzeit), NFA-02 (Durchsatz), NFA-05 (Cache-Effizienz) | System reagiert zu langsam oder überlastet; Nutzer verlieren Vertrauen oder brechen Nutzung ab. | Hoch            |
| **Zuverlässigkeit / Stabilität** | NFA-03 (Fehlertoleranz)                                            | System ist häufig nicht erreichbar oder bricht bei externen Fehlern zusammen.                   | Sehr hoch       |
| **Skalierbarkeit / Effizienz**   | NFA-04 (Skalierbarkeit)                                            | Steigende Last kann nicht bewältigt werden; Ressourcen werden ineffizient genutzt.              | Hoch            |
| **Wartbarkeit / Monitoring**     | NFA-06 (Beobachtbarkeit)                                           | Fehler lassen sich schwer nachverfolgen; längere Ausfallzeiten und höhere Wartungskosten.       | Mittel bis hoch |
---

## 11. Risiken und technische Schulden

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
