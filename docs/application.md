# Architektur-Dokumentation – Distributed Weather Dashboard Application
*(nach ARC42, Version 2024)*

---

## 1. Einführung und Ziele

### 1.1 Problemdefinition und Zielsetzung

Die Application von **Distributed Weather Dashboard** dient der Sammlung und Aggregation von Wetterdaten und deren Darstellung.  

Ziel des Projekts ist es, ein System zu entwickeln, das:

1. Wetterdaten von öffentlichen Wetterquellen abruft,
2. die Ergebnisse aggregiert und   
3. eine Benutzeroberfläche zur Abfrage der Resultate bereitstellt.

---

### 1.2 Stakeholder

| **Stakeholder**              | **Ziele / Interessen**                                                                                                                     | **Spezifische Anforderungen & Erwartungen**                                                                                                      |
|------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------|
| **Projektteam (Entwickler)** | Erfolgreiche Umsetzung eines verteilten Systems; Anwendung der im Modul erlernten Konzepte                                                 | - Verständliche und modular aufgebaute Architektur<br>- Möglichkeit, Konzepte wie RPC, Skalierung und Fehlertoleranz praktisch zu implementieren |
| **Betreuer / Dozent**        | Nachvollziehbare technische Umsetzung nach den Prinzipien verteilter Systeme und gut strukturierte Dokumentation mit methodischem Vorgehen | - Nachvollziehbares Projektmanagement nach SE-Methodiken<br>- Präsentierbare, funktionsfähige Demonstration                                      |
| **Nutzer**                   | Nutzung eines stabilen, einfachen Dashboards zur Anzeige aggregierter Wetterdaten                                                          | - Schnelle und zuverlässige Anwendung                                                                                                            |
| **Externe API-Provider**     | Bereitstellung von Wetterdaten über standardisierte Schnittstellen                                                                         | - Einhaltung von Nutzungsbedingungen und Abfragelimits<br>- Korrekte Authentifizierung und API-Request-Formate                                   |
| **Infrastruktur / HAW ICC**  | Bereitstellung der verteilten Ausführungsumgebung für das Projekt                                                                          | - Containerisierte Deployment-Struktur (Docker)<br>- Ressourcen- und Netzwerkanforderungen klar definiert                                        |

---

### 1.3 User Stories

| **ID**    | **User Story**                                                                                                      | 
|-----------|---------------------------------------------------------------------------------------------------------------------|
| **US-01** | Als Nutzer möchte ich nach einer Stadt suchen und mir die Wetterdaten anzeigen lassen.                              |
| **US-02** | Als Nutzer möchte ich über das Dashboard mir die Wetterdaten über den ganzen Tag anschauen.                         |
| **US-03** | Als Nutzer möchte ich die aktuellen  Wetterdaten wie Temperatur, Niederschlag und Luftfeuchtigkeit sehen.           | 
| **US-04** | Als Nutzer möchte ich verständliche Einheiten und Bezeichnungen wie °C, % und mm Regen sehen.                       | 
| **US-05** | Als Nutzer möchte ich das Zeitformat der Wetterdaten zwischen 24-Stunden-Anzeige und AM/PM-Anzeige wechseln können. |

#### 1.4 Use Cases

Alle Use Cases sind unter [`/docs/usecases.md`](usecases_application.md/) zu finden.

| **Use Case ID** | **Titel**                              | **Link**                                                                     |
|-----------------|----------------------------------------|------------------------------------------------------------------------------|
| UC-01           | Tages- und Verlaufsdaten anzeigen      | [UC-01](./usecases_application#use-case-1-tages--und-verlaufsdaten-anzeigen) |
| UC-02           | Zeitformat umschalten (AM/PM <-> 24h)  | [UC-02](./usecases_application#use-case-2-zeitformat-umschalten)             |

---

### 1.5 Funktionale Anforderungen

| **ID**    | **Beschreibung**                                                                                                     | **Priorität** | **Abgeleitet aus**   |
|-----------|----------------------------------------------------------------------------------------------------------------------|---------------|----------------------|
| **FA-01** | Das System ermöglicht die Eingabe einer Stadt über ein Suchfeld.                                                     | Hoch          | US-01                |
| **FA-02** | Das System stellt aktuelle Wetterwerte wie Temperatur, Niederschlag und Luftfeuchtigkeit dar.                        | Hoch          | US-03                |
| **FA-03** | Alle dargestellten Wetterwerte werden mit verständlichen und einheitlichen Einheiten (°C, %, mm Regen) angezeigt.    | Hoch          | US-04                |
| **FA-04** | Das Dashboard zeigt Wetterdaten im zeitlichen Verlauf eines Tages an (stündliche Messwerte).                         | Hoch          | US-02                |
| **FA-05** | Bei erfolgreicher Abfrage speichert das System die Wetterdaten temporär ab, um wiederholte Abfragen zu vermeiden.    | Hoch          | US-01, US-02         |
| **FA-06** | Das Dashboard zeigt die Wetterdaten für den lokalen Tag der gesuchten Stadt an.                                      | Hoch          | US-02                |
| **FA-07** | Der Nutzer kann das Zeitformat der Wetterdaten zwischen 24-Stunden-Anzeige und AM/PM-Anzeige wechseln.               | Mittel        | US-05                |

---

## 2. Randbedingungen

### 2.1 Technische Randbedingungen

- Deployment: **Containerbasiert (Docker)**  
- Entwicklungsplattform: **HAW Informatik Compute Cloud (ICC)**

---

### 2.2 Organisatorische Randbedingungen

- Teamgröße: 4 Teilnehmer  
- Dauer: 1 Semester  
- Abgabeformat: funktionaler Prototyp + wissenschaftliche Dokumentation  
- Präsentationen: alle 3 Wochen  
- Wöchentliche Projektberichte (abwechselnd durch Teammitglieder)  
- Mindestens 2 Berichte pro Person für PVL   

---

## 3. Kontextabgrenzung

### 3.1 Fachlicher Kontext

![Fachlicher Kontext](diagrams/application/business_context.png)

| Element                 | Beschreibung                                                                                       |
|-------------------------|----------------------------------------------------------------------------------------------------|
| User                    | Fachnutzer, der eine Stadt auswählt und eine Anfrage stellt.                                       |
| City-Request            | Fachliche Anfrage des Users mit der gewünschten Stadt.                                             |
| DWD-Application         | Zentrales System, das Anfragen verarbeitet, externe Wetterdaten beschafft und aufbereitet.         |
| City-Geodaten           | Abgeleitete Orts- bzw. Geokoordinaten, die zur Abfrage externer Quellen dienen.                    |
| Wettermesswerte         | Wetterdaten (z. B. Temperatur, Niederschlag), die von den externen Wetterquellen geliefert werden. |
| Aggregierte Wetterdaten | Vom System aufbereitete und aggregierte Wetterdaten, die dem User präsentiert werden.              |
| Externe Wetterquellen   | Externe Anbieter, die aktuelle Wettermesswerte bereitstellen.                                      |

### 3.2 Technischer Kontext

![Technischer Kontext](diagrams/application/technical_context.png)

| Nachbar / Umgebung                   | Typ                         | Beschreibung                                                                                            |
|--------------------------------------|-----------------------------|---------------------------------------------------------------------------------------------------------|
| User Device with Internet Connection | Clientgerät (Browser o. Ä.) | Endgerät des Nutzers, das die Weboberfläche aufruft und HTTP-Anfragen an die Application sendet.        | 
| Externe Wetter-APIs                  | Externes IT-System          | Drittanbieter-Dienste, von denen die Application aktuelle Wetterdaten abruft.                           | 
| Python-Interpreter Version 3         | Laufzeitumgebung            | Interpreter, in dem die Application ausgeführt wird und der die Python-Standardbibliothek bereitstellt. | 
| Docker-Container                     | Ausführungsumgebung         | Infrastruktur, in der der Python-Interpreter und die Application laufen.                                | 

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

| Ziel und Anforderung                          | Architektonischer Ansatz                                               | Details                                                                            |
|-----------------------------------------------|------------------------------------------------------------------------|------------------------------------------------------------------------------------|
| Web-App mit GUI                               | MVC als Architekturmuster                                              | GUI (View), Request-Handler (Controller), WeatherDataProvider & Aggregator (Model) |
| Datenbeschaffung von mehreren Wetterquellen   | WeatherDataProvider mit Proxy                                          |                                                                                    |
| Asynchrone Kommunikation                      | Callback Pattern                                                       |                                                                                    |
| Reduzierung der API-Last (FA-05, NFA-05)      | Caching Pattern (TTL Cache)                                            |                                                                                    |
| Erhöhung der Resilienz (NFA-03)               | Timeouts, Cache und Partial Results                                    |                                                                                    |
| Skalierbarkeit (NFA-04)                       | Horizontale Skalierung der WeatherDataProvider-Services via Kubernetes |                                                                                    |
| Entkopplung der Komponenten                   | Factories und Callback Pattern                                         |                                                                                    |
---

### 4.2 Supporting Patterns
| Muster                          | Beschreibung                                                                                                |
|---------------------------------|-------------------------------------------------------------------------------------------------------------|
| **Caching Pattern (TTL Cache)** | Reduziert API-Last, erhöht Antwortzeiten, erfüllt NFA-05 (≥70 % Cache-Hit-Rate).                            |
| **Callback Pattern**            | Asynchrone Kommunikation zwischen Komponenten                                                               |
| **Facade Pattern**              | Vereinfachte Schnittstelle für den RequestHandler zur Kommunikation mit den WeatherDataProvider-Komponenten |
| **Factory Pattern**             | Kapselt die Erstellung und Konfiguration der Komponenten hinter Interfaces                                  |

---

### 4.3 Technologieentscheidungen
- **Sprache:** Python 3.12
- **Deployment:** Docker + Kubernetes (ICC)
- **CI/CD:** GitLab CI mit pytest und flake8

---

### 4.4 Organisationsstrategien
- Iterativ-inkrementelles Vorgehen mit wöchentlichen Sprints  
- Architekturentscheidungen dokumentiert als ADRs  
- „Living Documentation“ in Markdown (ARC42-Struktur)  

---

## 5. Bausteinsicht

![Bausteinsicht](diagrams/application/components/bausteinsicht.png)

### Legende

#### Level 0:

| Baustein       | Beschreibung                                                  |
|----------------|---------------------------------------------------------------|
| **View**       | Layer 1, Web-Oberfläche zur Suche und Anzeige der Wetterdaten |
| **Controller** | Layer 2, Koordination der Anfragen und Kommunikation          |
| **WDP**        | Layer 3 (Teil des Models), Datenbeschaffung                   |
| **Aggregator** | Layer 3 (Teil des Models), Aggregation der Wetterdaten        |

#### Level 1:

| Baustein           | Beschreibung                                                                                                                                                                                                                                   |
|--------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **RequestHandler** | Nimmt Anfragen der GUI entgegen, reichert sie um Kontextinformationen an (Zeitzone, lokales Datum) und orchestriert den Ablauf: Start über WDPFacade, danach Aggregator-Aufruf; Bietet Callback-Schnittstellen für Aggregator und WDPFacade an |
| **WDPFacade**      | Vereinfachte Schnittstelle für den RequestHandler: startet asynchron 3 Provider-Fetches (api_id 1..3) über den WDP-Port, puffert die Antworten (inkl. Collect-Timeout) und liefert gesammelt per Callback an den RequestHandler zurück         |
| **WDPHandler**     | Dient als Eintrittspunkt für Anfragen vom RequestHandler.                                                                                                                                                                                      |
| **Cache**          | Speichert temporär Wetterdaten pro WDP-Pod zur Reduzierung der API-Last.                                                                                                                                                                       |
| **WDPProxy**       | Vermittelnde Instanz zwischen WDP und Middleware.                                                                                                                                                                                              |

## 6. Laufzeitsicht

### Aktivitätsdiagramme

#### View
![Aktivitätsdiagramm View](diagrams/application/runtime/activity_view.png)

#### Model
![Aktivitätsdiagramm Fetcher](diagrams/application/runtime/activity_model1.png) <br>
![Aktivitätsdiagramm Aggregator](diagrams/application/runtime/activity_model2.png)

### Sequenzdiagramme

#### View
![Sequenzdiagramm View](diagrams/application/runtime/runtime_view.png)

#### Controller
![Sequenzdiagramm Controller](diagrams/application/runtime/runtime_controller.png)

#### Model
![Sequenzdiagramm Model Fetcher extern](diagrams/application/runtime/runtime_model1.png) <br>
![Sequenzdiagramm Model Fetcher intern Case 1](diagrams/application/runtime/runtime_model1_case1.png) <br>
![Sequenzdiagramm Model Fetcher intern Case 3](diagrams/application/runtime/runtime_model1_case2.png) <br>
![Sequenzdiagramm Model Aggregator](diagrams/application/runtime/runtime_model2.png)


---

## 7. Verteilungssicht

![Verteilungssicht](diagrams/application/deployment/verteilungssicht.png)

---

7## 8. Querschnittliche Konzepte

### 8.1 MVC-Architektur

Die Anwendung folgt einem **Model-View-Controller-Architekturmuster (MVC)**, um Verantwortlichkeiten klar zu trennen und eine unabhängige Weiterentwicklung der einzelnen Teile zu ermöglichen.

- **Model**  
  Das Model kapselt die fachliche Logik zur Beschaffung, Normalisierung und Aggregation von Wetterdaten.  
  Es umfasst den **Aggregator** sowie den **WeatherDataProvider (WDP)**, der den Zugriff auf externe Wetterdienste abstrahiert.  
  Das Model stellt ausschließlich fachliche Schnittstellen bereit und ist unabhängig von Darstellung und Benutzerinteraktion.

- **View**  
  Die View stellt eine webbasierte Benutzeroberfläche bereit, über die Nutzer Städte auswählen und aggregierte Wetterdaten anzeigen lassen können.  
  Sie übernimmt Darstellung und Benutzerinteraktion, enthält aber auch technische Logik wie:
  - City/Country → Geokoordinaten (lat/lon) via lokalem Geo-Index (worldcities.csv)
  - asynchroner RPC-Aufruf an den Controller und internes Warten auf Callback/Timeout (Pending-State), bevor die HTML-Response gerendert wird.

- **Controller**  
  Der Controller vermittelt zwischen View und Model.  
  Der **RequestHandler** nimmt Anfragen der View entgegen, validiert/parst Eingaben (in Zusammenarbeit mit der View bzw. RPC-Skeleton), reichert sie um notwendige Kontextinformationen (z. B. Zeitzone und lokales Datum) an und koordiniert die Aufrufe an die Model-Komponenten. 
  Der Controller enthält keine Logik zur Datenbeschaffung oder Aggregation.

Durch diese Trennung werden eine klare Verantwortlichkeitszuordnung, eine reduzierte Kopplung sowie eine bessere Test- und Erweiterbarkeit der Anwendung erreicht.

---

### 8.2 Datenbeschaffungs-Konzept (WeatherDataProvider)

Die Beschaffung externer Wetterdaten erfolgt zentral über den **WeatherDataProvider (WDP)** im Model.

- Der WDP ist für die Anbindung aller externen Wetter-APIs zuständig.
- Die eigentliche Kommunikation mit den externen Wetterdiensten erfolgt über die Middleware, wodurch Protokoll- und Kommunikationsdetails aus der Applikation ausgelagert werden.

Dadurch bleibt die fachliche Logik der Anwendung stabil, auch wenn sich externe Schnittstellen ändern oder weitere Wetteranbieter integriert werden.

---

### 8.3 Fassaden-Konzept

Zur Entkopplung des Controllers von den internen Details der Datenbeschaffung wird ein **Fassaden-Konzept** eingesetzt.

- Die **WDPFacade** stellt dem Controller eine vereinfachte, fachliche Schnittstelle zur Verfügung.
- Der RequestHandler interagiert ausschließlich mit dieser Fassade und kennt weder die interne Struktur des WeatherDataProviders noch Details zur Parallelisierung oder Fehlerbehandlung.
- Intern koordiniert die Fassade die notwendigen Aufrufe und liefert dem Controller ein konsistentes Ergebnisobjekt zurück.

Die Fassade reduziert die Kopplung zwischen Controller und Model und ermöglicht spätere Anpassungen oder Erweiterungen der Datenbeschaffung ohne Änderungen an der Controller-Logik.

---
### 8.3 Factory-Konzept zur Entkopplung der Tiers

Zur Reduktion direkter Abhängigkeiten zwischen den Tiers wird ein **Factory-Konzept** eingesetzt.  
Jeder Tier stellt eine eigene Factory bereit, über die Instanzen bzw. Zugriffspunkte auf seine Funktionalität bezogen werden.

- **ControllerFactory**: wird von der View genutzt, um einen Controller-Zugriffspunkt zu erhalten.
- **AggregatorFactory**: wird vom Controller genutzt, um einen Aggregator-Zugriffspunkt zu erhalten.
- **WDPFactory**: wird vom Controller genutzt, um einen WeatherDataProvider-Zugriffspunkt zu erhalten.

Damit ist die Nutzung eines Tiers nicht an eine direkte Instanziierung oder konkrete Implementierung gebunden.  
Die Factory kapselt die Erzeugung bzw. Auswahl der konkreten Realisierung und stellt nach außen eine definierte Zugriffsmöglichkeit bereit.

Dieses Vorgehen unterstützt insbesondere die Trennung und spätere Verteilung einzelner Tiers auf getrennte Deploymenteinheiten, da die Kopplung nicht über direkte Objektbezüge, sondern über definierte Zugangspunkte erfolgt.

---

### 8.4 Callback-Konzept zur asynchronen Kommunikation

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

### 8.5 Caching- und Zustandskonzept (Trade-off)

Der WeatherDataProvider nutzt ein **lokales, pod-internes Cache-Konzept**, um wiederholte Anfragen an externe Wetter-APIs zu reduzieren.

- Bei horizontaler Skalierung des WeatherDataProviders existiert der Cache pro Pod.
- Ein geteilter, globaler Cache wird bewusst nicht eingesetzt.

Daraus ergeben sich folgende Konsequenzen:

- Cache-Treffer erfolgen nach dem **Best-Effort-Prinzip**.
- Aufeinanderfolgende Anfragen können auf unterschiedliche Pods verteilt werden und dadurch unterschiedliche Cache-Zustände vorfinden.
- Cache-Hits sind nicht garantiert, sondern opportunistisch.

Diese Entscheidung stellt einen bewussten Trade-off zwischen **Architektureinfachheit** und **Cache-Effizienz** dar und ist für den gegebenen Anwendungsfall akzeptabel, da wir auch nur einen TTL = 60s haben.

---

### 8.6 Timeout- und Partial-Result-Konzept (Implementierungsstand)

Zur Sicherstellung von Responsiveness und Resilienz sind in der aktuellen Implementierung mehrere Timeouts/Schichten vorhanden:

- **View-Wartezeit (HTTP-Antwort begrenzen):** Die View wartet intern nur bis `VIEW_TIMEOUT_S` auf den Controller-Callback und rendert sonst eine Timeout-Fehlerseite.
- **Controller Overall-Timeout:** Der RequestHandler beantwortet jede Anfrage spätestens nach `CONTROLLER_TIMEOUT_S` (Antwort per View-Callback mit `error="timeout"`).
- **WDPFacade Collect-Timeout:** Die WDPFacade wartet nur bis `WDP_COLLECT_TIMEOUT_S` auf alle drei Provider-Ergebnisse und liefert ansonsten ein *partial* Set an den RequestHandler (dto1/dto2/dto3 können `None` sein).

Der Aggregator ist darauf ausgelegt, `None`-Inputs zu akzeptieren und ein konsistentes Ergebnis (inkl. Partial-Markierung im DTO) zu erzeugen.

---

### 8.7 Wechsel von synchroner zu asynchroner Verarbeitung in der View

Die View liefert nach außen weiterhin eine „synchrone“ HTTP-Antwort (ein Request → eine HTML-Response), nutzt intern aber einen asynchronen RPC-Callback-Flow: 
- Beim Aufruf startet die View einen void-RPC-Request an den Controller und übergibt eine CallbackSpec (Host/Port/Method) für die Rückmeldung (asynchron). 
- Gleichzeitig legt sie einen Pending-State pro request_id an und wartet mit Event.wait(timeout) auf den Callback. 
- Sobald der Controller on_aggregated_weather_ready aufruft, wird der Pending-State gefüllt, das Event gesetzt und anschließend das Ergebnis geliefert (synchron). 
- Timeouts sorgen dafür, dass der HTTP-Request auch bei Verzögerungen in den nachgelagerten Tiers definiert beendet wird.

---

## 9. Architekturentscheidungen

Die wichtigsten Architekturentscheidungen werden im Ordner  
[`/docs/decisions`](./decisions/) dokumentiert.

| ID       | Entscheidung                                                 | Link                                               |
|----------|--------------------------------------------------------------|----------------------------------------------------|
| ADR-0001 | Wahl der Sprache (Python)                                    | [ADR-0001](./decisions/0001-use-python.md)         |
| ADR-0002 | Wahl einer MVC Architektur                                   | [ADR-0002](./decisions/0002-architecture-style.md) |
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
| **NFA-04** | **Skalierbarkeit (Horizontal Scaling)** | Verdopplung der WDP-Instanzen (1 -> 2 -> 4) reduziert die durchschnittliche Verarbeitungszeit um mindestens 20 %.                                                                  |
| **NFA-05** | **Cache-Effizienz**                     | Der WDP-Cache (TTL = 60 s) erreicht bei wiederholten Abfragen derselben Stadt eine Trefferquote ≥ 70 %.                                                                            |

---

### 10.1 Risiko- und Priorisierungsmatrix

| Kategorie                        | Zugehörige NFAs                                                    | Risiko bei Nichterfüllung                                                                       | Priorität       |
|----------------------------------|--------------------------------------------------------------------|-------------------------------------------------------------------------------------------------|-----------------|
| **Leistung / Performance**       | NFA-01 (Antwortzeit), NFA-02 (Durchsatz), NFA-05 (Cache-Effizienz) | System reagiert zu langsam oder überlastet; Nutzer verlieren Vertrauen oder brechen Nutzung ab. | Hoch            |
| **Zuverlässigkeit / Stabilität** | NFA-03 (Fehlertoleranz)                                            | System ist häufig nicht erreichbar oder bricht bei externen Fehlern zusammen.                   | Sehr hoch       |
| **Skalierbarkeit / Effizienz**   | NFA-04 (Skalierbarkeit)                                            | Steigende Last kann nicht bewältigt werden; Ressourcen werden ineffizient genutzt.              | Hoch            |

---

## 11. Risiken und technische Schulden

### Fachliche Risiken

| **Risiko**                                               | **Beschreibung**                                                                                                               |
|----------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------|
| **Qualität und Konsistenz der aggregierten Wetterdaten** | Unterschiedliche Datenmodelle der Provider (Zeitzonen, Einheiten, Auflösungen) können zu widersprüchlichen Ergebnissen führen. |
| **Fehlerhafte fachliche Aggregationslogik**              | Falsch implementierte Aggregationsregeln (z. B. Mittelwerte, Priorisierung von Quellen) verfälschen die angezeigten Werte.     |
| **Abhängigkeit von externen Wetter-APIs**                | Fachliche Funktionen der Applikation hängen direkt von Verfügbarkeit und Datenqualität externer Provider ab.                   |

### Technische Risiken

| **Risiko**                                                  | **Beschreibung**                                                                                                                                                                                    |
|-------------------------------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Starke Abhängigkeit der Controller von Fassade/Services** | Änderungen an Schnittstellen der Fassade oder Services können viele Controller-Endpunkte gleichzeitig betreffen.                                                                                    |
| **Unzureichende Fehler- und Edge-Case-Behandlung im UI**    | Fehlende oder inkonsistente Behandlung von Timeouts, Partial Results oder Null-Rückgaben führt zu schlechter UX.                                                                                    |
| **Testabdeckung für Fassade**                               | Hoher Aufwand für realistische Tests der Fassadenlogik (Mocks, Stubs) erhöht Risiko verdeckter Fehler.                                                                                              |
| **Inkonsistenter Cache bei horizontaler Skalierung**        | Durch pod-lokale Caches beim WeatherDataProvider sind Cache-Hits nicht garantiert; identische Anfragen können trotzdem beide eine API-Request auslösen, wenn zwei verschiedene Pods betroffen sind. |
| **Begrenzte Steuerbarkeit der Cache-Trefferquote**          | Ohne zentralen Cache oder Synchronisation lässt sich die Cache-Effizienz nur eingeschränkt vorhersagen oder optimieren.                                                                             |
---

## 12. Glossar

| Begriff                 | Bedeutung                                            |
|-------------------------|------------------------------------------------------|
| **RPC**                 | Remote Procedure Calls zwischen Services             |
| **REST-API**            | Schnittstelle zur Abfrage von Wetterdaten            |
| **Handler**             | Zentrale Koordinationskomponente des Systems         |
| **Aggregator**          | Service zur Ergebnisaggregation                      |
| **WeatherDataProvider** | Service zum Abruf externer Wetterdaten               |
| **ICC**                 | Informatik Compute Cloud (HAW) - Ausführungsumgebung |
| **ARC42**               | Standardisierte Architektur-Dokumentationsvorlage    |
| **FA**                  | Funktionale Anforderung                              |
| **NFA**                 | Nicht-funktionale Anforderung                        |
| **P95**                 | 95 %-Quantil (Performance-Metrik)                    |
| **TTL**                 | Time To Live (Cache-Gültigkeitsdauer)                |
