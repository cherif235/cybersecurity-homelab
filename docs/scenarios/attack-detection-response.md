# Injection de commandes HTTP : exploitation, détection et remédiation

## Périmètre et objectif

J’ai réalisé ce scénario dans mon réseau interne VirtualBox `CYBERLAB` (`192.168.77.0/24`). J’ai utilisé Kali (`192.168.77.10`) pour les requêtes de test, Debian 12 (`192.168.77.20`) pour l’application Python et Wazuh (`192.168.77.30`) pour la supervision.

J’ai cherché à démontrer l’effet d’une injection de commandes **CWE-78**, à vérifier deux sources de télémétrie distinctes et à rejouer la tentative après correction.

## 1. Reconnaissance et analyse du code

J’ai identifié le service HTTP de Debian sur `8080/tcp` avec Nmap et curl. J’ai retrouvé dans l’application d’origine la construction suivante :

```python
subprocess.run("getent hosts " + host, shell=True, capture_output=True, timeout=3)
```

J’ai constaté que le paramètre `host`, fourni par le client HTTP, était concaténé à une chaîne exécutée par un shell. Cette conception permettait d’injecter un séparateur de commandes.

## 2. Exploitation contrôlée

J’ai envoyé `host=localhost;id` depuis Kali et obtenu l’identité du processus : `uid=65534(nobody)`. J’ai ensuite fait créer le fichier témoin `/opt/cyberlab/attack-test/intrusion-proof.txt`, dont le propriétaire était `nobody:nogroup`.

![Exploitation depuis Kali : commande exécutée sous nobody](../../evidence/selected/02-rce-kali.png)

*Requête HTTP et création du fichier témoin — Kali Linux.*

J’ai exécuté le service web sous `nobody` et restreint l’écriture au répertoire de test. Je n’ai pas obtenu de privilèges `root` lors de cette exploitation.

## 3. Détection FIM

J’ai configuré la surveillance en temps réel du répertoire `/opt/cyberlab` dans l’agent Wazuh sur Debian. J’ai identifié dans Wazuh une alerte **554**, niveau **5**, correspondant à la création du fichier témoin.

![Détails de l’alerte FIM sur Debian](../../evidence/selected/03-fim-details.png)

*Wazuh : fichier ajouté, règle 554, niveau 5.*

J’ai ainsi relié une action déclenchée depuis Kali à une modification de fichier observée sur Debian. L’alerte FIM indique la création du fichier ; elle ne décrit pas, à elle seule, la requête HTTP à l’origine de cette modification.

## 4. Confinement manuel

J’ai arrêté le processus HTTP vulnérable sur Debian, puis vérifié depuis Kali que le port `8080` ne répondait plus (`curl: (7) Failed to connect`).

![Vérification du confinement depuis Kali](../../evidence/selected/04-containment.png)

*Connexion au port 8080 refusée après l’arrêt du service.*

J’ai utilisé cette interruption comme mesure de confinement dans mon laboratoire. L’arrêt empêchait temporairement les requêtes, sans corriger la cause logicielle de l’injection.

## 5. Correction et test de non-régression

J’ai sauvegardé le script initial et comparé son empreinte SHA-256 avec la copie conservée. J’ai ensuite développé une version qui valide `host` et passe des arguments séparés à `subprocess.run` :

```python
subprocess.run(["getent", "hosts", host], shell=False, capture_output=True, timeout=3)
```

J’ai contrôlé deux comportements depuis Kali : une requête légitime pour `localhost` renvoyait **HTTP 200** ; la requête contenant `localhost;id` renvoyait **HTTP 400** avec `Invalid host parameter`. La commande injectée n’a pas été exécutée.

![Tests de non-régression sur Kali](../../evidence/selected/05-remediation.png)

*Comparaison : fonctionnement légitime HTTP 200 et injection rejetée HTTP 400.*

## 6. Détection de la tentative rejetée

J’ai créé le journal applicatif `/var/log/cyberlab/http-security.log`, configuré sa collecte JSON sur l’agent Debian et vérifié la réception d’un événement de test dans Wazuh. J’ai créé la règle locale **100101**, niveau **10**, ciblant un événement JSON dont le champ `event` vaut `command_injection_attempt`.

J’ai validé cette règle avec `wazuh-logtest`, puis avec une requête réelle depuis Kali. J’ai retrouvé dans l’alerte les champs suivants :

| Champ Wazuh | Valeur observée |
|---|---|
| `agent.name` | `debian12` |
| `agent.ip` | `192.168.77.20` |
| `data.source` | `192.168.77.10` |
| `data.event` | `command_injection_attempt` |
| `data.parameter` | `host` |
| `data.value` | `localhost;id` |
| `data.status` | `blocked` |
| `rule.id` | `100101` |
| `rule.level` | `10` |

![Alerte applicative visible dans Threat Hunting](../../evidence/selected/08-custom-rule-alert.png)

*Threat Hunting : alerte 100101, niveau 10.*
![Détails de la règle 100101 et des données de la requête](../../evidence/selected/09-custom-rule-details.png)

*Détail : adresse source, paramètre `host`, valeur `localhost;id` et statut `blocked`.*

## 7. Analyse technique

J’ai obtenu deux niveaux complémentaires de visibilité : la règle **554** observe un changement de fichier après exploitation, tandis que la règle **100101** signale une entrée refusée par le service corrigé. J’ai conservé l’adresse source, le paramètre, la valeur reçue et le statut de rejet pour retracer l’événement.

J’ai identifié une limite de classification : la fonction Python journalise toutes les valeurs `host` invalides sous le même type `command_injection_attempt`. Une valeur mal formée mais bénigne pourrait donc produire la même alerte. Cette règle constitue une détection applicative de rejet d’entrée, et non une signature exhaustive des techniques d’injection.

J’ai assuré le confinement par arrêt manuel du service. Je n’ai pas configuré de réponse automatique Wazuh dans ce test. J’ai ensuite appliqué et vérifié la correction du code, ce qui distingue la réponse immédiate de la remédiation durable.

## 8. Fichiers et preuves

J’ai conservé le code de l’application dans [`scripts/python/`](../../scripts/python/), la règle Wazuh dans [`config/wazuh/local_rules.xml`](../../config/wazuh/local_rules.xml) et les captures sélectionnées dans [`evidence/selected/`](../../evidence/selected/). J’ai écarté les journaux bruts complets et les éléments d’authentification du dépôt public.
