# MaixCAM2 Qwen bench (référence)

Mesures du 30 décembre 2026 sur MaixCAM2 AX630C, pack local 4k et pack 1.5B 4k déjà présent sur la caméra.

Le 0.5B se charge et génère. Les réponses françaises sont trop faibles pour le salon. En l’état, le salon reste sur **LM Studio + RTX 4070 Ti Super**. Basalt demande une GPU Blackwell 50xx : inutilisable sur la 4070. Sur le PC de test (RTX 5060 Ti), Basalt sert aux essais locaux.

## Packs

| Pack | Fichiers | Chargement | CMM | KV | Prefill max |
|------|----------|------------|-----|----|-------------|
| `Qwen2.5-0.5B-Instruct-AX630C-CTX4096` | 24 couches `qwen2_p256_*` | 8,2 s | ~958 Mo | 4095 | 768 |
| `Qwen2.5-1.5B-Instruct-AX630C-CTX4096` | 28 couches | 15,6 s | ~2,18 Go | 4095 | 768 |

Les deux packs 4k n’exposent qu’un prefill max de **768 tokens**. Un briefing WelcomeBot ~3300 tokens ne passe pas en un seul `send()`.

Un `send()` court après le prompt système par défaut (21 tokens) fait planter MaixPy : copie d’un bloc KV de 256 tokens dans le groupe 256. Pour mesurer, le prompt système a été allongé à **249 tokens**.

## Même protocole, tours courts

| | 0.5B 4K | 1.5B 4K |
|--|---------|---------|
| TTFT tour court | ~2,8 s | ~5,4 s |
| Décodage | ~6,4 tok/s | ~1,5 tok/s |
| « Que fait un boulanger ? » | 5,2 s | 15,8 s |
| 3 questions métier | 7,8 s | 51 s |
| Tour JSON | 14,5 s | 57 s |

Le débit `avg … token/s` de MaixPy suit le temps mur. La ligne `decode cost: … ms/token` est trop basse (ordre 15–17 ms) : ne pas s’en servir.

## Qualité (extraits)

0.5B :

- Boulanger : « Rebute et crée des dégustations avec ses produits. »
- Questions collège : hors sujet (chercher du travail, valeur de l’activité, fonctionnement de l’entreprise).
- JSON : objet complet, contenu faux (fromages, épices, plat).

1.5B :

- « Un boulanger fabrique et cuistoe des biscuits et pain. »
- 3 questions utiles pour un choix de métier.
- JSON plus juste, objet non fermé.

## Décision

- **Salon** : LM Studio sur la machine RTX 4070 Ti Super.
- **Essais locaux sur le PC 5060 Ti** : Basalt.
- **MaixCAM2 0.5B / 1.5B** : banc NPU seulement, pas le dialogue salon.
