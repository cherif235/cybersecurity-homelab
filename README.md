# CYBERLAB — Laboratoire cybersécurité

**Kali Linux · Debian 12 · Python · VirtualBox · Wazuh 4.14.10**

J’ai conçu un laboratoire isolé pour reproduire une injection de commandes HTTP, en examiner l’impact sur Linux, puis vérifier sa détection et sa correction. Le scénario documenté a été réalisé le **4 décembre 2026** sur les machines virtuelles du réseau `CYBERLAB`.

## Résultats obtenus

| Étape | Observation | Preuve |
|---|---|---|
| Exploitation (CWE-78) | Exécution d’une commande via le paramètre HTTP `host`, sous le compte `nobody` | [Requête depuis Kali](docs/scenarios/attack-detection-response.md#2-exploitation-contrôlée) |
| Surveillance de fichiers | Création du fichier témoin détectée par Wazuh, **règle 554**, niveau **5** | [Événement FIM](docs/scenarios/attack-detection-response.md#3-détection-fim) |
| Confinement | Arrêt manuel du service ; connexion au port `8080` refusée depuis Kali | [Vérification](docs/scenarios/attack-detection-response.md#4-confinement-manuel) |
| Correction applicative | Résolution normale : **HTTP 200** ; tentative `localhost;id` : **HTTP 400** | [Tests comparatifs](docs/scenarios/attack-detection-response.md#5-correction-et-test-de-non-régression) |
| Détection d’une tentative rejetée | Alerte Wazuh personnalisée **100101**, niveau **10**, avec IP source et valeur du paramètre | [Détails de l’alerte](docs/scenarios/attack-detection-response.md#6-détection-de-la-tentative-rejetée) |

**[Lire l’étude de cas complète, avec les captures et l’analyse](docs/scenarios/attack-detection-response.md)**

## Infrastructure utilisée

| Machine | Adresse sur `CYBERLAB` | Fonction |
|---|---|---|
| Kali Linux | `192.168.77.10` | Reconnaissance et requêtes de test |
| Debian 12 | `192.168.77.20` | Service Python HTTP sur `8080/tcp`, agent Wazuh |
| Wazuh Server | `192.168.77.30` | Manager, indexation et visualisation des événements |

J’ai isolé le trafic de test dans un réseau interne VirtualBox (`192.168.77.0/24`). Le serveur Wazuh dispose également d’une interface NAT et d’une redirection SSH depuis mon hôte Ubuntu ; ces accès d’administration sont distincts du flux d’attaque.

**[Voir la topologie réseau, les interfaces et les flux](docs/infrastructure/architecture.md)**

## Chaîne de détection

`Kali → requête HTTP → Debian → agent Wazuh (FIM / JSON) → Manager → alerte dans le Dashboard`

La première alerte (**554**) correspond à une **conséquence** de l’exploitation : la création d’un fichier. La seconde (**100101**) provient du **journal applicatif** d’une requête rejetée après correction. J’ai validé les deux dans Wazuh et conservé les captures correspondantes dans le rapport.

![Détails de l'alerte Wazuh 100101](evidence/selected/09-custom-rule-details.png)

*Événement de détection applicative — agent `debian12`, IP source `192.168.77.10`, règle `100101`, niveau `10`.*

## Organisation du dépôt

| Chemin | Contenu |
|---|---|
| [`docs/scenarios/attack-detection-response.md`](docs/scenarios/attack-detection-response.md) | Méthodologie, résultats, analyse, remédiation et preuves |
| [`docs/infrastructure/architecture.md`](docs/infrastructure/architecture.md) | Interfaces réseau, topologie et flux |
| [`scripts/python/`](scripts/python/) | Versions vulnérable et corrigée de l’application |
| [`config/wazuh/local_rules.xml`](config/wazuh/local_rules.xml) | Règle de détection locale `100101` |
| [`evidence/selected/`](evidence/selected/) | Six captures contextualisées dans le rapport |

## Enseignements techniques

La séparation des arguments dans `subprocess.run(..., shell=False)` supprime l’interprétation du paramètre par le shell. J’ai complété cette correction par une validation de `host` et contrôlé le maintien du service sur une requête légitime.

J’ai aussi différencié **confinement manuel** et **remédiation** : arrêter le service interrompt temporairement l’exploitation, tandis que le correctif élimine la cause de la vulnérabilité testée. Je n’ai pas mis en place d’Active Response automatique dans ce scénario.

**Limite de détection :** l’application journalise sous `command_injection_attempt` toute valeur `host` invalide. La règle `100101` détecte donc actuellement les rejets applicatifs, qui incluent la tentative testée, mais peuvent aussi inclure des entrées invalides non malveillantes. Cette limite doit être prise en compte lors de l’interprétation des alertes.

## Périmètre

J’ai réalisé les essais sur mes propres machines virtuelles. Windows 10 et Windows Server 2022 figurent parmi les VM disponibles dans mon environnement, mais **ne font pas partie de cette étude de cas**. Aucun mot de passe, clé privée, disque de VM ou journal brut complet n’est inclus dans le dépôt.

— [Mon profil GitHub](https://github.com/cherif235)
