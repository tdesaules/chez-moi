# Sortie : GitHub Issues et OpenCode

Le service utilisateur `sortie.service` surveille `tdesaules/chez-moi` toutes
les deux minutes. Il lance le binaire local `opencode acp` avec le compte de
l’utilisateur : sa configuration OpenCode, ses fournisseurs et ses skills
restent disponibles. Une session ACP n’est pas une conversation TUI existante.

Sortie est une CLI du catalogue global mise. L’étape `Mise` de Topgrade
installe les versions déclarées ; systemd utilise le shim `sortie` pour lancer
le binaire installé. Après une mise à jour, redémarrer `sortie.service` quand
aucun ticket n’est en cours pour utiliser la nouvelle version.

## Confier une issue

Depuis OpenCode, demander « Crée une issue Sortie GitHub pour … ». La skill
partagée vérifie les prérequis et les doublons, puis publie le ticket avec
ses critères d’acceptation, ses tests attendus, ses livrables et `sortie-ready`.

1. Décrire le résultat attendu dans une issue ouverte et ajouter `sortie-ready`.
2. Sortie sélectionne une issue à la fois, la passe à `sortie-in-progress` et
   clone `main` dans `~/.local/share/sortie/workspaces/`. Les reprises
   réutilisent le checkout de l’issue.
3. Suivre la session sur <http://127.0.0.1:7678/ui/>. Le prompt demande des
   tests, un commit local puis le passage à `sortie-review`. Il n’y a ni
   publication de branche ni ouverture de PR. Les demandes de permission ACP
   nécessitant une confirmation sont refusées en mode non interactif.
4. La WebUI sert à suivre la session ; GitHub porte l’issue et ses labels.
   La revue du code se fait dans le checkout local : `git status --short`,
   `git diff origin/main...HEAD` pour le diff complet, puis les tests de l’issue. Pour le
   récupérer depuis le clone principal, utiliser
   `git fetch <chemin-du-checkout> HEAD` puis `git cherry-pick FETCH_HEAD`.
   Récupérer le travail souhaité **avant** de fermer l’issue ou de lui donner
   le label `sortie-done`, car Sortie peut nettoyer le workspace terminal.

## Modifier le workflow

`dot_config/sortie/private_WORKFLOW.md.tmpl` produit
`~/.config/sortie/WORKFLOW.md`. Le YAML entre les délimiteurs `---` configure
le tracker, les états, la base SQLite, le clonage et les limites de l’agent.
Le Markdown suivant est le prompt de chaque issue : ses variables `.issue.*`
sont interprétées par **Sortie**, après le rendu chezmoi.

`.chezmoidata/sortie.yaml` définit le dépôt, les chemins, le port et l’entrée
gopass. Le fichier rendu contient le jeton et doit rester en mode `0600`.
Éditer le template, pas le fichier rendu ; éviter d’afficher un diff contenant
le jeton. L’interface Web n’a pas d’authentification et reste sur localhost.

```sh
chezmoi apply --source "$PWD" ~/.config/sortie
sortie validate ~/.config/sortie/WORKFLOW.md
sortie --dry-run ~/.config/sortie/WORKFLOW.md
systemctl --user status sortie.service
journalctl --user -u sortie.service -f
```

Le dry-run interroge GitHub sans distribuer de ticket. Pour suspendre
l’orchestration : `systemctl --user stop sortie.service` ; pour reprendre :
`systemctl --user start sortie.service`. Redémarrer le service après un
changement du port ou de l’unité.

## Plusieurs dépôts

Sortie charge un fichier de workflow par processus. Ici, une seule instance
surveille `tdesaules/chez-moi`. Pour ajouter un dépôt, on peut mutualiser le
template chezmoi et rendre un fichier par dépôt : projet GitHub, URL et branche
de clonage, labels, prompt et droits adaptés. Lancer chaque fichier avec sa
propre instance systemd, sa base SQLite, sa racine de workspaces et son port.
Le binaire OpenCode et les skills globales peuvent rester communs.
