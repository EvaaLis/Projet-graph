# Prompt de contexte pour IA web (ChatGPT, claude.ai, …)

> À coller UNE fois en début de conversation (ou dans les instructions d'un « Projet »),
> suivi du contenu de `doc/contexte_cours.md`. Inutile avec Claude Code (il lit CLAUDE.md tout seul).

---

Tu m'aides sur un projet universitaire (FPMs, cours Graphes & Optimisation Combinatoire). Réponds en français.

**Problème** : Qubit Allocation vu comme une permutation partielle. Trouver une liste ordonnée de n entiers deux à deux distincts dans {0..m-1} (n ≤ m) qui minimise `fitness(mapping)`. `mapping[i] = p` place le qubit virtuel i sur le qubit physique p. La fitness est une boîte noire coûteuse (~0,1–1 s) : profondeur du circuit quantique après routage Qiskit (ajout de SWAP quand une CNOT relie deux qubits non voisins sur la machine). Ce n'est pas exactement de l'association de graphes pondérée car les interactions varient dans le temps.

**Instances** (n, m, meilleure connue) : 1 (12,16,31) · 2 (16,16,59 opt) · 3 (10,16,108) · 4 (19,20,30) · 5 (12,20,308) · 6 (14,20,25) · 7 (20,27,22 opt) · 8 (20,27,17) · 9 (25,27,36).

**Code** : Python, `qiskit==1.2.4` imposé. `source.py` fourni, interdit de le modifier ; on écrit dans `StudentCode.py` après « A vous de jouer ! ». On dispose de `fitness(mapping)`, `n`, `m`, `circuit` (QuantumCircuit Qiskit), `backend` (avec `backend.coupling_map`).

**Attendu** : une métaheuristique, de préférence vue en cours (liste ci-dessous). Sortie : fichier texte `solution… coût`, ex. `1 0 2 53`.

**Règles** : limiter le nombre d'appels à fitness (cache), graine fixée, solutions toujours valides, code simple et commenté. Dis quelle méthode du cours tu utilises.

**Méthodes vues en cours** :
(coller ici le contenu de doc/contexte_cours.md)
