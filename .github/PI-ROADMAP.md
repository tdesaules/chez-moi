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
