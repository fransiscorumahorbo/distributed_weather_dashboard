# ADR 0001 - Wahl der Programmiersprache

**Datum:** 2025-10-18  

## Kontext
Für das Projekt *Distributed Weather Dashboard* soll ein verteiltes System entwickelt werden, 
das aus mehreren kooperierenden Services besteht. Diese müssen über definierte Schnittstellen 
kommunizieren. Zur Auswahl standen zwei Programmiersprachen (Python, Java) mit denen wir Erfahrung haben.

## Entscheidung
Wir entscheiden uns für **Python 3.12** als Implementierungssprache.

## Begründung
- Python bietet eine einfache, schnelle Entwicklungsumgebung mit vertraulichen Frameworks wie Flask.   
- Gute Integration mit Docker.  

## Alternativen
- **Java:** robuster, aber aufwendiger in der Implementierung und weniger modern.  


## Konsequenzen
**Positiv:**  
- Schnelle Entwicklung, klare Schnittstellen, weniger Overhead.  

**Negativ:**  
- Python-Performance begrenzt (nicht optimal für rechenintensive Aufgaben).  