# Démarrage et pilotage du robot (ROS 2)

- **Date** : 2026-12-04
- **Validé** : commande depuis le PC par le Wi-Fi `Robot-UGM` : une impulsion de 0,05 m/s pendant 2 s → **10,2 cm** mesurés par l'odométrie (10 cm attendus).
- **Voir aussi** : [`reseau.md`](reseau.md) (réseau du robot, option C).

## Ordre de mise sous tension

L'OpenCR est alimentée **en permanence par l'USB de la Jetson**. Les moteurs Dynamixel, eux, ne sont alimentés que par la **batterie 12 V**. Le firmware TurtleBot3 ne cherche les moteurs **qu'au démarrage de l'OpenCR**.

1. Brancher la **batterie 12 V** sur l'OpenCR et mettre son **interrupteur sur ON**.
2. Allumer la **Jetson**. L'OpenCR démarre alors avec les moteurs alimentés.
3. Brancher l'alimentation du **Raspberry Pi** (5 V / 3 A fiable), qui fournit le Wi-Fi `Robot-UGM`.
4. Connecter le PC à `Robot-UGM`. La Jetson est joignable à `192.168.50.1`.

## Lancer et arrêter le bringup

Sur la Jetson (en SSH : `ssh jetson205@192.168.50.1`). **Robot immobile pendant les 5 premières secondes** : le gyroscope se calibre, sinon il dérive d'environ 1,7°/s.

```bash
systemd-run --user --unit=tb3-bringup --collect \
  -E ROS_DOMAIN_ID=42 -E TURTLEBOT3_MODEL=burger -E LDS_MODEL=LDS-02 \
  bash -c "source /opt/ros/humble/setup.bash && exec ros2 launch turtlebot3_bringup robot.launch.py"

systemctl --user stop tb3-bringup     # arrêt propre
```

Le lancer en service évite deux pièges rencontrés le 2026-12-04 :
- un `ros2 launch` mis en arrière-plan par `nohup … &` dans un script **ignore SIGINT** : il ne s'arrête plus proprement ;
- `pgrep -f`/`pkill -f` lancé par SSH peut trouver **sa propre commande** au lieu du bringup. Résultat : deux bringups sur le même port série.

## Vérifications depuis le PC

```bash
ros2 topic echo --once /sensor_state   # battery ≈ 12 V, torque: true, encodeurs ≠ 0
ros2 topic hz /odom                    # ≈ 20 Hz
ros2 topic hz /scan                    # ≈ 10 Hz
```

## Pannes rencontrées et solutions

| Symptôme | Cause | Solution |
|----------|-------|----------|
| `battery` ≈ 0,07 V dans `/sensor_state` | Le 12 V n'arrive pas à l'OpenCR (interrupteur, connecteur, batterie) | Vérifier le connecteur et l'interrupteur, ou changer de batterie |
| Commandes reçues (`/cmd_vel`), `torque: true`, mais encodeurs à 0 et roues libres à la main | L'OpenCR a démarré **sans le 12 V** et n'a pas trouvé les moteurs ; `/motor_power` n'y change rien | Redémarrer l'OpenCR **avec** le 12 V (voir ligne suivante) |
| L'OpenCR n'apparaît plus sur l'USB (`dmesg` : `device descriptor read/64, error -110`), après un appui sur RESET | OpenCR bloquée ; débrancher et rebrancher l'USB ne suffit pas | **Coupure complète** : éteindre la Jetson, OpenCR sur OFF, attendre 10 s, OpenCR sur ON, puis rallumer la Jetson |
| Robot qui continue à rouler | Le firmware TurtleBot3 n'a pas d'arrêt automatique rapide | Toujours publier la commande **et** l'arrêt (`Twist` nul) dans le même programme |
