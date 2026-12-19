# Pi dans Podman et Gondolin

## Utilisation

Depuis un terminal de l’hôte :

```sh
systemctl --user start pi@chez-moi.service
podman exec -it pi-chez-moi herdr
```

Le client rejoint le serveur Herdr de la mission. Dans un nouveau panneau,
aller dans `/workspace/chez-moi` puis lancer `pi`. Détacher avec `Ctrl+B`
puis `q`. La commande `pi` sur l’hôte reste indépendante.

Au premier accès ou après révocation, connecter **le conteneur** :

```sh
podman exec -it pi-chez-moi pi auth login openai --no-browser
podman exec pi-chez-moi pi auth check --provider openai
```

Si le navigateur ne peut pas joindre `127.0.0.1:1455`, coller l’URL complète
de redirection dans le terminal qui attend la connexion, pas dans un ticket.

`systemctl --user stop pi@chez-moi.service` arrête les processus et détruit
la micro-VM. Les volumes `pi-chez-moi-home` et `pi-chez-moi-workspace`
conservent respectivement le profil Pi/Herdr et les sources. Les fichiers
temporaires de la VM sont perdus. Ne pas traiter deux missions indépendantes
dans la même instance : tous les panneaux y partagent la VM et le workspace.

`systemctl --user start pi@lab.service` crée par exemple une seconde instance
avec ses propres volumes, sans accès GitHub configuré. Elle se rejoint avec
`podman exec -it pi-lab herdr`. Aucun port entrant ni accès SSH requis.

## Déploiement local x86_64

Construire les deux dépôts voisins `tdesaules-agentic/pi-container` et
`tdesaules-agentic/gondolin-image` selon leurs README. Avant de mettre à jour
l’invité, arrêter les missions qui l’utilisent. Depuis le dépôt de l’invité :

```sh
mkdir -p ~/.local/share/pi-container/guest
cp --reflink=auto .build/guest/* ~/.local/share/pi-container/guest/
podman run --rm --network none \
  -v "$HOME/.local/share/pi-container/guest:/opt/guest:ro,z" \
  localhost/pi-container:phase4 gondolin build --verify /opt/guest
```

Appliquer chezmoi et recharger systemd utilisateur. Le Quadlet utilise l’image
locale `localhost/pi-container:phase4` sans pull. `pi-prepare` copie les
skills et uniquement les préférences sélectionnées à chaque démarrage pour
éviter de réétiqueter les fichiers natifs avec SELinux. Le profil OAuth de
l’hôte, son coffre et le socket Podman ne sont pas montés.

## Accès GitHub

Seule l’instance `chez-moi` reçoit un jeton de l’App, limité à la lecture
de `tdesaules/chez-moi`. Le démarrage utilise un secret Podman ; le timer
`pi-github.timer` renouvelle le jeton aux minutes 00 et 30 via stdin dans
le tmpfs du conteneur. Insérer la clé AGE et lancer, si nécessaire :

```sh
systemctl --user start pi-github.service
systemctl --user list-timers pi-github.timer
```

Sans déverrouillage, le dépôt public reste consultable anonymement. Débrancher
la clé ne révoque pas un jeton déjà émis. Le proxy Gondolin remplace le jeton
factice de `gh` pour les lectures REST du dépôt. Le clone HTTPS public passe
par `https://github.com/tdesaules/chez-moi.git`. GitHub GraphQL et les pushes
sont hors périmètre. Ces restrictions s’appliquent aux outils dans l’invité,
pas à un shell manuel dans Podman ni aux extensions du coordinateur.
