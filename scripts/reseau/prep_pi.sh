#!/bin/bash
# Prépare hors ligne la carte SD du Pi (montée sur la Jetson) : pont br0 + point d'accès Robot-UGM.
set -euo pipefail
W=/media/jetson205/writable
PUBKEY="$1"; PSK="$2"   # usage : sudo bash prep_pi.sh "<clé publique SSH>" "<mot de passe Wi-Fi>"
[ -d "$W/etc/NetworkManager" ] || { echo "carte non montée"; exit 1; }

# 1. Services maison désactivés (liens supprimés, fichiers gardés)
for s in turtlebot3 wifi-wlan0 wifi-wlx8c902d6156e7 setup-eth0; do
  rm -f "$W/etc/systemd/system/multi-user.target.wants/$s.service"
done

# 2. Netplan -> NetworkManager gère tout ; cloud-init ne touche plus au réseau
mkdir -p "$W/root/netplan-old"; mv "$W"/etc/netplan/*.yaml "$W/root/netplan-old/" 2>/dev/null || true
printf 'network:\n  version: 2\n  renderer: NetworkManager\n' > "$W/etc/netplan/01-nm.yaml"; chmod 600 "$W/etc/netplan/01-nm.yaml"
echo 'network: {config: disabled}' > "$W/etc/cloud/cloud.cfg.d/99-disable-network-config.cfg"

# 3. NetworkManager gère aussi l'Ethernet (surcharge de la règle Ubuntu)
: > "$W/etc/NetworkManager/conf.d/10-globally-managed-devices.conf"

# 4. Anciennes connexions NM mises de côté, nouvelles connexions
SC="$W/etc/NetworkManager/system-connections"
mkdir -p "$W/root/nm-old"; mv "$SC"/*.nmconnection "$W/root/nm-old/" 2>/dev/null || true
cat > "$SC/br0.nmconnection" <<EOF
[connection]
id=br0
type=bridge
interface-name=br0
autoconnect=true

[bridge]
stp=false

[ipv4]
method=auto

[ipv6]
method=ignore
EOF
cat > "$SC/br0-eth0.nmconnection" <<EOF
[connection]
id=br0-eth0
type=ethernet
interface-name=eth0
master=br0
slave-type=bridge
autoconnect=true
EOF
cat > "$SC/robot-ap.nmconnection" <<EOF
[connection]
id=robot-ap
type=wifi
interface-name=wlan0
master=br0
slave-type=bridge
autoconnect=true

[wifi]
mode=ap
ssid=Robot-UGM
band=bg
channel=6
powersave=2

[wifi-security]
key-mgmt=wpa-psk
proto=rsn
pairwise=ccmp
group=ccmp
psk=$PSK
EOF
chmod 600 "$SC"/*.nmconnection; chown root:root "$SC"/*.nmconnection

# 5. Accès : clé SSH pour gsr (uid 1000, gid 1003), sudo sans mot de passe
install -d -m 700 -o 1000 -g 1003 "$W/home/gsr/.ssh"
echo "$PUBKEY" > "$W/home/gsr/.ssh/authorized_keys"
chown 1000:1003 "$W/home/gsr/.ssh/authorized_keys"; chmod 600 "$W/home/gsr/.ssh/authorized_keys"
echo 'gsr ALL=(ALL) NOPASSWD:ALL' > "$W/etc/sudoers.d/90-gsr-nopasswd"; chmod 440 "$W/etc/sudoers.d/90-gsr-nopasswd"

# 6. Nom d'hôte
echo robot-pi > "$W/etc/hostname"
sed -i 's/^127\.0\.1\.1.*/127.0.1.1 robot-pi/' "$W/etc/hosts"

sync
echo "OK"; ls -l "$SC"; ls "$W/etc/systemd/system/multi-user.target.wants/" | grep -E "turtle|wifi|eth0" || echo "services maison désactivés"
