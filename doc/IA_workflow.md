# Utiliser l'IA sur ce projet (sans gaspiller de tokens)

## Le principe
On ne recolle **jamais** le contexte à la main et on ne fait **jamais** relire les PDF à chaque prompt.
Le contexte est stocké une fois pour toutes dans des fichiers Markdown courts, chargés automatiquement :

| Fichier | Chargé quand | Contenu | Taille cible |
|---|---|---|---|
| `CLAUDE.md` (racine) | **Automatiquement**, à chaque session Claude Code | Problème, contraintes, pièges, règles de travail | < 100 lignes |
| `doc/contexte_cours.md` | Automatiquement (importé via `@` dans CLAUDE.md) | Méthodes vues en cours, 1 ligne chacune | < 80 lignes |
| `CLAUDE.local.md` (racine, non versionné) | Automatiquement, seulement pour toi | Préférences perso (« explique-moi pas à pas », etc.) | quelques lignes |
| `doc/prompt.md` | Jamais automatiquement | Contexte prêt à copier-coller pour une IA **web** (ChatGPT, claude.ai…) | — |
| `doc/Cours/*.pdf` | Seulement si on le demande explicitement | Sources brutes | (gros !) |

Pourquoi c'est économe :
- Un PDF de slides = des milliers de tokens (et les images coûtent cher). Son résumé dans `contexte_cours.md` = ~3 lignes.
- Claude Code met en cache le préfixe de la conversation (CLAUDE.md inclus) : le relire à chaque message coûte très peu.
- L'IA lit le **code** à la demande (seulement les fichiers utiles), pas besoin de le coller.

## Au quotidien (Claude Code, dans VS Code ou le terminal)
1. Ouvrir le dossier `Projet-graph/` (pour que `CLAUDE.md` soit trouvé).
2. Écrire des prompts courts : le contexte est déjà là.
   - ✅ « Implémente un recuit simulé avec voisinage swap pour l'instance 1. »
   - ❌ « Voici mon projet, c'est un problème de qubit allocation où… » (déjà dans CLAUDE.md)
3. Une tâche = une conversation. Changer de sujet → `/clear` (repart avec CLAUDE.md seulement, historique vidé = moins de tokens).
4. Conversation longue → `/compact` pour la résumer.
5. Une décision durable (ex. « on garde le voisinage swap+insertion », « nom du fichier de rendu confirmé ») → l'ajouter à `CLAUDE.md` (ou dire à Claude « ajoute ça au CLAUDE.md »).
6. Instruction ponctuelle en plus du contexte → la mettre directement dans le prompt, pas dans les fichiers.

## Remplir `doc/contexte_cours.md` (une seule fois par PDF)
Faire **un PDF par conversation** (puis `/clear`), avec un prompt du type :

```
Lis doc/Cours/TEAMS-META-Partie1.pdf et complète doc/contexte_cours.md :
une ligne par méthode/algo (nom — idée clé — utilité pour notre problème de permutation partielle).
Max 10 lignes ajoutées. Mets à jour le tableau "Statut des sources". Ne touche pas au reste.
```

Ordre conseillé (le plus utile au projet d'abord) : métaheuristiques (`TEAMS-META-*`, `metaheurisitque.pdf`) → affectation/flots (`TEAMS-MCGT-…`, `TEAMS-OC-TSP-AP`) → Branch & Bound → le reste.
Relire le résultat : c'est ce que l'IA croira avoir été vu en cours.

## Utiliser une IA web (ChatGPT, claude.ai, Gemini…)
Elles ne lisent pas `CLAUDE.md`. Deux options :
- **Projet / instructions personnalisées** : coller une fois `doc/prompt.md` + `doc/contexte_cours.md` dans les instructions du projet (ChatGPT Projects, Claude Projects). Ensuite prompts courts.
- Sinon, coller `doc/prompt.md` en début de conversation (une fois par conversation, pas à chaque message).

## Travail en équipe
- `CLAUDE.md`, `doc/contexte_cours.md`, `doc/prompt.md` sont **versionnés** : toute l'équipe a le même contexte. Les modifier comme du code (commit + message clair).
- Préférences perso → `CLAUDE.local.md` (déjà dans `.gitignore`).
- Garder ces fichiers courts : si ça grossit, déplacer le détail dans un fichier de `doc/` et ne laisser qu'un pointeur.
