# Migration vers Pi

## Phase 1 — Interface interactive

- [x] Installer Pi avec mise et configurer le thème Nord via chezmoi.
- [x] Utiliser `pi-fast-tui` comme interface de transition, avec l’accent `#5E81AC`.
- [ ] Créer `tdesaules-pi-packages/pi-nord-tui`, notre propre extension
  d’interface pour Pi. Valider le rendu dans Zellij et Herdr, en particulier
  les espacements, l’éditeur, les appels d’outils et la barre de statut.
  Remplacer `pi-fast-tui` après validation de la compatibilité avec Herdsman.

## Phase 2 — Catalogue partagé

- [x] Déployer les skills de `tdesaules/skills` sous `~/.agents/skills/`.
- [x] Vérifier leur découverte dans Pi et OpenCode et conserver les ressources.
- [x] Partager les instructions globales via `.chezmoitemplates/agent-instructions.md`.

Le catalogue est synchronisé à l’identique. Modifier les skills dans leur
dépôt source. Pour actualiser immédiatement depuis le dépôt `chez-moi` :

```sh
chezmoi apply -R --source "$PWD" ~/.agents
```

## Phase 3 — Herdr TUI et Pi Herdsman

- [x] Déployer Herdr TUI via mise, l’intégration Pi et le package `pi-herdsman`.
- [x] Configurer le thème Nord dans Herdr TUI.
- [x] Tester la délégation à `scout` et la reprise de la session du Lead.

Depuis Ghostty dans le dépôt, lancer `herdr --session chez-moi`, puis `pi`
dans le panneau du TUI. Herdr TUI possède son propre serveur de sessions.
Le TUI utilise `/bin/sh` pour que les diagnostics de démarrage du shell
n’interceptent pas les commandes d’initialisation des agents.

Dans Pi, `/herdsman` ouvre les réglages. Pour un premier essai, demander :
« Délègue à scout la lecture du titre du README et rapporte son résultat. »
Utiliser `Ctrl+B` puis `Q` pour détacher le TUI, et relancer la même commande
`herdr --session chez-moi` pour retrouver les panneaux. `pi` seul reste
disponible hors Herdr. Le runtime de cette phase est natif, sans sandbox.

## Phase 4 — Podman rootless, Pi et Gondolin

Herdr TUI est l’unique interface de supervision retenue. Le Quadlet doit
permettre de lancer ou rejoindre une session Herdr TUI dans le conteneur,
avec Pi et Herdsman. Herdr App, `herdr-core`, `hc` et l’application mobile
ne sont pas des dépendances du runtime. Conserver Pi standalone sur l’hôte
pour les interventions locales.

La référence retenue est **Gondolin avec une image invitée personnalisée**.
Dans `tdesaules/pi-container`, versionner séparément le runtime Podman et
l’image de développement Gondolin. L’image officielle `alpine-base:latest`
reste une référence de test, pas une dépendance de production.

- [x] Tester la création d’une micro-VM Gondolin avec libkrun sous Podman
  rootless et SELinux enforcing sur le poste x86_64 (issue #42).
- [ ] Construire l’image invitée avec un rootfs et une version de `libkrunfw`
  épinglés et suivis par Renovate. Vérifier le noyau réellement démarré avec
  `uname -r`, les outils, les montages et le filtrage réseau avant publication
  de l’artefact via ORAS dans GHCR et sur GitHub Releases.
- [ ] Construire le runtime minimal Pi, Herdr TUI, Herdsman et Gondolin.
  Garder les outils de développement dans l’invité ; identifier les opérations
  Git dont le coordinateur a besoin dans le conteneur.
- [ ] Déployer le Quadlet avec des volumes dédiés, les skills en lecture seule
  et une authentification indépendante. Ne partager ni HOME, ni coffre gopass,
  ni socket Podman avec le conteneur.
- [ ] Vérifier le routage des outils Pi et des sous-agents dans une micro-VM
  par mission, sans repli sur le shell du conteneur en cas d’échec.

Le prototype Fedora 45 utilise `--userns=keep-id`, `--device=/dev/kvm`,
`--cap-drop=ALL` et `--security-opt=no-new-privileges`. Avec Gondolin 0.14.0,
forcer `--vmm krun` et fournir `qemu-img` pour le disque en copie sur écriture.
Le test CLI a confirmé un noyau invité distinct, un filtrage HTTP par hôte
et l’absence d’une variable témoin dans l’invité. Répéter ces contrôles
avec l’extension Pi : elle peut transmettre un environnement différent.
