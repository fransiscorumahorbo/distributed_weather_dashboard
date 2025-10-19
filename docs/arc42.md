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

| Ziel | Beschreibung |
|------|---------------|
| **Wartbarkeit** | Klare modulare Struktur und lose Kopplung zwischen den Services |
| **Transparenz** | Nachvollziehbare Datenflüsse und Logging der Kommunikation |
| **Skalierbarkeit** | Möglichkeit, Analyzer-Services dynamisch zu erweitern |
| **Nachvollziehbarkeit** | Dokumentation aller Designentscheidungen im Repository |
| **Zuverlässigkeit** | Stabile Kommunikation trotz verteiltem Aufbau |

---

### 1.3 Stakeholder

| Rolle                          | Ziel / Interesse |
|--------------------------------|-------------------|
| **Projektteam**                | Umsetzung eines funktionierenden verteilten Systems |
| **Betreuer**                   | Nachvollziehbare technische Umsetzung nach den Grundsätzen verteilter Systeme |
| **Nutzer / Tester**            | Zugriff auf Wetteranalysen über eine einfache Schnittstelle |
| **Entwicklungsumgebung (ICC)** | Bereitstellung verteilter Laufzeitumgebung zur Demonstration von Skalierung |
| **Externe API Provider**       | Einhaltung API-Nutzungsbedingungen |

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

| ID | Entscheidung | Link |
|----|---------------|------|
| ADR-0001 | Wahl der Sprache & Kommunikation (Python + gRPC) | [ADR-0001](./decisions/0001-use-python-grpc.md) |

---

## 10. Qualitätsanforderungen

---

## 11. Risiken und technische Schulden

---

## 12. Glossar