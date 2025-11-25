# 1.4.1 Use Cases

---

## Use Case 1: Tages- und Verlaufsdaten anzeigen

**Akteur:** Nutzer  
**Ziel:** Der Nutzer möchte die Wetterentwicklung für die ausgewählte Stadt über den Tagesverlauf sehen.  
**Auslöser:** Der Nutzer wählt eine Stadt über die Vorschlagsliste aus und sendet die Anfrage ab.  

### Vorbedingungen
- Das System verfügt über den Zugang zu externen Wetter-APIs (inkl. API-Keys).
- Die Anwendung ist geöffnet und der Nutzer hat Zugriff auf das Internet.
- Der Nutzer hat eine Stadt ausgewählt.

### Nachbedingungen
- Das Dashboard zeigt die Wetterwerte für alle 24 Stunden des lokalen Tages an.

### Erfolgsszenario
1. Der Nutzer gibt eine Stadt in das Suchfeld ein.
2. Das System schlägt auswählbare Städte vor.
3. Der Nutzer wählt eine Stadt aus und sendet die Anfrage ab.
4. Das System bestimmt die lokale Zeitzone der angefragten Stadt.
5. Das System ruft die Tages-Wetterdaten von drei externen Wetterquellen ab.
6. Das System aggregiert die stündlichen Daten für Temperatur, Niederschlag und Luftfeuchtigkeit.
7. Das Dashboard zeigt eine Tabelle von 00:00 bis 23:00 Uhr mit den aggregierten Messwerten an.

### Erweiterungsfälle
- **UC1-E1: Zeitzone kann nicht bestimmt werden**
  - 4a. Das System nutzt UTC als Fallback.
  - 4b. Das Dashboard gibt den Hinweis: „Local time unavailable - showing UTC values“.

- **UC1-E2: Nutzer wählt ungültige oder nicht gefundene Stadt**
  - 2a. Absende-Button ist ausgegraut.
  - 2b. Nutzer muss eine Stadt aus den Vorschlägen wählen.

- **UC1-E3: Teil-Ausfall externer Wetterquellen**
  - 7a. System zeigt die verfügbaren Daten an.
  - 7b. Zusatzhinweis: „Partial result“.

### Abgedeckte User Stories
US-01, US-02, US-03, US-04

---

## Use Case 2: Zeitformat umschalten

**Akteur:** Nutzer  
**Ziel:** Der Nutzer möchte das Zeitformat der Wettertabelle zwischen 24-Stunden-Anzeige und AM/PM-Anzeige wechseln.  
**Auslöser:** Der Nutzer klickt auf den Format-Umschalter im Dashboard.

### Vorbedingungen
- Das Dashboard zeigt bereits Wetterdaten einer ausgewählten Stadt (Use Case 1).
- Die Tabelle enthält stündliche Werte für einen lokalen Tag.

### Nachbedingungen
- Die Tabelle wird im gewünschten Zeitformat (24h oder AM/PM) angezeigt.
- Alle Spaltenüberschriften und Zeitangaben sind konsistent umformatiert.

### Erfolgsszenario
1. Der Nutzer befindet sich auf der Ergebnissseite der Wetterabfrage.
2. Der Nutzer erkennt den Format-Umschalter (AM/PM <-> 24h).
3. Der Nutzer klickt auf den Umschalter.
4. Das System wandelt alle Zeitspalten in das alternative Format um.
5. Das Dashboard aktualisiert die Tabelle und zeigt die Werte im gewählten Format an.
6. Der Nutzer kann jederzeit wieder zurück zum ursprünglichen Format wechseln.

### Abgedeckte User Stories
US-05 