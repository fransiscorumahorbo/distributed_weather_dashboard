# ADR 0001 - Wahl der Programmiersprache und Kommunikationsarchitektur

**Datum:** 2025-10-18  

## Kontext
Für das Projekt *Distributed Weather Dashboard* soll ein verteiltes System entwickelt werden, 
das aus mehreren kooperierenden Services besteht. Diese müssen über definierte Schnittstellen 
kommunizieren. Zur Auswahl standen zwei Programmiersprachen (Python, Java) mit denen wir Erfahrung haben
und mehrere Kommunikationsmodelle (REST, gRPC, RMI).

## Entscheidung
Wir entscheiden uns für **Python 3.12** als Implementierungssprache und **gRPC** als 
Kommunikationsframework.

## Begründung
- Python bietet eine einfache, schnelle Entwicklungsumgebung mit sehr guter gRPC-Unterstützung.  
- gRPC ermöglicht typisierte, effiziente Kommunikation zwischen verteilten Komponenten.  
- Gute Integration mit Docker.  

## Alternativen
- **Java + RMI:** robuster, aber aufwendiger in der Implementierung und weniger modern.  
- **HTTP/REST intern:** einfacher, aber zu langsam und weniger typisiert.
  - REST arbeitet textbasiert(JSON), dadurch höherer Overhead und weniger performant.
  - gRPC arbeitet binär(Protobuf), dadurch schneller und effizienter.

## Konsequenzen
**Positiv:**  
- Schnelle Entwicklung, klare Schnittstellen, weniger Overhead.  

**Negativ:**  
- Python-Performance begrenzt (nicht optimal für rechenintensive Aufgaben).  