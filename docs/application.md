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

- Teamgröße: 2 Teilnehmer  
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

| Ziel und Anforderung                          | Architektonischer Ansatz                                     | Details                                                        |
|-----------------------------------------------|--------------------------------------------------------------|----------------------------------------------------------------|
| Web-App mit GUI                               | MVC als Architekturmuster                                    | GUI (View), Handler (Controller), Fetcher & Aggregator (Model) |
| Datenbeschaffung von mehreren Wetterquellen   | Adapter Pattern                                              |                                                                |
| GUI-Anzeige des lokalen Tagesverlaufs (FA-02) | Nutzung von timezonefinder (Python-Bib) für lokale Zeitzone  |                                                                |
| Asynchrone Kommunikation                      | Callback Pattern                                             |                                                                |
| Reduzierung der API-Last (FA-05, NFA-05)      | Caching Pattern (TTL Cache)                                  |                                                                |
| Erhöhung der Resilienz (NFA-03)               | Circuit Breaker Pattern                                      |                                                                |
| Minimierung der Antwortzeit (NFA-01)          | Asynchrone Kommunikation via RPC                             |                                                                |
| Skalierbarkeit (NFA-04)                       | Horizontale Skalierung der Fetcher-Services via Kubernetes   |                                                                |

---

### 4.2 Supporting Patterns
| Muster                          | Beschreibung                                                                                    |
|---------------------------------|-------------------------------------------------------------------------------------------------|
| **Adapter Pattern**             | Fetcher implementiert einen Adapter für jede spezifische Wetter-API.                            |
| **Circuit Breaker Pattern**     | Erhöht Resilienz: Retry & Backoff, Verhindern von Überlastung externer APIs (NFA-03).           |
| **Caching Pattern (TTL Cache)** | Reduziert API-Last, erhöht Antwortzeiten, erfüllt NFA-05 (≥70 % Cache-Hit-Rate).                |
| **Callback Pattern**            | Asynchrone Kommunikation zwischen Komponenten                                                   |
| **Facade Pattern**              | Vereinfachte Schnittstelle für den RequestHandler zur Kommunikation mit den Fetcher-Komponenten |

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

## 8. Querschnittliche Konzepte

### 8.1 MVC-Architektur

Die Application folgt einem **MVC-Architekturmuster**:   

- **Model**  
  Beinhaltet die fachliche Logik zur Beschaffung und Aggregation der Wetterdaten und kapselt dabei den Zugriff auf externe Wetter-APIs.
- **View**  
  Stellt als Web-GUI die Benutzeroberfläche bereit, über die Städte gesucht und aggregierte Wetterdaten visualisiert werden.
- **Controller**  
  Der RequestHandler nimmt HTTP-Requests der View entgegen, validiert Eingaben, reichert sie (z. B. um Zeit- und Geodaten) an und koordiniert die Aufrufe an Model-Komponenten.

Durch die Trennung von Model, View und Controller wird eine klare Verantwortlichkeitszuordnung und eine saubere Erweiterbarkeit der Anwendung erreicht.

---

### 8.2 Adapter-Konzept

Die Anbindung externer Wetter-APIs erfolgt über ein **Adapter-Muster** im Model:  

- Für jede externe Wetterquelle (z. B. Bright Sky, OpenMeteo, WeatherAPI) existiert ein spezifischer **Adapter**.
- Die Adapter übersetzen interne Requests in API-spezifische HTTP-Aufrufe (URL, Parameter, Authentifizierung) und wandeln Responses in ein **einheitliches internes Wetterdatenformat** um.
- Technische Details wie Protokolle, Response-Strukturen und Fehlercodes werden hinter der Adapter-Schnittstelle verborgen.

Dadurch bleibt die fachliche Logik der Application stabil, auch wenn sich einzelne externe Schnittstellen ändern oder neue Provider hinzugefügt werden.

---

### 8.3 Fassaden-Konzept

Zur Entkopplung von Controller (RequestHandler) und den Model-Komponenten für Datenbeschaffung wird eine **Fassade** eingesetzt:    

- Die **WDPFassade** bildet eine vereinfachte, fachliche Schnittstelle für den RequestHandler.
- Intern verteilt die Fassade Anfragen WeatherDataProvider-Instanzen.
- Der Controller muss weder die Details der Verteilung noch der Fehlerbehandlung kennen, sondern arbeitet nur mit einem konsistenten Ergebnisobjekt. 

Die Fassade reduziert Kopplung, versteckt technische Komplexität und ermöglicht eine spätere Anpassung oder Skalierung der Datenbeschaffung, ohne die Controller-Logik zu verändern.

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

### Fachliche Risiken

| **Risiko**                                            | **Beschreibung**                                                                                                       |
|-------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------|
| **Qualität und Konsistenz der aggregierten Wetterdaten** | Unterschiedliche Datenmodelle der Provider (Zeitzonen, Einheiten, Auflösungen) können zu widersprüchlichen Ergebnissen führen. |
| **Fehlerhafte fachliche Aggregationslogik**           | Falsch implementierte Aggregationsregeln (z. B. Mittelwerte, Priorisierung von Quellen) verfälschen die angezeigten Werte.    |
| **Abhängigkeit von externen Wetter-APIs**             | Fachliche Funktionen der Applikation hängen direkt von Verfügbarkeit und Datenqualität externer Provider ab.                  |

### Technische Risiken

| **Risiko**                                            | **Beschreibung**                                                                                                      |
|-------------------------------------------------------|-----------------------------------------------------------------------------------------------------------------------|
| **Komplexität im Model (Business-Logik + Integration)** | Kombination aus Aggregation, Caching, Circuit-Breaker-Handling und Adaptern im Model erschwert Wartung und Tests.     |
| **Starke Abhängigkeit der Controller von Fassade/Services** | Änderungen an Schnittstellen der Fassade oder Services können viele Controller-Endpunkte gleichzeitig betreffen.      |
| **Unzureichende Fehler- und Edge-Case-Behandlung im UI**   | Fehlende oder inkonsistente Behandlung von Timeouts, Partial Results oder Null-Rückgaben führt zu schlechter UX.      |
| **Testabdeckung für Adapter und Fassade**             | Hoher Aufwand für realistische Tests der Adapter- und Fassadenlogik (Mocks, Stubs) erhöht Risiko verdeckter Fehler.   |

---

## 12. Glossar

| Begriff         | Bedeutung                                            |
|-----------------|------------------------------------------------------|
| **RPC**         | Remote Procedure Calls zwischen Services             |
| **REST-API**    | Schnittstelle zur Abfrage von Wetterdaten            |
| **Handler**     | Zentrale Koordinationskomponente des Systems         |
| **Aggregator**  | Service zur Ergebnisaggregation                      |
| **Fetcher**     | Service zum Abruf externer Wetterdaten               |
| **ICC**         | Informatik Compute Cloud (HAW) - Ausführungsumgebung |
| **ARC42**       | Standardisierte Architektur-Dokumentationsvorlage    |
| **FA**          | Funktionale Anforderung                              |
| **NFA**         | Nicht-funktionale Anforderung                        |
| **P95**         | 95 %-Quantil (Performance-Metrik)                    |
| **TTL**         | Time To Live (Cache-Gültigkeitsdauer)                |
