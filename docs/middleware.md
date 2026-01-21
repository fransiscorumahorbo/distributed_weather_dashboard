# Architektur-Dokumentation – Distributed Weather Dashboard Middleware
*(nach ARC42, Version 2024)*

---

## 1. Einführung und Ziele

### 1.1 Problemdefinition und Zielsetzung

Die Middleware von **Distributed Weather Dashboard** dient der Kommunikation zwischen den Knoten des verteilten Systems.  


---

### 1.2 Stakeholder

| **Stakeholder**              | **Ziele / Interessen**                                                                                                                     | **Spezifische Anforderungen & Erwartungen**                                                                                                      |
|------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------|
| **Projektteam (Entwickler)** | Erfolgreiche Umsetzung eines verteilten Systems; Anwendung der im Modul erlernten Konzepte                                                 | - Verständliche und modular aufgebaute Architektur<br>- Möglichkeit, Konzepte wie RPC, Skalierung und Fehlertoleranz praktisch zu implementieren |
| **Betreuer / Dozent**        | Nachvollziehbare technische Umsetzung nach den Prinzipien verteilter Systeme und gut strukturierte Dokumentation mit methodischem Vorgehen | - Nachvollziehbares Projektmanagement nach SE-Methodiken<br>- Präsentierbare, funktionsfähige Demonstration                                      |
| **Externe API-Provider**     | Bereitstellung von Wetterdaten über standardisierte Schnittstellen                                                                         | - Einhaltung von Nutzungsbedingungen und Abfragelimits<br>- Korrekte Authentifizierung und API-Request-Formate                                   |
| **Infrastruktur / HAW ICC**  | Bereitstellung der verteilten Ausführungsumgebung für das Projekt                                                                          | - Containerisierte Deployment-Struktur (Docker)<br>- Ressourcen- und Netzwerkanforderungen klar definiert                                        |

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

- Teamgröße: 2 Teilnehmer (zum Ende 4 Teilnehmer)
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

![Technischer Kontext](diagrams/middleware/technical_context_middleware.png)

| Nachbar / Umgebung      | Typ                     | Beschreibung                                                                                               |
|-------------------------|-------------------------|------------------------------------------------------------------------------------------------------------|
| DWD-Application         | Fachanwendung           | Nutzt die Middleware per RPC, um Wetterdaten anzufordern und Ergebnisse für die Weboberfläche zu erhalten. |
| Nginx Proxy             | Reverse Proxy / Gateway | Nimmt eingehende HTTP-Anfragen entgegen und leitet sie geschützt an die DWD-Middleware weiter.             |
| External – Weather APIs | Externes IT-System      | Stellt über HTTPS die externen Wetterdaten bereit, die von der Middleware abgerufen werden.                |
| Docker-Container        | Ausführungsumgebung     | Containerisierte Infrastruktur, in der die DWD-Middleware ausgeführt wird.                                 |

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

| Ziel und Anforderung                                | Architektonischer Ansatz         | Details                                                                                                                                               |
|-----------------------------------------------------|----------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------|
| Asynchrone Kommunikation intern                     | Callback Pattern                 |                                                                                                                                                       |
| Minimierung der Antwortzeit (NFA-01)                | Asynchrone Kommunikation via RPC | Direkte Antwort mit ACK/ERROR, später Callback; Cache für bereits gelesene Requests, damit doppelt gesendete Requests nicht doppelt ausgeführt werden |
| Kommunikation mit externen APIs (FA-02)             | Kommunikation via HTTP           | Synchron                                                                                                                                              |
| Kommunikation mit dem Nutzer (FA-03)                | Kommunikation via HTTP           | Synchron                                                                                                                                              |
| Nutzung von verschiedenen Kommunikationsprotokollen | Middleware für RPC & HTTP        | RPC für Kommunikation zwischen Knoten; HTTP für externe APIs & Nutzer                                                                                 |
| Fehlertoleranz (NFA-03)                             | Retry mit Exponential Backoff    | Circuit Breaker Pattern                                                                                                                               |

---

### 4.3 Technologieentscheidungen
- **Sprache:** Python 3.12
- **Deployment:** Docker + Kubernetes (ICC)
- **CI:** GitLab CI mit pytest 
- **Kommunikation:** RPC und HTTP

---

### 4.4 Organisationsstrategien
- Iterativ-inkrementelles Vorgehen mit wöchentlichen Sprints  
- Architekturentscheidungen dokumentiert als ADRs  
- „Living Documentation“ in Markdown (ARC42-Struktur)  

---

## 5. Bausteinsicht

![Bausteinsicht](diagrams/middleware/components/middleware_bausteinsicht.png)

### Legende

#### Level 1:

| Baustein       | Beschreibung                                                                 |
|----------------|------------------------------------------------------------------------------|
| **RPC_MW**     | Middleware für die Kommunikation zwischen Knoten im verteilten System.       |
| **HTTP_MW**    | Middleware für die Kommunikation mit externen APIs und dem Nutzer über HTTP. |


#### Level 2:

| Baustein           | Beschreibung                                                                                                                                                                                                                                                                                                          |
|--------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RPCClientStub**  | Teil der RPC Middleware, der Funktionsaufrufe marshallt, sie als RpcMessage verpackt und an entfernte Knoten weiterleitet. Wird von ApplicationStubs genutzt                                                                                                                                                          |
| **RPCSkeleton**    | Teil der RPC Middleware, der RpcMessages entgegennimmt, sie unmarshallt, ein ACK zurücksendet und an die Funktion der Zielkomponente aufruft. Wird von ApplicationStubs genutzt                                                                                                                                       |
| **RpcProtocol**    | Datenstrukturen zur Repräsentation der RPC-Kommunikation inkl. Callback-Infos, Message, Ack und Errors.                                                                                                                                                                                                               |
| **HTTPClientStub** | Eingangs-Stubs für die Kommunikation mit externen Wetter-APIs. Enthält eine Liste von APIs und erstellt aus Funktionsaufrufen einen HTTP-Request und wandelt die Response in ein einheitliches Datenobjekt um.                                                                                                        |                                                                                                  |
| **CircuitBreaker** | Implementierung des Circuit Breaker Patterns zur Erhöhung der Resilienz bei API-Aufrufen.                                                                                                                                                                                                                             |
| **HTTPServerStub** | Eingangs-Stub für die Kommunikation mit dem Nutzer über HTTP. Enthält alle Endpunkte, unter anderem `/` für die Homepage und `/weather`. Erstellt eine RequestID und wandelt den HTTP Request in einen Methodenaufruf der View um. Lazy cachet beim ersten Request die Dateien aus der View für schnellere Responses. |

### Sequenzdiagramme

#### Kommunikation intern (RPC)
![Sequenzdiagramm RPC intern](diagrams/middleware/runtime/middleware_rpc_runtime.png)

#### Kommunikation extern (HTTP) mit Nutzer
![Sequenzdiagramm User HTTP](diagrams/middleware/runtime/middleware_http_user_runtime.png)

#### Kommunikation extern (HTTP) mit Wetter-APIs
![Sequenzdiagramm Weather API HTTP](diagrams/middleware/runtime/middleware_http_weatherapi_runtime.png)


---

## 7. Verteilungssicht

![Verteilungssicht](diagrams/application/deployment/verteilungssicht.png)

---

## 8. Querschnittliche Konzepte

## 8.1 RPC-Kommunikationsarchitektur

Die Middleware implementiert ein **eigenes, leichtgewichtiges RPC-Modell**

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
- **Open** --> API ist als ausgefallen markiert, alle Aufrufe werden sofort abgeblockt.hal

**Konfigurierter Ablauf für unser System:**

| Parameter               | Wert                                  |
|-------------------------|---------------------------------------|
| Maximal erlaubte Fehler | 5                                     |
| Retry-Zeitpunkte        | exponentielles Backoff (2^n Sekunden) |
| Circuit Open Duration   | 60 Sekunden  / 900 Sekunden           |
| Rückgabe im Fehlerfall  | None                                  |

---

## 8.3 Proxy- und Routing-Konzept

### 8.3.1 Reverse Proxy für Nutzeranfragen

Zwischen Benutzer und Middleware befindet sich ein Nginx **Reverse Proxy**.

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

## 8.5 Sticky Routing

Für die Kommunikation zwischen den Knoten wird **Sticky Routing** verwendet. 
Dadurch wird sichergestellt, dass bei Callback-basierten RPC-Aufrufen die Antwort immer an den ursprünglichen Aufrufer zurückgesendet wird.

---

## 8.4 Callback-Konzept zur asynchronen Kommunikation

Die Kommunikation zwischen den Tiers erfolgt asynchron über ein Callback-Pattern. Dabei gibt es in der Implementierung zwei Ausprägungen:

**(1) In-Process / innerhalb eines Tiers (direkte Objekte):**
- Der Aufrufer übergibt ein Callback-Objekt (Interface-Implementierung) direkt an die aufgerufene Komponente.
- Beispiel: RequestHandler → WDPFacade (interner Callback), WDPFacade → RequestHandler (gesammeltes Ergebnis).

**(2) Inter-Tier / über RPC (CallbackSpec):**
- Callback-Objekte selbst werden nicht über das Netzwerk transportiert.
- Stattdessen wird ein **CallbackSpec(host, port, method)** serialisiert mitgesendet.
- Der Empfänger konstruiert daraus einen passenden RPC-Client-Stub und führt den Callback später als RPC-Invoke auf `host:port/method` aus.
- Beispiel: View → Controller (CallbackSpec zur View), Controller → WDP/Aggregator (CallbackSpec zurück zum Controller).

Damit bleibt die fachliche Schnittstelle callback-basiert, während der Transport in verteilten Setups über CallbackSpec abgebildet wird.
---

## 9. Architekturentscheidungen

Die wichtigsten Architekturentscheidungen werden im Ordner  
[`/docs/decisions`](./decisions/) dokumentiert.

| ID       | Entscheidung                                                 | Link                                                 |
|----------|--------------------------------------------------------------|------------------------------------------------------|
| ADR-0001 | Wahl der Sprache (Python)                                    | [ADR-0001](./decisions/0001-use-python.md)           |
| ADR-0003 | Kommunikationsprotokolle (RPC intern, REST extern)           | [ADR-0003](./decisions/0003-communication-prot.md)   |
| ADR-0004 | Containerisierung & Deployment (Kubernetes auf ICC)          | [ADR-0004](./decisions/0004-deployment.md)           |
| ADR-0005 | Fehlerbehandlung & Resilienz (Retry, Circuit Breaker, Cache) | [ADR-0005](./decisions/0005-error-handling.md)       |
| ADR-0006 | CI  Pipeline und Qualitätssicherung                          | [ADR-0006](decisions/0006-ci.md)                     |

---

## 10. Qualitätsanforderungen

Die Qualitätssicherung des Systems *Distributed Weather Dashboard* erfolgt anhand messbarer nicht-funktionaler Anforderungen (NFA).  
Jede Anforderung ist prüfbar, mit Testkriterien versehen und auf den Endpunkt `/weather?city=<city>&country=<country>` bezogen.  

| ID         | Qualitätsziel                           | Beschreibung / Zielwert                                                                                                                                                            |
|------------|-----------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **NFA-01** | **Antwortzeit (Performance)**           | 95 %-Quantil der Antwortzeit (P95) ≤ 2,0 Sekunden Verarbeitung (von Eingang des HTTP-Request bis vor Absendung des HTTP-Responses) unter moderater Last (10 gleichzeitige Nutzer). |
| **NFA-02** | **Durchsatz (Throughput)**              | Mindestens 50 Anfragen pro Minute können stabil beantwortet werden, ohne Fehlermeldungen.                                                                                          |
| **NFA-03** | **Fehlertoleranz (Resilienz)**          | Bei Ausfall der externen Wetter-API: maximal 3 Wiederholversuche mit exponentiellem Backoff; Circuit Breaker öffnet danach für 60 Sekunden.                                        |
| **NFA-04** | **Cache-Effizienz**                     | Der WDP-Cache (TTL = 60 s) erreicht bei wiederholten Abfragen derselben Stadt eine Trefferquote ≥ 70 %.                                                                            |

---

### 10.1 Risiko- und Priorisierungsmatrix

| Kategorie                        | Zugehörige NFAs                                                    | Risiko bei Nichterfüllung                                                                       | Priorität       |
|----------------------------------|--------------------------------------------------------------------|-------------------------------------------------------------------------------------------------|-----------------|
| **Leistung / Performance**       | NFA-01 (Antwortzeit), NFA-02 (Durchsatz), NFA-04 (Cache-Effizienz) | System reagiert zu langsam oder überlastet; Nutzer verlieren Vertrauen oder brechen Nutzung ab. | Hoch            |
| **Zuverlässigkeit / Stabilität** | NFA-03 (Fehlertoleranz)                                            | System ist häufig nicht erreichbar oder bricht bei externen Fehlern zusammen.                   | Sehr hoch       |

---

## 11. Risiken und technische Schulden

### Fachliche Risiken

| **Risiko**                                                                    | **Beschreibung**                                                                                                                                                                                                       |
|-------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Abhängigkeit von externen Wetter-APIs**                                     | Rate-Limits, Ausfälle oder API-Änderungen können Funktionen beeinträchtigen oder Ergebnisse verhindern. Vor allem OpenMeteo hat über die ICC meist schon seine Request-Limits erreicht und wird nicht mit ausgewertet. |
| **Bright Sky liefert unvollständige Daten für Länder außerhalb Deutschlands** | Fehlende oder ungenaue Wetterdaten können die Qualität der angezeigten Informationen mindern.                                                                                                                          |


### Technische Risiken

| **Risiko**                                           | **Beschreibung**                                                                                                   |
|------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------|
| **Eigene RPC-Middleware anstelle gRPC**              | Selbstentwickelte Kommunikation erhöht das Risiko von Fehlern in Retry-Logik, Timeouts, Marshalling.               |
| **Falsch konfigurierte Circuit-Breaker**             | Zu früh offen --> viele Partial Results; zu spät offen --> Überlastung oder Rate-Limit-Verletzungen externer APIs. |

---

## 12. Glossar

| Begriff        | Bedeutung                                            |
|----------------|------------------------------------------------------|
| **RPC**        | Remote Procedure Calls zwischen Services             |
| **REST-API**   | Schnittstelle zur Abfrage von Wetterdaten            |
| **Controller** | Zentrale Koordinationskomponente des Systems         |
| **Aggregator** | Service zur Ergebnisaggregation                      |
| **WDP**        | Service zum Abruf externer Wetterdaten               |
| **ICC**        | Informatik Compute Cloud (HAW) - Ausführungsumgebung |
| **ARC42**      | Standardisierte Architektur-Dokumentationsvorlage    |
| **FA**         | Funktionale Anforderung                              |
| **NFA**        | Nicht-funktionale Anforderung                        |
| **P95**        | 95 %-Quantil (Performance-Metrik)                    |
| **TTL**        | Time To Live (Cache-Gültigkeitsdauer)                |
