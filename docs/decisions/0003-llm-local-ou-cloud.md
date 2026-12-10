# 0003 — LLM local (Jetson) ou API cloud

- **Date** : 2026-12-02
- **Statut** : **acceptée** le 2026-12-03 avec le tuteur : **LLM cloud, fournisseur Anthropic, clé d'API fournie par l'UGM**. Modèle (Haiku ou Sonnet) à confirmer par le benchmark en P3. ⚠️ Envoi des transcriptions vers l'API : à confirmer explicitement (voir Conséquences)
- **Issue** : #10

## Contexte

L'objectif O4 du CDC (EF4) demande au robot de **dialoguer en langage naturel en français** et de **déclencher des actions** : accompagner vers une salle, renseigner, s'arrêter. La **latence perçue doit rester sous 3 s** (ENF4).

Contraintes mesurées sur le robot le 2026-12-02 (`docs/audit-v1.md` §7) :
- **Jetson Orin Nano 8 Go « Super »**, JetPack 6.2. Ses 8 Go de RAM sont **partagés entre le CPU et le GPU**, et utilisés aussi par la vision (YOLO, MoveNet, visages), le SLAM et l'interface.
- ~~microSD pleine à 88 %~~ → **SSD NVMe de 1 To** installé mais pas encore reconnu par Linux (03/12) : une fois migré, le stockage ne limitera plus le choix. Mode d'alimentation 15 W, à passer en 25 W.
- La détection tourne déjà à **~390 % de CPU** (pas de GPU).
- **Réseau** : Wi-Fi `UGM-Hotspot` ouvert, avec accès internet. La connexion peut être coupée par moments.
- La voix V1 (Vosk anglais + grammaire fixe) comprend mal : 2 commandes sur 6 lors des tests.

Une réponse vocale enchaîne quatre étapes :

```
fin de phrase (VAD) → STT → LLM (+ appel d'outil) → TTS → haut-parleur
   ~0,3-0,5 s        0,3-1 s      ?                  ~0,3 s (1re phrase)
```

L'essentiel du budget de 3 s se joue donc sur le LLM : le temps avant le premier mot, puis la vitesse de génération.

## Options envisagées

### Option A — LLM local sur la Jetson
Petit modèle quantifié en 4 bits (Llama 3.2 3B, Qwen 2.5 3B, Gemma 2 2B…) servi par MLC, llama.cpp ou Ollama.

Mesures publiées pour l'Orin Nano Super :
- **Llama 3.2 3B** : ~43 tokens/s (MLC, INT4, mode Super) ; ~29-32 tokens/s avec llama.cpp ;
- **modèles de 7-8 B** : ~19-22 tokens/s ;
- **Whisper** sur l'Orin Nano : tiny et base en temps réel ; small, de 0,15× à 0,8× le temps réel selon les sources.

| ✅ Avantages | ❌ Inconvénients |
|---|---|
| Fonctionne **sans réseau** | **Qualité** : un modèle de 3 B est faible en français et peu fiable pour appeler des outils, or c'est ce qui déclenche les déplacements |
| **Aucune donnée ne sort du robot** (RGPD / UU PDP) | **Mémoire** : ~2,5 Go de plus sur 8 Go partagés avec la vision et le STT. Un modèle de 7-8 B ne tient pas avec le reste |
| Aucun coût à l'usage | **Latence** : le traitement du prompt (instructions + outils + contexte de l'école, 1-2 k tokens) peut prendre plusieurs secondes sur l'Orin Nano, sauf mise en cache |
| | **Stockage** : pas un problème une fois le SSD de 1 To en service |
| | **Effort d'intégration** : serveur d'inférence, quantification, réglages (+15 à 25 h estimées) |

### Option B — API cloud (Claude)
Le robot n'envoie **que du texte** (la transcription de la phrase), jamais l'audio ni les images. Le modèle répond en texte ou appelle un outil (`accompagner(salle)`, `informer(sujet)`, `stop()`).

| Modèle | Prix (entrée / sortie, par million de tokens) | Usage visé |
|---|---|---|
| **Claude Haiku 5.5** (`claude-haiku-5-5`) | 0,10 $ / 0,50 $ | Dialogue rapide, appels d'outils simples : **candidat principal pour la latence** |
| Claude Sonnet 5.5 (`claude-sonnet-5-5`) | 2 $ / 10 $ | Si la qualité de Haiku ne suffit pas (phrases ambiguës, raisonnement) |

Ordre de grandeur du coût avec Haiku 5.5 : un échange fait ~2 000 tokens en entrée, dont la majorité est fixe et mise en cache, et ~150 en sortie. Ça donne **moins de 0,001 $ par échange**, donc **quelques centimes par jour** pour plusieurs centaines d'échanges.

| ✅ Avantages | ❌ Inconvénients |
|---|---|
| **Qualité** en français et **fiabilité des appels d'outils** sans commune mesure avec un modèle de 3 B | **Dépend du réseau** : sans internet, plus de dialogue libre |
| Aucune charge sur la Jetson : la mémoire et le GPU restent pour la vision, la reconnaissance faciale et le STT | **Données envoyées à l'extérieur** : les transcriptions partent vers l'API. Il faut l'accord de l'école (DPO), et minimiser ce qu'on envoie (par exemple pas de nom de famille) |
| Réponse en **streaming** : la TTS commence dès la première phrase | **Latence réseau** depuis l'Indonésie : à mesurer |
| Intégration rapide (SDK Python officiel `anthropic`, *tool use*) | **Coût et clé d'API** : il faut savoir qui paie et à quel nom est le compte |

### Option C — Hybride (cloud par défaut, repli local)
- **STT local** (Whisper multilingue, base ou small, à évaluer) : **l'audio ne quitte jamais le robot** ;
- **LLM cloud** pour le dialogue et les appels d'outils ;
- **repli local sans LLM** quand le réseau tombe : quelques commandes essentielles reconnues par règles (stop, « emmène-moi en salle X »), et le robot l'annonce (« je n'ai pas de connexion, je peux seulement… ») ;
- **TTS locale** : Piper, qui a des voix françaises ;
- **sécurité** : le LLM ne pilote jamais les moteurs directement. Il ne peut appeler que des **actions autorisées**, que le robot valide (destination connue, garde anti-collision, vitesse bridée).

## Décision

**Option C (hybride), avec Claude Haiku 5.5 comme modèle de départ.**

- Le LLM local a été écarté comme solution principale, car il échoue précisément là où l'erreur coûte le plus : un appel d'outil mal formé ou mal compris déclenche un déplacement du robot. Il consommerait aussi la mémoire dont la vision et la reconnaissance faciale ont besoin sur 8 Go partagés.
- Haiku est le point de départ pour la latence et le coût. Si les tests de P3 montrent une qualité insuffisante, on passe à Sonnet 5.5, sans rien changer au reste de l'architecture.
- **Validé avec le tuteur le 2026-12-03** : cloud retenu, Anthropic suggéré par Mat et accepté, clé d'API fournie.

**Critères de validation, à mesurer en P3 sur le robot :**
1. Latence perçue (fin de phrase → début de la réponse vocale) **< 3 s** dans 90 % des cas.
2. **≥ 95 % d'appels d'outils corrects** sur un jeu de 30-50 phrases de test en français (salles, demandes d'information, phrases ambiguës, demandes hors périmètre).
3. Le repli sans réseau fonctionne (couper le Wi-Fi pendant un échange).

## Conséquences

- **Réponses du tuteur (2026-12-03)** : la clé d'API est fournie. Règle de protection des données : *« tant que les données restent en local, pas de problème »*.
  - ⚠️ **À confirmer** : les **transcriptions** des échanges vocaux partent vers l'API, ce ne sont donc pas des données locales. Mesures prévues pour limiter l'exposition : aucune image ni donnée biométrique envoyée, **aucun nom ni identité reconnue dans le prompt**, pas de stockage des transcriptions côté robot, pas de données personnelles dans la base de connaissances envoyée.
- **Travail induit en P3** : module de dialogue (SDK `anthropic`, outils en schéma strict, streaming, mise en cache du prompt fixe), STT Whisper local, voix Piper française, repli hors ligne, jeu de phrases de test.
- **Matériel** : un **micro dédié** (micro-réseau ou micro de conférence USB) devient prioritaire. C'est indépendant de cette décision, mais c'est le maillon faible observé.
- **Réversible** : l'interface « texte → réponse ou appel d'outil » est la même dans les deux options. Si l'école refuse le cloud, on bascule sur un modèle local derrière la même interface, en acceptant la baisse de qualité (et en libérant de la mémoire, voire en passant à une Jetson plus puissante).

## Sources
- Mesures sur le robot : `docs/audit-v1.md` §7
- [NVIDIA — Jetson Orin Nano Super, benchmarks LLM (MLC)](https://developer.nvidia.com/blog/nvidia-jetson-orin-nano-developer-kit-gets-a-super-boost/)
- [SmartEst74 — Jetson Orin Nano LLM benchmarks](https://github.com/SmartEst74/jetson-benchmarks)
- [WayfindR — LLM benchmarks Orin Nano](https://github.com/msmcs-robotics/WayfindR-driver/blob/main/docs/jetson_orin_nano_llm_benchmarks.md)
- [NVIDIA — WhisperTRT (latences Whisper sur Orin Nano)](https://github.com/NVIDIA-AI-IOT/whisper_trt)
- [Seeed — Whisper sur Jetson en temps réel](https://wiki.seeedstudio.com/Whisper_on_Jetson_for_Real_Time_Speech_to_Text/)
- Tarifs et modèles Claude : documentation Anthropic, novembre 2026
