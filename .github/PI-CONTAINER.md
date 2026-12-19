# Pi dans Podman et Gondolin

## Utilisation

Le Quadlet `agentic.service` démarre avec `graphical-session.target` et s’arrête
à la fermeture de la session graphique. Pour rejoindre Herdr depuis l’hôte :

```sh
podman exec -it agentic herdr
```

Le client rejoint le serveur Herdr commun. Dans un nouveau panneau,
aller dans `/workspace/chez-moi` puis lancer `pi`. Détacher avec `Ctrl+B`
puis `q`. La commande `pi` sur l’hôte reste indépendante.

Au premier accès ou après révocation, connecter **le conteneur** :

```sh
podman exec -it agentic pi auth login openai --no-browser
podman exec agentic pi auth check --provider openai
```

Si le navigateur ne peut pas joindre `127.0.0.1:1455`, coller l’URL complète
de redirection dans le terminal qui attend la connexion, pas dans un ticket.

Un dossier directement sous `/workspace` correspond à une mission. Par
exemple, dans un autre panneau, lancer `mkdir -p /workspace/lab`, puis
`cd /workspace/lab` et `pi`. Le premier outil démarre la VM de cette mission.
Ses sous-dossiers et worktrees partagent la VM ; les dossiers voisins ont
chacun leur propre invité. Le coordinateur dans Podman reste commun.

Après 30 minutes sans appel d’outil, l’invité est détruit. Les fichiers
hors du dossier de mission dans la VM sont temporaires. Les volumes
`agentic-home` et `agentic-workspaces` conservent le profil et les projets.
`systemctl --user stop agentic` arrête toutes les missions ; pour relancer
la plateforme dans la même session, utiliser `systemctl --user start agentic`.

## Déploiement local x86_64

Construire les deux dépôts voisins `tdesaules-agentic/agentic-runtime` et
`tdesaules-agentic/gondolin-image` selon leurs README. Avant de mettre à jour
l’invité, arrêter les missions qui l’utilisent. Depuis le dépôt de l’invité :

```sh
mkdir -p ~/.local/share/agentic/guest
cp --reflink=auto .build/guest/* ~/.local/share/agentic/guest/
podman run --rm --network none \
  -v "$HOME/.local/share/agentic/guest:/opt/guest:ro,z" \
  localhost/agentic-runtime:phase4 gondolin build --verify /opt/guest
```

Appliquer chezmoi et recharger systemd utilisateur. Le Quadlet utilise l’image
locale `localhost/agentic-runtime:phase4` sans pull. `agentic-prepare` copie les
skills et uniquement les préférences sélectionnées à chaque démarrage pour
éviter de réétiqueter les fichiers natifs avec SELinux. Le profil OAuth de
l’hôte, son coffre et le socket Podman ne sont pas montés.

## Accès GitHub

Seule la VM de `/workspace/chez-moi` bénéficie de la lecture authentifiée
de `tdesaules/chez-moi` via le proxy. Le démarrage utilise un secret Podman ; le timer
`agentic-github.timer` renouvelle le jeton aux minutes 00 et 30 via stdin dans
le tmpfs du conteneur. Insérer la clé AGE et lancer, si nécessaire :

```sh
systemctl --user start agentic-github.service
systemctl --user list-timers agentic-github.timer
```

Sans déverrouillage, le dépôt public reste consultable anonymement. Débrancher
la clé ne révoque pas un jeton déjà émis. Le proxy Gondolin remplace le jeton
factice de `gh` pour les lectures REST du dépôt. Le clone HTTPS public passe
par `https://github.com/tdesaules/chez-moi.git`. GitHub GraphQL et les pushes
sont hors périmètre. Ces restrictions s’appliquent aux outils dans l’invité,
pas à un shell manuel dans Podman ni aux extensions du coordinateur.
