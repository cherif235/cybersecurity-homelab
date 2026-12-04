# Architecture technique — CYBERLAB

J’ai utilisé Ubuntu comme hôte VirtualBox et trois VM pour ce scénario. Les échanges d’attaque et de collecte empruntent un **réseau interne** VirtualBox nommé `CYBERLAB` : `192.168.77.0/24`.

## Topologie

```mermaid
flowchart TB
    subgraph LAB["CYBERLAB — réseau interne — 192.168.77.0/24"]
        direction LR
        K["Kali Linux<br/>192.168.77.10"]
        D["Debian 12<br/>192.168.77.20"]
        W["Wazuh Server<br/>192.168.77.30"]
        K -->|"HTTP TCP/8080"| D
        D -->|"Agent : FIM + JSON"| W
    end
    H["Ubuntu hôte"] -.->|"SSH 127.0.0.1:2222"| N["NAT Wazuh<br/>10.0.2.15"]
    N --- W
```

## Interfaces confirmées

| Machine | Interface / adresse | Usage documenté |
|---|---|---|
| Kali Linux 2025.3 | `eth0` — `192.168.77.10/24` | Envoi des requêtes HTTP de test |
| Debian 12 | `192.168.77.20/24` | Application Python et agent Wazuh |
| Wazuh Server, Ubuntu 24.04 | `enp0s8` — `192.168.77.30/24` | Communication dans le réseau interne |
| Wazuh Server, Ubuntu 24.04 | `enp0s3` — `10.0.2.15/24` | Administration via NAT VirtualBox |
| Ubuntu hôte | `127.0.0.1:2222` | Port local redirigé vers SSH sur Wazuh |

## Flux exploités durant le scénario

| Origine → destination | Protocole | But |
|---|---|---|
| Kali → Debian | HTTP, TCP/8080 | Vérifier le service, déclencher l’injection puis tester le correctif |
| Agent Debian → Wazuh Manager | Collecte Wazuh | Transmettre les modifications FIM et le journal JSON applicatif |
| Ubuntu hôte → Wazuh (NAT) | SSH, port local 2222 | Administrer le serveur et récupérer la configuration de la règle |

Les alertes FIM et applicatives ont été visualisées dans Wazuh Dashboard. J’ai conservé leurs captures dans [le rapport de test](../scenarios/attack-detection-response.md).

J’ai exclu Windows 10 et Windows Server 2022 du schéma de cette étude, car aucune action du scénario n’a été exécutée sur ces VM.
