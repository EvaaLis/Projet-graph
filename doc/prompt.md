# Travailler avec une IA sur ce projet

## Avec Claude Code (VS Code ou terminal)

Le contexte se charge tout seul : `CLAUDE.md` (racine), qui importe `doc/contexte_cours.md`. Inutile de recoller le projet ou de faire relire les PDF.

- Ouvrir le dossier `Projet-graph/` pour que `CLAUDE.md` soit trouvé.
- Prompts courts : « Teste l'amélioration 1a de pistes.md sur les instances 8 et 9 ».
- Une tâche = une conversation ; `/clear` pour changer de sujet, `/compact` si la conversation devient longue.
- Une décision durable (méthode retenue, nom du fichier de rendu…) → l'écrire dans `CLAUDE.md` ou dans [progression.md](progression.md).
- Préférences personnelles → `CLAUDE.local.md` (non versionné).
- Les PDF du cours (`doc/Cours2/`) ne sont relus que sur demande explicite.

## Avec une IA web (ChatGPT, claude.ai…)

Elle ne lit pas `CLAUDE.md`. Coller **une fois** en début de conversation, ou dans les instructions d'un « Projet », le texte ci-dessous, suivi du contenu de [contexte_cours.md](contexte_cours.md).

---

Tu m'aides sur un projet universitaire (FPMs, cours Graphes & Optimisation Combinatoire). Réponds en français.

**Problème** : Qubit Allocation vu comme une permutation partielle. Trouver une liste ordonnée de n entiers deux à deux distincts dans {0..m-1} (n ≤ m) qui minimise `fitness(mapping)`. `mapping[i] = p` place le qubit virtuel i sur le qubit physique p. La fitness est une boîte noire (~0,04–0,2 s par appel) : profondeur du circuit après routage Qiskit, qui ajoute des SWAP quand deux qubits liés par une CNOT ne sont pas voisins. **Elle est bruitée** : la graine de Qiskit n'est pas fixée, donc un même placement peut donner des profondeurs différentes. Ce n'est pas exactement de l'association de graphes pondérée, car les interactions varient dans le temps.

**Instances** (n, m, meilleure connue du prof) : 1 (12,16,31) · 2 (16,16,59 opt) · 3 (10,16,113 ; SABRE 108) · 4 (19,20,30) · 5 (12,20,308) · 6 (14,20,25) · 7 (20,27,22 opt) · 8 (20,27,17) · 9 (25,27,36).

**Code** : Python, `qiskit==1.2.4` imposé. `source.py` est fourni et ne doit pas être modifié ; on écrit dans `StudentCode.py` après « A vous de jouer ! ». On dispose de `fitness(mapping)`, `n`, `m`, `circuit` (QuantumCircuit Qiskit), `backend` (avec `backend.coupling_map`).

**Attendu** : une métaheuristique, de préférence vue en cours (liste ci-dessous). Rendu : fichier `Groupe7_Challenge_k.txt` contenant la solution puis son coût, ex. `1 0 2 53`.

**Règles** : limiter et compter les appels à fitness (cache), graine fixée, solutions toujours valides, code simple et commenté, pas de placements trouvés lors de lancements précédents réinjectés dans l'algorithme. Dis quelle méthode du cours tu utilises.

**Méthodes vues en cours** : (coller ici le contenu de doc/contexte_cours.md)
