# Architecture et flux de mon laboratoire

J’ai utilisé VirtualBox sur Ubuntu comme plateforme de virtualisation et d’administration. J’ai placé Kali, Debian et l’interface interne de Wazuh sur le même réseau VirtualBox `CYBERLAB` (`192.168.77.0/24`).

| Système | Interface / adresse connue | Rôle |
|---|---|---|
| Kali Linux 2025.3 | `eth0` - `192.168.77.10/24` | Envoi des requêtes HTTP de test |
| Debian 12 | `192.168.77.20/24` | Application Python `8080/tcp`, agent Wazuh |
| Wazuh Server (Ubuntu 24.04) | `enp0s8` - `192.168.77.30/24` | Collecte, analyse, stockage et visualisation |
| Wazuh Server | `enp0s3` - `10.0.2.15/24` | Interface NAT VirtualBox |
| Ubuntu hôte | Redirection locale `127.0.0.1:2222` | Administration SSH du serveur Wazuh |

## Topologie technique

```mermaid
flowchart LR
    subgraph VLAN["Réseau interne VirtualBox · CYBERLAB · 192.168.77.0/24"]
        K["Kali<br/>192.168.77.10"]
        D["Debian<br/>192.168.77.20<br/>HTTP 8080 + agent"]
        W["Wazuh<br/>enp0s8 · 192.168.77.30"]
        K -->|"HTTP 8080"| D
        D -->|"FIM + journaux JSON (agent)"| W
    end
    H["Ubuntu hôte"] -.->|"SSH : 127.0.0.1:2222"| N["Interface NAT Wazuh<br/>enp0s3 · 10.0.2.15"]
    N --- W
```

## Flux contrôlés

J’ai envoyé les requêtes de reconnaissance, d’exploitation et de non-régression de Kali vers le service HTTP de Debian. J’ai collecté depuis Debian les événements FIM et le journal JSON applicatif avec l’agent Wazuh. J’ai consulté les alertes dans le Dashboard, accessible depuis l’hôte Ubuntu via ma configuration VirtualBox.

J’ai conservé Windows 10 et Windows Server 2022 en dehors de ce scénario, car mes tests documentés ici portent sur Linux et Wazuh.
