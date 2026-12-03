# Réseau dédié au robot : besoin et liste de composants

- **Date** : 2026-12-03
- **Statut** : proposition à transmettre au tuteur
- **Contexte** : réunion tuteur du 2026-12-03 ; il n'existe pas de réseau dédié au robot.

## Besoin

| Besoin | Pourquoi |
|--------|----------|
| **Le PC de développement et le robot se voient** sur le même réseau | SSH, interface web, et surtout **ROS 2 (DDS)** entre la Jetson et le PC (RViz, outils). Le Wi-Fi `UGM-Hotspot` **isole les appareils entre eux** : impossible aujourd'hui. |
| **Accès internet pour le robot** | Le LLM est dans le cloud (ADR 0003 : API Anthropic) ; mises à jour, installation de paquets. |
| **Réseau privé et chiffré (WPA2/WPA3)** | L'interface web du robot n'a pas d'authentification ; elle ne doit pas être joignable depuis un réseau partagé. |
| **Couverture dans la zone de test** | Le robot roule : le Wi-Fi doit couvrir le couloir et les salles de démonstration. |
| **Mobilité** | Le robot se déplace dans toute l'école : il doit garder son réseau et, si possible, internet en roulant. |

Solution de dépannage actuelle : câble USB entre le PC et la Jetson, ou partage de connexion d'un téléphone. Ni l'un ni l'autre ne convient à des essais de navigation.

## Comparaison des options

| | **B — Wi-Fi dédié du service informatique** | **A — Routeur embarqué sur le robot** | **C — Raspberry Pi du robot + Jetson** |
|---|---|---|---|
| Couverture | Tout le bâtiment (bornes existantes) | Le réseau suit le robot ; le PC doit rester à portée (~20-30 m en intérieur) | Idem A |
| Internet en roulant | Oui, relais entre bornes géré par l'infrastructure | Oui, en répéteur du Wi-Fi UGM, avec **quelques secondes de coupure** à chaque changement de borne | Idem A (via le Wi-Fi de la Jetson) |
| Coût | Aucun achat | ~Rp 2 à 3 M | Câble Ethernet court + alimentation 5 V |
| Délai | Dépend du service informatique | Immédiat après achat | Immédiat (configuration ~1 h) |
| Limites | — | — | Tout dépend de la Jetson (DHCP, internet) ; Pi à alimenter |
| Usage idéal | Fonctionnement normal dans l'école | Démos, essais en suivant le robot | Dépannage sans achat, en attendant A ou B |

**Recommandation : B comme solution cible, A comme solution autonome, C comme dépannage immédiat sans achat.**

## Option B : un Wi-Fi dédié fourni par le service informatique

Le service informatique crée un **réseau dédié** sur son infrastructure (routeur et répéteurs existants) : un SSID réservé au projet, **sans isolation entre appareils**, avec accès internet et une couverture des zones de test. Le PC voit le robot où qu'il soit dans le bâtiment.

## Option A : un routeur de voyage embarqué sur le robot

Le routeur est **fixé sur le robot** (support imprimé en 3D) :
- la **Jetson y est reliée par câble Ethernet** (plus fiable que le Wi-Fi intégré) ;
- le routeur crée un **Wi-Fi privé** (WPA2/WPA3, sans isolation) auquel se connecte le PC ;
- il récupère internet **en répéteur du Wi-Fi de l'UGM** (pas de prise Ethernet au labo) ;
- il est **alimenté par la batterie 12 V** du robot via un convertisseur 12 V → 5 V USB-C (~5 à 8 W, impact modéré sur l'autonomie).

Limites et parades :
- **Portée** : hors de portée du robot, le PC perd la connexion. Parade : VPN **Tailscale** intégré au routeur (robot et PC joignables via internet ; ROS 2 à configurer en unicast, le multicast ne traversant pas le VPN).
- **Coupures d'internet** de quelques secondes au changement de borne UGM : le module de dialogue gère l'absence de réseau (message à l'utilisateur, nouvel essai), comme prévu dans l'ADR 0003.

### Liste de composants (option A)

| # | Composant | Référence proposée | Prix indicatif (Tokopedia, déc. 2026) | Rôle |
|---|-----------|--------------------|---------------------------------------|------|
| 1 | Routeur de voyage Wi-Fi 6 | **GL.iNet Beryl AX (GL-MT3000)** | ~Rp 2,1 à 2,9 M (prix officiel 98,99 $) | Wi-Fi privé du robot, répéteur, OpenWrt, VPN (WireGuard, Tailscale) |
| 1 bis | *Alternative moins chère et plus compacte* | TP-Link TL-WR1502X | ~Rp 1,95 à 2,1 M | Mêmes fonctions de base, firmware fermé |
| 2 | Convertisseur 12 V → 5 V USB-C (≥ 3 A) | Générique (abaisseur DC-DC) | *à vérifier* (faible) | Alimenter le routeur depuis la batterie du robot |
| 3 | Câble Ethernet court (0,3 à 0,5 m) | Générique | *à vérifier* (faible) | Relier la Jetson au routeur |
| 4 | Support de fixation | Impression 3D (labo) | — | Fixer le routeur sur la structure |

**Pourquoi la GL-MT3000 plutôt que la TP-Link :**
- **OpenWrt** (Linux complet : SSH, paquets, tous les réglages) contre un firmware fermé ;
- **ROS 2 sur Wi-Fi** : la découverte des nœuds passe par du multicast, souvent capricieux en Wi-Fi ; OpenWrt permet de le régler (conversion multicast → unicast), pas la TP-Link ;
- **VPN intégré** (WireGuard, Tailscale) pour accéder au robot hors de portée ou à distance ;
- plus puissante (AX3000 contre AX1500), utile en répéteur qui gère deux Wi-Fi à la fois.

La TP-Link reste valable si le budget compte : elle est un peu moins chère et plus compacte. *Caractéristiques à revérifier sur les fiches officielles avant achat.*

## Option C : réseau de dépannage avec le Raspberry Pi du robot

Chaque appareil utilise sa seule puce Wi-Fi pour un rôle différent, sans clé USB :

```
            Wi-Fi client                câble Ethernet               point d'accès Wi-Fi
UGM-Hotspot ◄────────────── JETSON ◄──────────────────► RASPBERRY PI ◄──────────────── PC
 (internet)                 (partage internet,                (pont Wi-Fi ↔ Ethernet)
                             DHCP + NAT)
```

- **Jetson** : cliente de `UGM-Hotspot` (internet sans page de connexion, constaté le 2026-12-03) et partage de la connexion sur son port Ethernet (connexion NetworkManager « partagée » : DHCP + NAT).
- **Raspberry Pi** : point d'accès Wi-Fi privé (WPA2) en **pont** avec son port Ethernet ; il ne route rien.
- **PC** : connecté au Wi-Fi du Pi, sur le **même réseau local que la Jetson** → le multicast passe, **ROS 2 fonctionne sans profil Fast DDS**.
- Limites : si la Jetson redémarre, plus de DHCP ni d'internet ; Pi à alimenter en 5 V / 3 A depuis la batterie ; PC à portée du robot.
- À vérifier : présence et modèle du Pi sur le robot (3B+, 4 ou 5 conviennent), son système actuel.

## Questions pour le service informatique de l'UGM

1. Option B possible ? Sinon, y a-t-il une **prise Ethernet** utilisable, et faut-il **déclarer l'appareil** (adresse MAC) ?
2. Le Wi-Fi de l'UGM demande-t-il une **page de connexion** (portail captif) ou un compte ? Ça conditionne le mode répéteur.
3. Le réseau de l'UGM autorise-t-il les connexions sortantes vers `api.anthropic.com` (HTTPS, port 443) ?
4. Un routeur personnel est-il **autorisé** sur le réseau du campus ?

## Sources
- [GL.iNet — Beryl AX (GL-MT3000)](https://www.gl-inet.com/products/gl-mt3000)
- [Tokopedia — GL-MT3000](https://www.tokopedia.com/find/gl-inet-gl-mt3000)
- [Tokopedia — TP-Link TL-WR1502X](https://www.tokopedia.com/ariase/new-tp-link-tl-wr1502x-ultra-portable-wi-fi-6-ax1500-travel-router-1731620677105517848)
