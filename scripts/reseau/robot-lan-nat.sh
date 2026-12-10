#!/bin/bash
# Partage internet Wi-Fi (wlP1p1s0) -> réseau du robot (enP8p1s0, 192.168.50.0/24).
# Nécessaire car Docker met la politique FORWARD à DROP. Idempotent.
set -e
LAN=enP8p1s0; WAN=wlP1p1s0; NET=192.168.50.0/24
iptables -N DOCKER-USER 2>/dev/null || true
iptables -C FORWARD -j DOCKER-USER 2>/dev/null || iptables -I FORWARD -j DOCKER-USER
iptables -C DOCKER-USER -i $LAN -o $WAN -j ACCEPT 2>/dev/null || iptables -I DOCKER-USER -i $LAN -o $WAN -j ACCEPT
iptables -C DOCKER-USER -i $WAN -o $LAN -m conntrack --ctstate RELATED,ESTABLISHED -j ACCEPT 2>/dev/null || \
  iptables -I DOCKER-USER -i $WAN -o $LAN -m conntrack --ctstate RELATED,ESTABLISHED -j ACCEPT
iptables -t nat -C POSTROUTING -s $NET -o $WAN -j MASQUERADE 2>/dev/null || \
  iptables -t nat -A POSTROUTING -s $NET -o $WAN -j MASQUERADE
