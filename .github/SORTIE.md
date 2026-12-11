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
3. Le premier commit du checkout ouvre une PR draft vers `main` sous
   `tdesaules-sortie-bot[bot]`. Le hook `post-commit` envoie les commits suivants
   sur la même branche. La PR contient `Closes #<issue>` et son lien est publié
   sur l’issue. La WebUI locale permet de suivre le travail en cours.
4. Pour préciser le besoin, commenter l’issue : les commentaires admissibles
   sont lus au tour suivant. Après les tests, le worker publie son résumé,
   rend la PR prête à relire et remet l’issue à `sortie-review`. Les remarques
   de ligne soumises via **Request changes** peuvent déclencher une correction
   sur la même PR. Un commentaire libre de PR ne déclenche pas cette réaction.
5. Relire puis fusionner sur GitHub si les vérifications passent. La fusion dans
   `main` ferme l’issue liée ; l’agent ne fusionne ni ne pousse vers `main`.

### Identités GitHub

Le tracker conserve son jeton gopass pour le polling et les labels ; la
publication utilise une autre identité, l’App. `sortie-publish` lit sa clé PEM
multiligne dans gopass à chaque opération et signe en mémoire. Même lorsque
l’App est installée sur tout le compte, chaque jeton d’installation demandé est
limité au seul dépôt configuré. Le publisher ne stocke pas ce jeton dans Git.
L’entrée gopass doit être accessible au compte du service (clé AGE disponible).
Le préfixe de branche est une restriction du publisher, pas une permission
GitHub. Les règles de protection de `main` sont gérées sur GitHub.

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
