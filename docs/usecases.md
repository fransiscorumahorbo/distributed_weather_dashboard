# 1.4.1 Use Cases

---

### Use Case 1: Wetterdaten am aktuellen Standort anzeigen
**Akteur:** Nutzer  
**Ziel:** Der Nutzer möchte automatisch die Wetterdaten seines aktuellen Standorts sehen.  
**Auslöser:** Der Nutzer öffnet das Dashboard.  
**Vorbedingungen:**  
- Der Nutzer hat der Standorterkennung (z. B. Browser-Geolokation) zugestimmt.  
- Eine Internetverbindung besteht.  
**Nachbedingungen:**  
- Das Dashboard zeigt aktuelle Wetterdaten für den erkannten Standort an.  

**Erfolgsszenario:**  
1. Der Nutzer öffnet das *Distributed Weather Dashboard*.  
2. Das System fragt die Standortdaten des Nutzers über die Browser-API ab.  
3. Das System ermittelt die zugehörige Stadt basierend auf den Geokoordinaten.  
4. Das System ruft die aktuellen Wetterdaten dieser Stadt über die externe REST-API ab.  
5. Das System zeigt die Daten (Temperatur, Luftfeuchtigkeit, Niederschlag etc.) im Dashboard an.  

**Abgedeckte User Stories:** US-01, US-04, US-06  

![Use Case-01](diagrams/UC-01.png)

---

### Use Case 2: Wetterdaten einer Stadt suchen und anzeigen
**Akteur:** Nutzer  
**Ziel:** Der Nutzer möchte Wetterdaten für eine ausgewählte Stadt abrufen.  
**Auslöser:** Der Nutzer gibt eine Stadt im Suchfeld des Dashboards ein.  
**Vorbedingungen:**  
- Die Anwendung ist geöffnet und mit dem Internet verbunden.  
- Die externe Wetter-API ist erreichbar.  
**Nachbedingungen:**  
- Das Dashboard zeigt die aktuellen Wetterdaten der ausgewählten Stadt an.  

**Erfolgsszenario:**  
1. Der Nutzer gibt den Namen einer Stadt in das Suchfeld ein.  
2. Das System sendet die Suchanfrage an den zentralen Aggregator-Service.  
3. Der Aggregator-Service ruft über den Fetcher-Service die Wetterdaten von der externen API ab.  
4. Die Daten werden analysiert und an das Frontend übermittelt.  
5. Das Dashboard zeigt die aktuellen Werte (Temperatur, Wind, Luftfeuchtigkeit etc.) an.  

**Abgedeckte User Stories:** US-02, US-04, US-06  

---

### Use Case 3: Tages- und Verlaufsdaten anzeigen
**Akteur:** Nutzer  
**Ziel:** Der Nutzer möchte die Wetterdaten über den Tag und die letzten Stunden betrachten.  
**Auslöser:** Der Nutzer öffnet das Dashboard oder hat nach einer Stadt gesucht (Use Case 1/2).  
**Vorbedingungen:**  
- Das System hat aktuelle und historische Wetterdaten im Cache oder aus der API verfügbar.  
**Nachbedingungen:**  
- Das Dashboard zeigt die zeitliche Entwicklung der Messwerte als Diagramm oder Liste an.  

**Erfolgsszenario:**  
1. Der Nutzer öffnet das *Distributed Weather Dashboard* oder sucht nach einer Stadt.  
2. Das System ermittelt den relevanten Zeitraum (z. B. letzte 6 Stunden oder aktueller Tag).  
3. Das System ruft die entsprechenden Daten aus Cache oder API ab.  
4. Die Analyzer-Services berechnen Durchschnittswerte.  
5. Das Dashboard zeigt den Verlauf als Diagramm (Temperatur, Niederschlag, Luftfeuchtigkeit).  

**Abgedeckte User Stories:** US-03, US-05, US-06  

---

### Use Case 4: Neue Wetterdatenquellen hinzufügen
**Akteur:** Entwickler  
**Ziel:** Der Entwickler möchte eine neue Datenquelle (API) hinzufügen oder eine bestehende austauschen.  
**Auslöser:** Eine neue Datenquelle soll integriert oder eine alte ersetzt werden.  
**Vorbedingungen:**   
- Die neue API stellt eine kompatible REST-Schnittstelle bereit.  
**Nachbedingungen:**  
- Das System kann Daten aus der neuen Quellen abrufen.  

**Erfolgsszenario:**  
1. Der Entwickler fügt die neue API-URL und Zugangsdaten in die Konfiguration ein.  
2. Das System prüft die Erreichbarkeit und Authentifizierung der neuen Quelle.  
3. Der Fetcher-Service ruft Daten von der neuen Quelle ab.  
4. Der Analyzer-Service verarbeitet die Daten im bestehenden Analyse-Workflow.  
5. Das System aktualisiert das Dashboard mit Daten aus der neuen Quelle.  

**Abgedeckte User Stories:** US-07  

---

### Use Case 5: Testdaten einspeisen und Datenverarbeitung prüfen
**Akteur:** Entwickler  
**Ziel:** Der Entwickler möchte die Systemlogik mit Testdaten überprüfen, ohne auf externe APIs angewiesen zu sein.  
**Auslöser:** Der Entwickler startet den Testmodus oder ein Testskript.  
**Vorbedingungen:**  
- Lokale Entwicklungsumgebung ist eingerichtet.  
- Testdaten im passenden Format liegen vor.  
**Nachbedingungen:**  
- Die Testdaten werden verarbeitet, analysiert und im Dashboard angezeigt.  

**Erfolgsszenario:**  
1. Der Entwickler startet das System im Testmodus.  
2. Das System lädt Testdaten aus einer lokalen Datei oder einem Mock-Service.  
3. Analyzer-Services verarbeiten die Daten und erzeugen Ergebnisse.  
4. Der Aggregator-Service sammelt die Ergebnisse.  
5. Das Dashboard zeigt die Testdaten an, als wären es reale Werte.  

**Abgedeckte User Stories:** US-08