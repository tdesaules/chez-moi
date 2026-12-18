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

## Phase 3 — Herdr et Pi Herdsman

- [x] Installer Herdr App et Core depuis les archives Linux vérifiées par SHA-256.
- [x] Déployer Herdr TUI via mise, l’intégration Pi et le package `pi-herdsman`.
- [x] Configurer Nord dans les deux interfaces et ajouter le lanceur Herdr.
- [x] Tester la délégation à `scout` et la reprise de la session du Lead.

Ouvrir **Herdr** depuis le lanceur, puis un terminal dans le projet.
L’application utilise `herdr-core` (`hc`). Pour les délégations Herdsman,
lancer `herdr --session chez-moi` dans ce terminal ou dans Ghostty, puis
`pi` dans le panneau du TUI. Les deux moteurs de sessions sont distincts.
Le TUI utilise `/bin/sh` pour que les diagnostics de démarrage du shell
n’interceptent pas les commandes d’initialisation des agents.

Dans Pi, `/herdsman` ouvre les réglages. Pour un premier essai, demander :
« Délègue à scout la lecture du titre du README et rapporte son résultat. »
Utiliser `Ctrl+B` puis `Q` pour détacher le TUI, et relancer la même commande
`herdr --session chez-moi` pour retrouver les panneaux. `pi` seul reste
disponible hors Herdr. Le runtime de cette phase est natif, sans sandbox.
