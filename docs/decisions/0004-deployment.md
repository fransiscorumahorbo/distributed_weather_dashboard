# ADR-0004 - Containerisierung & Deployment (Kubernetes auf ICC)

Datum: 2025-10-24

## Kontext

Das System besteht aus mehreren unabhängigen Services.
Diese müssen verteilt lauffähig, skalierbar und reproduzierbar deploybar sein.

## Entscheidung
- Alle Services werden über ein Docker-Image containerisiert.
- Deployment erfolgt auf der Informatik Compute Cloud (ICC) über Kubernetes (vorgegeben).
- Kubernetes kann das Load Balancing der WDP-Instanzen übernehmen.
- Aus Einfachheit wird jeder Pod den gesamten Code enthalten, es läuft aber nur der jeweilige Service.

## Begründung
- Containerisierung gewährleistet reproduzierbare Laufzeitumgebungen.
- Kubernetes ermöglicht automatische Skalierung, Lastverteilung und Fehlertoleranz.
- ICC bietet bereits Kubernetes-fähige Infrastruktur, was den Deploy-Overhead reduziert.

## Alternativen
- Deployment auf VMs ohne Container: unflexibel und fehleranfällig.
- Manuelles Starten via SSH: nicht reproduzierbar.

## Konsequenzen
- Es müssen Dockerfiles und Kubernetes-YAMLs gepflegt werden.
- Kenntnisse in Kubernetes-Deployment, Pods, Services und Load Balancing erforderlich.
