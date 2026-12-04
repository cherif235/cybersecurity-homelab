# Cybersecurity Home Lab

**VirtualBox · Kali Linux · Debian 12 · Python · Wazuh 4.14.10 · Linux · Detection Engineering**

J’ai construit un laboratoire virtualisé pour étudier une intrusion de bout en bout : reconnaissance d’un service HTTP, exploitation d’une injection de commandes, observation de ses effets, confinement, correction du code et détection d’une nouvelle tentative avec Wazuh.

Ce dépôt rassemble le code exécuté, les paramètres utiles du laboratoire, les résultats obtenus et les captures associées.

## Architecture

J’ai isolé les machines de test dans le réseau interne VirtualBox `CYBERLAB` (`192.168.77.0/24`). J’ai conservé une seconde interface NAT sur le serveur Wazuh et utilisé une redirection SSH vers l’hôte Ubuntu pour son administration.

```mermaid
flowchart LR
    subgraph LAB["CYBERLAB · réseau interne VirtualBox · 192.168.77.0/24"]
        K["Kali Linux<br/>192.168.77.10<br/>Tests HTTP / Nmap / curl"]
        D["Debian 12<br/>192.168.77.20<br/>Python HTTP :8080 + Wazuh Agent"]
        W["Wazuh Server<br/>192.168.77.30 · interface interne<br/>Manager / Indexer / Dashboard"]
        K -->|"HTTP :8080 — tests contrôlés"| D
        D -->|"Événements agent — FIM + JSON"| W
    end
    U["Hôte Ubuntu<br/>VirtualBox et administration"] -.->|"SSH 127.0.0.1:2222 → NAT Wazuh"| W
```

J’ai documenté les interfaces, les rôles et les flux dans [l’architecture détaillée](docs/infrastructure/architecture.md). Windows 10 et Windows Server 2022 font partie de mes VM disponibles, mais pas de cette étude de cas.

## Étude de cas : injection de commandes et détection

| Phase | Test réalisé | Résultat observé |
|---|---|---|
| Reconnaissance | Nmap et curl sur Debian | HTTP accessible sur `8080/tcp` |
| Exploitation | Injection du paramètre `host` dans une application Python vulnérable | Exécution sous `nobody` ; création d’un fichier témoin |
| Détection d’impact | Surveillance FIM de `/opt/cyberlab` | Alerte Wazuh **554**, niveau **5** |
| Confinement | Arrêt du service HTTP | Connexion au port 8080 refusée depuis Kali |
| Correction | Suppression de `shell=True` et validation de `host` | Requête légitime **200**, injection `localhost;id` rejetée **400** |
| Détection applicative | Journal JSON et règle Wazuh **100101** | Alerte de niveau **10** visible dans Threat Hunting |

J’ai conservé les deux versions de l’application afin de comparer le comportement vulnérable et le comportement corrigé. J’ai également sauvegardé ma règle locale Wazuh et les captures correspondant à chaque résultat.

**[Consulter l’étude de cas et ses preuves](docs/scenarios/attack-detection-response.md)**

## Contenu du dépôt

| Emplacement | Contenu |
|---|---|
| [`docs/scenarios/`](docs/scenarios/) | Méthode d’essai, observations et remédiation |
| [`docs/infrastructure/`](docs/infrastructure/) | Topologie et décisions d’architecture |
| [`scripts/python/`](scripts/python/) | Applications vulnérable et corrigée réellement testées |
| [`config/wazuh/`](config/wazuh/) | Règle locale de détection |
| [`evidence/selected/`](evidence/selected/) | Captures sélectionnées et contextualisées |

## Points techniques retenus

J’ai confirmé qu’exécuter un service sous `nobody` réduit l’impact d’une compromission, sans empêcher une injection de commandes. J’ai distingué la détection d’un **effet** (création de fichier surveillé) de la détection d’un **événement applicatif** (requête rejetée et journalisée).

J’ai utilisé une règle locale qui se déclenche sur la valeur JSON `command_injection_attempt`. Dans cette version, mon application produit cet événement pour toute valeur `host` rejetée : la qualification est donc plus large qu’une signature spécifique d’injection. J’ai pris cette caractéristique en compte dans l’analyse des faux positifs.

J’ai arrêté manuellement le service pour le confinement ; je n’ai pas mis en œuvre d’Active Response automatique dans ce scénario. La remédiation est portée par le code Python corrigé, et non par l’arrêt du service.

## Cadre des tests

J’ai exécuté ces essais uniquement sur des VM que j’administre, au sein du laboratoire `CYBERLAB`. Je ne publie ni clé privée, ni mot de passe, ni jeton, ni disque de VM, ni archives complètes de journaux.

**Auteur :** [cherif235](https://github.com/cherif235) · Master cybersécurité
