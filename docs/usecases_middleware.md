# 1.4.1 Use Cases

---

## Use Case 1: Kommunikation zwischen internen Knoten

**Akteur:** Knoten des verteilten Systems  
**Ziel:** Der Knoten möchte asynchron mit anderen Knoten des verteilten Systems kommunizieren.  
**Auslöser:** Der Knoten ruft eine Funktion eines anderen Knotens auf.  

### Vorbedingungen
- Die Knoten des verteilten Systems sind über ein Netzwerk verbunden.

### Nachbedingungen
- Die Funktion des Empfänger-Knotens wird ausgeführt.

### Erfolgsszenario
1. Der Knoten ruft asynchron eine entfernte Funktion eines anderen Knotens auf.
2. Der Empfänger-Knoten erhält den Funktionsaufruf und führt die Funktion aus.

### Abgedeckte User Stories
US-01

---

## Use Case 2: Kommunikation mit externen APIs

**Akteur:** Knoten des verteilten Systems
**Ziel:** Der Knoten möchte mit einer externen API kommunizieren.
**Auslöser:** Der Knoten sendet eine Anfrage an die externe API.

### Vorbedingungen
- Der Knoten hat Netzwerkzugang zur externen API.
- Der Knoten verfügt über die notwendigen Authentifizierungsinformationen (z.B. API-Schlüssel).

### Nachbedingungen
- Der Knoten erhält eine Antwort von der externen API.

### Erfolgsszenario
1. Der Knoten sendet eine Anfrage an die externe API.
2. Die externe API verarbeitet die Anfrage und sendet eine Antwort zurück.

### Abgedeckte User Stories
US-02

---

## Use Case 3: Kommunikation mit dem Nutzer

**Akteur:** Knoten des verteilten Systems, Nutzer des Systems
**Ziel:** Der Knoten möchte mit dem Nutzer kommunizieren.
**Auslöser:** Der Nutzer sendet eine Anfrage an das System oder der Knoten sendet eine Antwort an den Nutzer.

### Vorbedingungen
- Der Nutzer hat Zugriff auf das System über eine Benutzeroberfläche.
- Der Nutzer hat Internetzugang.

### Nachbedingungen
- Der Nutzer erhält eine Antwort vom System.
- Der Knoten verarbeitet die Anfrage des Nutzers.

### Erfolgsszenario
1. Der Nutzer sendet eine Anfrage an das System über die Benutzeroberfläche.
2. Der Knoten empfängt die Anfrage und verarbeitet sie.
3. Der Knoten sendet eine Antwort zurück an den Nutzer.

### Abgedeckte User Stories
US-03