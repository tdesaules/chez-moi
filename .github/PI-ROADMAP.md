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
L’organisation `tdesaules-agentic` héberge deux dépôts publics indépendants :
`agentic-runtime` pour le runtime Podman et `gondolin-image` pour l’image invitée
distribuée via ORAS. L’image officielle `alpine-base:latest`
reste une référence de test, pas une dépendance de production.

- [x] Tester la création d’une micro-VM Gondolin avec libkrun sous Podman
  rootless et SELinux enforcing sur le poste x86_64 (issue #42).
- [x] Construire et tester localement l’invité Alpine avec `libkrunfw` 6.1.0,
  Linux 7.3.8, les compilateurs Rust et Go, Git et le filtrage HTTPS.
- [x] Construire le runtime Pi, Herdr TUI, Herdsman et Gondolin. Le coordinateur
  garde Git pour les worktrees sous `/workspace`.
- [x] Vérifier les sept outils standard et les commandes shell de Pi dans
  une VM par dossier de mission. `tests/mission.sh` teste une délégation
  Herdsman avec un modèle simulé, puis la perte du socket sans repli local.
- [x] Déployer le Quadlet avec des volumes dédiés, les skills en lecture seule
  et une authentification indépendante. Ne partager ni HOME, ni coffre gopass,
  ni socket Podman avec le conteneur.
- [x] Tester ChatGPT après recréation, la délégation à `scout` et le jeton
  GitHub en lecture seule renouvelé sans redémarrage (issue #43).
- [x] Démarrer `agentic.service` à l’ouverture de session graphique et
  partager Herdr entre les missions, avec des invités à la demande (issue #44).

Le prototype Fedora 45 utilise `--userns=keep-id`, `--device=/dev/kvm`,
`--cap-drop=ALL` et `--security-opt=no-new-privileges`. Avec Gondolin 0.14.0,
forcer `--vmm krun` et fournir `qemu-img` pour le disque en copie sur écriture.
Le [guide du runtime](PI-CONTAINER.md) décrit le lancement et les limites.
La qualification des artefacts publiés et du suivi Renovate relève de la phase 10.

## Avancement global

| Phase | Chantier | Priorité | État |
|---|---|---|---|
| 1 | Pi standalone et authentification | P0 | Terminée |
| 2 | Mutualisation des skills | P0 | Terminée |
| 3 | Herdr TUI et Herdsman | P0 | Terminée |
| 4 | Runtime Podman et Gondolin | P0 | Terminée localement |
| 5 | Équipe pluridisciplinaire | P0 | À faire |
| 6 | Workflow de développement unifié | P0 | À faire |
| 7 | Renforcement et qualification de l’isolation | P1 | À faire |
| 8 | Développement de `pi-acp-sortie` | P1 | À faire |
| 9 | Migration de Sortie | P1 | À faire |
| 10 | Distribution des packages et CI/CD | P1 | À faire |
| 11 | Automatisation du MCO et Renovate | P2 | À faire |
| 12 | Généralisation et retrait d’OpenCode | P2 | À faire |
