# PyConnectors CLI

PyConnectors inclut une interface en ligne de commande complète pour lister, inspecter, tester et exécuter des connecteurs sans écrire de code.

---

## Installation

La CLI (`typer` + `rich`) est incluse dans les dépendances de base du package. Un simple `uv sync` suffit :

```bash
# Avec uv (recommandé — gère le venv automatiquement)
uv sync

# Avec pip — le venv doit être activé au préalable
source .venv/bin/activate
pip install -e "."
```

> ⚠️ **macOS / Homebrew** : n'utilisez jamais `pip install` sans venv activé. Sur macOS, `pip` pointe vers le Python système (protégé par PEP 668). Vérifiez avec `which pip` — le résultat doit pointer vers `.venv/bin/pip`.

Aucun extra `[cli]` n'est nécessaire.

---

## Commandes disponibles

| Commande | Description |
|---|---|
| `pyconnectors list` | Liste tous les connecteurs enregistrés |
| `pyconnectors inspect <name>` | Affiche la doc et la signature d'un connecteur |
| `pyconnectors test <name>` | Teste l'instanciation d'un connecteur |
| `pyconnectors run <config.json>` | Exécute un connecteur depuis un fichier JSON |

---

## Référence des commandes

### `list` — Lister les connecteurs

```bash
pyconnectors list
```

Affiche un tableau avec le nom d'enregistrement, la classe et la description de chaque connecteur disponible.

```
                         Available Connectors
┏━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Name                 ┃ Class              ┃ Description                    ┃
┡━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ database.sqlite      │ SQLiteConnector    │ SQLite Connector using stdlib. │
│ http.rest            │ RestConnector      │ REST API Connector using …     │
│ …                    │ …                  │ …                              │
└──────────────────────┴────────────────────┴────────────────────────────────┘
```

---

### `inspect` — Inspecter un connecteur

```bash
pyconnectors inspect <name>
```

**Exemples :**

```bash
pyconnectors inspect http.rest
pyconnectors inspect database.postgresql
pyconnectors inspect email.smtp
```

Affiche :
- La description complète (docstring de la classe)
- La signature exacte de la méthode `execute()`

---

### `test` — Tester un connecteur

```bash
pyconnectors test <name>
```

**Exemples :**

```bash
pyconnectors test database.sqlite
pyconnectors test http.rest
```

Vérifie que le connecteur peut être **instancié** (dépendances disponibles, classe enregistrée). Ne teste pas la connectivité réseau (pour cela, utilisez l'API Python `factory.test_connector()`).

---

### `run` — Exécuter depuis un fichier JSON

```bash
pyconnectors run <chemin/vers/config.json>
```

Le fichier JSON doit contenir un champ `connector_name` dans `params`, ainsi que les arguments d'exécution :

```json
{
  "name": "Mon connecteur SQLite",
  "params": {
    "connector_name": "database.sqlite",
    "db_path": "/tmp/test.db",
    "execute_args": [],
    "execute_kwargs": {
      "query": "SELECT sqlite_version()"
    }
  }
}
```

```bash
pyconnectors run config/sqlite_test.json
```

---

## Raccourcis — utiliser `con` au lieu de `pyconnectors`

Le `pyproject.toml` définit **deux scripts** pointant vers le même entrypoint :

```toml
[project.scripts]
pyconnectors = "pyconnectors.cli.app:app"
con           = "pyconnectors.cli.app:app"
```

Après `uv sync`, les deux binaires sont générés dans le venv.

---

## Rendre `con` disponible globalement (sans `uv run`)

Pour appeler `con list` ou `pyconnectors list` depuis **n'importe quel répertoire** sans préfixer `uv run`, ajoutez ces alias dans votre `~/.zshrc` (ou `~/.bashrc`) :

```zsh
# ~/.zshrc

# PyConnectors shortcuts — utilisables depuis n'importe quel dossier
alias pyconnectors='uv run --project /chemin/vers/pyconnectors pyconnectors'
alias con='uv run --project /chemin/vers/pyconnectors pyconnectors'
```

> Remplacez `/chemin/vers/pyconnectors` par le chemin absolu vers le dossier contenant `pyproject.toml`.

Rechargez votre shell :

```bash
source ~/.zshrc
```

Vérification :

```bash
con list
con inspect http.rest
con test database.sqlite
```

---

## Pourquoi des alias plutôt que le PATH ?

Le binaire `.venv/bin/con` utilise le shebang du venv (`#!/path/to/.venv/bin/python`). Si vous ajoutez `.venv/bin` au `PATH` directement, le binaire trouvera Python mais pas les dépendances installées dans le venv — sauf si `typer` et `rich` ont été installés via `uv sync --extra cli` **dans ce venv**.

L'alias `uv run --project` est plus robuste : il résout automatiquement l'environnement correct quel que soit le répertoire courant.

---

## Autocomplétion

Typer supporte l'autocomplétion shell native :

```bash
# Installer la complétion (zsh)
pyconnectors --install-completion

# Afficher la complétion sans l'installer
pyconnectors --show-completion
```

---

## Voir aussi

- [Quickstart](quickstart.md) — utilisation Python de l'API
- [Architecture](architecture.md) — structure interne du framework
- [Contributing](contributing.md) — créer ses propres connecteurs
