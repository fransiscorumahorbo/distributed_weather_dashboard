# Architektur-Dokumentation – Distributed Weather Dashboard
*(nach ARC42, Version 2024)*

---

## 1. Einführung und Ziele

### 1.1 Aufgabenstellung

Das Projekt **Distributed Weather Dashboard** dient der Entwicklung eines verteilten Systems zur Sammlung, Analyse und Aggregation von Wetterdaten.  
Ziel ist es, anhand eines realistischen Anwendungsfalls die Prinzipien verteilter Systeme praktisch umzusetzen - insbesondere **Kommunikation über RPC**, **Lastverteilung** (Load Sharing), **Orchestrierung mehrerer Services** und **Integration einer externen REST-API**.

Das System ruft Wetterdaten von einer externen Datenquelle ab, verarbeitet diese in mehreren unabhängigen Analyseknoten und stellt aggregierte Ergebnisse über eine leichtgewichtige Weboberfläche zur Verfügung.

Somit dient das Projekt als praxisnahes Beispiel für verteilte Softwarearchitekturen mit klarer Trennung von Aufgaben, modularer Kommunikation und Fokus auf Skalierbarkeit und Transparenz.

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

| Rolle                          | Ziel / Interesse                                                              |
|--------------------------------|-------------------------------------------------------------------------------|
| **Projektteam**                | Umsetzung eines funktionierenden verteilten Systems                           |
| **Betreuer**                   | Nachvollziehbare technische Umsetzung nach den Grundsätzen verteilter Systeme |
| **Nutzer / Tester**            | Zugriff auf Wetteranalysen über eine einfache Schnittstelle                   |
| **Entwicklungsumgebung (ICC)** | Bereitstellung verteilter Laufzeitumgebung zur Demonstration von Skalierung   |
| **Externe API Provider**       | Einhaltung API-Nutzungsbedingungen                                            |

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

| ID       | Entscheidung                                     | Link                                            |
|----------|--------------------------------------------------|-------------------------------------------------|
| ADR-0001 | Wahl der Sprache & Kommunikation (Python + gRPC) | [ADR-0001](./decisions/0001-use-python-grpc.md) |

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
| **Skalierbarkeit / Effizienz**   | NFA-05 (Horizontal Scaling)                                        | Steigende Last kann nicht bewältigt werden; Ressourcen werden ineffizient genutzt.              | Hoch            |
| **Wartbarkeit / Monitoring**     | NFA-08 (Beobachtbarkeit)                                           | Fehler lassen sich schwer nachverfolgen; längere Ausfallzeiten und höhere Wartungskosten.       | Mittel bis hoch |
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
