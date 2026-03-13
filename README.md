# PyConnectors

**A universal framework for external service connectors.**

PyConnectors est une bibliothèque Python légère, modulaire, typée et extensible conçue pour standardiser les connexions aux services externes (APIs, bases de données, stockage, email, réseaux sociaux, etc.).

> **v0.2.0** — CLI incluse par défaut · 40+ connecteurs · Logging structuré · Auth centralisée

---

## Sommaire

- [PyConnectors](#pyconnectors)
  - [Sommaire](#sommaire)
  - [Fonctionnalités](#fonctionnalités)
  - [📦 Installation](#-installation)
    - [Prérequis](#prérequis)
    - [Avec `uv` *(recommandé)*](#avec-uv-recommandé)
    - [Avec `pip`](#avec-pip)
    - [💡 Qu'est-ce que `pip install -e "."` ?](#-quest-ce-que-pip-install--e--)
    - [Avec des connecteurs spécifiques](#avec-des-connecteurs-spécifiques)
    - [Via PyPI *(à venir)*](#via-pypi-à-venir)
    - [Raccourcis `con` et `pyconnectors`](#raccourcis-con-et-pyconnectors)
  - [Démarrage rapide](#démarrage-rapide)
    - [API statique (simple)](#api-statique-simple)
    - [API instance avec logging](#api-instance-avec-logging)
  - [Configuration](#configuration)
  - [Auth Headers](#auth-headers)
  - [Logging](#logging)
  - [CLI](#cli)
  - [Créer un connecteur](#créer-un-connecteur)
  - [Connecteurs disponibles](#connecteurs-disponibles)
  - [Structure du projet](#structure-du-projet)
  - [Développement](#développement)
    - [Setup](#setup)
    - [Commandes `make`](#commandes-make)
    - [Tests](#tests)
  - [Documentation](#documentation)
  - [License](#license)

---

## Fonctionnalités

| Fonctionnalité | Description |
|---|---|
| **0 dépendance core** | Le cœur du framework n'utilise que la stdlib Python |
| **Typage strict** | Entièrement typé avec `dataclasses` et `typing`, compatible `mypy` |
| **Hooks & Middleware** | Exécuter de la logique avant, après ou en cas d'erreur |
| **Résultats standardisés** | Chaque connecteur retourne un `ConnectorResult` uniforme |
| **Auth centralisée** | `build_auth_headers()` — API Key, Bearer, Basic, OAuth2 |
| **Logging structuré** | Ring-buffer en mémoire, sortie JSONL, callback support |
| **Secrets séparés** | `ConnectorConfig` distingue `params` (public) et `secrets` (exclu de la sérialisation) |
| **Lifecycle** | Suivi du statut (`active`, `inactive`, `error`) et du compteur d'utilisation |
| **Exceptions enrichies** | Hiérarchie granulaire avec héritage mixte (`KeyError`, `TimeoutError`…) |
| **Extensible** | Créez vos propres connecteurs avec `@connector` |
| **CLI incluse** | `con list`, `con inspect`, `con test`, `con run` — incluse par défaut |

---

## 📦 Installation

### Prérequis

- Python **3.10+** (recommandé : 3.11+)
- [`uv`](https://docs.astral.sh/uv/) (recommandé) ou `pip`
- Dépendances optionnelles selon les connecteurs utilisés (ex : `psycopg` pour PostgreSQL, `boto3` pour S3…)

---

### Avec `uv` *(recommandé)*

```bash
# 1. Cloner le dépôt
git clone https://github.com/tawounfouet/pyconnectors.git
cd pyconnectors

# 2. Installer le package avec la CLI (incluse par défaut)
uv sync

# 3. Installer avec les dépendances de développement
uv sync --extra dev

# 4. Installer avec des connecteurs spécifiques
uv sync --extra postgresql --extra s3 --extra mongodb

# 5. Vérifier l'installation
uv run con --help
```

---

### Avec `pip`

> ⚠️ **macOS / Homebrew** : le venv créé par `uv` **ne contient pas `pip`**. De plus, le `pip` système est protégé ([PEP 668](https://peps.python.org/pep-0668/)). Utilisez **`uv pip`** à la place — c'est l'équivalent direct de `pip` mais branché sur le venv `uv`.

```bash
git clone https://github.com/tawounfouet/pyconnectors.git
cd pyconnectors

# 1. Créer le venv et installer (recommandé avec uv)
uv sync

# 2. Vérifier que uv pip installe bien dans le venv
uv pip list | grep pyconnectors
# → pyconnectors  0.2.0  /chemin/vers/pyconnectors (editable)

# 3. Mode éditable explicite (équivalent de pip install -e ".")
uv pip install -e "."

# 4. Avec les dépendances de développement
uv pip install -e ".[dev]"

# 5. Avec des connecteurs spécifiques
uv pip install -e ".[dev,postgresql,s3,mongodb]"

# 6. Vérifier l'installation
uv run con --help
```

> 💡 **Règle simple** : remplacez mentalement `pip` par `uv pip` dans tout projet géré avec `uv`. Les deux ont exactement la même syntaxe.

---

### 💡 Qu'est-ce que `pip install -e "."` ?

Le flag `-e` signifie **editable** (mode éditable). C'est l'équivalent d'un lien symbolique entre votre code source et l'environnement Python.

> ⚠️ Cette commande doit **toujours** être exécutée avec `uv pip` dans un projet géré par `uv`, jamais avec le `pip` système.

**Sans `-e`** (installation classique) :
```bash
uv pip install "."
# → Copie le code dans .venv/lib/pythonX.Y/site-packages/
# → Toute modification du code source nécessite une réinstallation
```

**Avec `-e`** (mode éditable) :
```bash
uv pip install -e "."
# → Crée un lien .pth vers votre dossier src/ dans site-packages
# → Toute modification du code source est immédiatement prise en compte
# → Indispensable pour le développement
```

En pratique, après `uv pip install -e "."` :
- Vous modifiez `src/pyconnectors/factory.py` → la modification est **active immédiatement**, sans réinstaller
- Les commandes `con` et `pyconnectors` pointent vers votre code local
- Le package apparaît comme `pyconnectors (editable)` dans `uv pip list`

**Avec `uv sync`, le mode éditable est activé automatiquement** — `uv pip install -e "."` n'est utile que si vous gérez manuellement l'installation.

---

### Avec des connecteurs spécifiques

```bash
# Bases de données
uv pip install -e ".[postgresql]"
uv pip install -e ".[mysql]"
uv pip install -e ".[mongodb]"
uv pip install -e ".[redis]"

# Stockage cloud
uv pip install -e ".[s3]"
uv pip install -e ".[gcs]"
uv pip install -e ".[azure_blob]"

# Combiné
uv pip install -e ".[postgresql,s3,mongodb]"

# Tout + dev
uv pip install -e ".[dev,postgresql,s3,mongodb,auth,payment]"
```

---

### Via PyPI *(à venir)*

```bash
pip install pyconnectors                              # core + CLI
pip install "pyconnectors[postgresql,s3]"             # avec connecteurs spécifiques
pip install "pyconnectors[postgresql,s3,mongodb]"     # combiné
```

---

### Raccourcis `con` et `pyconnectors`

Après installation, les deux commandes sont disponibles dans le venv. Pour les utiliser **depuis n'importe quel dossier** sans `uv run`, ajoutez ces alias dans `~/.zshrc` :

```zsh
# ~/.zshrc
alias con='uv run --project /chemin/vers/pyconnectors con'
alias pyconnectors='uv run --project /chemin/vers/pyconnectors pyconnectors'
```

```bash
source ~/.zshrc

# Vérification
con --help
con list
```

→ Guide complet des raccourcis CLI : [`docs/cli.md`](docs/cli.md)

---

## Démarrage rapide

### API statique (simple)

```python
from pyconnectors.config import ConnectorConfig
from pyconnectors.factory import ConnectorFactory

# Configuration découplée de la logique
config = ConnectorConfig(params={"base_url": "https://api.github.com"})

# Instanciation via le registry
http = ConnectorFactory.create("http.rest", config=config)

# Exécution safe — capture exceptions et durée
result = http.safe_execute("GET", "https://api.github.com/users/octocat")

if result.success:
    print(f"Récupéré en {result.duration:.2f}s")
    print(result.data)
else:
    print(f"Erreur : {result.error}")
```

### API instance avec logging

```python
from pyconnectors import ConnectorConfig, ConnectorFactory, ConnectorLogger

# Logger vers fichier + mémoire
logger = ConnectorLogger(log_file="logs/connectors.jsonl")

# Factory avec logging injecté
factory = ConnectorFactory(connector_logger=logger)

# Config avec secrets séparés
config = ConnectorConfig(
    name="GitHub API",
    params={"base_url": "https://api.github.com"},
    secrets={"bearer_token": "ghp_xxx"},
    auth_method="bearer",
)

# Exécution avec logging automatique
result = factory.execute("http.rest", config, method="GET", url="https://api.github.com/user")

# Test de connectivité
ok, msg = factory.test_connector("http.rest", config)
print(msg)  # ✅ Connection OK

# Filtrer les logs en erreur
print(logger.filter(success=False))
```

---

## Configuration

`ConnectorConfig` est un `dataclass` pur (0 dépendance). Il supporte plusieurs sources :

```python
from pyconnectors import ConnectorConfig

# Depuis un dictionnaire
config = ConnectorConfig(
    name="Mon API",
    params={"base_url": "https://example.com", "timeout": 30},
    secrets={"api_key": "sk_live_xxx"},   # exclu de la sérialisation par défaut
    auth_method="api_key",
    tags=["production", "critical"],
)

# Depuis un fichier JSON
config = ConnectorConfig.from_json_file("config/api.json")

# Depuis des variables d'environnement (préfixe)
# MYAPI_NAME="Mon API" MYAPI_SECRETS='{"bearer_token":"xxx"}' MYAPI_AUTH_METHOD="bearer"
config = ConnectorConfig.from_env("MYAPI_")

# Sérialisation (secrets exclus par défaut)
config.to_json("out.json")
d = config.to_dict()                      # sans secrets
d = config.to_dict(include_secrets=True)  # avec secrets

# Lifecycle
config.mark_active()
config.mark_error()
config.mark_inactive()
config.increment_usage()
print(config.usage_count)
```

---

## Auth Headers

```python
from pyconnectors import build_auth_headers

# Bearer Token
headers = build_auth_headers("bearer", {"bearer_token": "tok123"})
# → {'Authorization': 'Bearer tok123'}

# API Key (header personnalisable)
headers = build_auth_headers("api_key", {"api_key": "k", "api_key_header": "X-Token"})
# → {'X-Token': 'k'}

# Basic Auth
headers = build_auth_headers("basic", {"username": "user", "password": "pass"})
# → {'Authorization': 'Basic dXNlcjpwYXNz'}

# OAuth2 (client credentials)
headers = build_auth_headers("oauth2", {
    "token_url": "https://auth.example.com/token",
    "client_id": "id",
    "client_secret": "secret",
})
# → {'Authorization': 'Bearer <access_token>'}
```

---

## Logging

```python
from pyconnectors import ConnectorLogger

# Ring-buffer de 500 entrées + fichier JSONL
logger = ConnectorLogger(max_entries=500, log_file="logs/run.jsonl")

# Callback personnalisé
logger = ConnectorLogger(callback=lambda entry: print(entry.to_dict()))

# Filtrage
errors = logger.filter(success=False)
by_connector = logger.filter(connector_name="http.rest")

# Accès direct
for entry in logger.entries:
    print(entry.to_json())

logger.clear()
```

---

## CLI

La CLI est incluse par défaut avec `uv sync`. Deux commandes sont disponibles : `pyconnectors` et le raccourci `con`.

```bash
con list                        # Lister tous les connecteurs (nom, classe, description)
con inspect http.rest           # Inspecter un connecteur (doc + signature execute)
con test database.sqlite        # Tester l'instanciation d'un connecteur
con run config/my_config.json   # Exécuter depuis un fichier JSON
```

> **Configurer le raccourci `con` globalement** : voir [`docs/cli.md`](docs/cli.md).

---

## Créer un connecteur

```python
from pyconnectors.base import BaseConnector
from pyconnectors.registry import connector

@connector("my.service")
class MyServiceConnector(BaseConnector):
    """Connecteur vers Mon Service API."""

    def execute(self, endpoint: str, payload: dict | None = None) -> dict:
        headers = self.get_auth_headers()     # API key / Bearer / Basic / OAuth2
        config = self.get_merged_config()     # params fusionnés avec secrets
        # ... logique métier ...
        return {"status": "ok", "endpoint": endpoint}

    def test_connection(self) -> tuple[bool, str]:
        """Health-check léger."""
        return True, "✅ Connected to My Service"
```

Puis :
1. Ajouter l'import dans `src/pyconnectors/cli/commands/list.py`
2. Ajouter la dépendance optionnelle dans `pyproject.toml` si besoin

→ Guide complet : [`docs/contributing.md`](docs/contributing.md)

---

## Connecteurs disponibles

| Catégorie | Connecteurs | Extra |
|---|---|---|
| **Auth** | `auth.jwt`, `auth.oauth2`, `auth.oidc`, `auth.saml` | `auth` |
| **Database** | `database.postgresql`, `database.mysql`, `database.mongodb`, `database.redis`, `database.sqlite` | `postgresql` / `mysql` / `mongodb` / `redis` |
| **Email** | `email.smtp`, `email.imap`, `email.pop3`, `email.gmail`, `email.outlook`, `email.yahoo`, `email.ses`, `email.mailgun`, `email.mailersend`, `email.resend`, `email.brevo`, `email.mailchimp` | `s3` (SES) |
| **HTTP** | `http.rest`, `http.oauth2` | — |
| **Storage** | `storage.s3`, `storage.gcs`, `storage.azure_blob`, `storage.adls`, `storage.cloudinary`, `storage.minio`, `storage.digitalocean`, `storage.hetzner`, `storage.ovh` | `s3` / `gcs` / `azure_blob` / `adls` / `cloudinary` |
| **Social** | `social.slack`, `social.twitter`, `social.facebook`, `social.instagram`, `social.linkedin`, `social.whatsapp`, `social.tiktok` | — |
| **Payment** | `payment.stripe`, `payment.paypal` | `payment` |
| **Fitness** | `fitness.strava` | — |

```bash
# Voir la liste complète avec descriptions
con list
```

---

## Structure du projet

```
pyconnectors/
├── src/pyconnectors/
│   ├── __init__.py          # Exports publics
│   ├── base.py              # BaseConnector (ABC)
│   ├── config.py            # ConnectorConfig (dataclass)
│   ├── factory.py           # ConnectorFactory (stateless + stateful)
│   ├── registry.py          # ConnectorRegistry + @connector decorator
│   ├── result.py            # ConnectorResult
│   ├── auth.py              # build_auth_headers()
│   ├── logger.py            # ConnectorLogger, LogEntry
│   ├── exceptions.py        # Hiérarchie d'exceptions
│   ├── cli/                 # CLI typer (list, inspect, test, run)
│   ├── connectors/          # 40+ connecteurs built-in
│   └── contrib/             # Intégrations Django / FastAPI
├── tests/                   # 107 tests pytest
├── docs/                    # Documentation détaillée
├── examples/                # 13 exemples commentés
├── pyproject.toml
├── Makefile
└── CHANGELOG.md
```

---

## Développement

### Setup

```bash
git clone <repo>
cd pyconnectors

# Avec uv (recommandé) — CLI déjà incluse
uv sync --extra dev

# Avec uv pip (équivalent pip mais dans le venv uv)
uv pip install -e ".[dev]"
```

### Commandes `make`

```bash
make install   # Installe le projet et les dépendances dev
make test      # Lance pytest
make lint      # Ruff + Mypy
make format    # Black
make check     # format + lint + test (à lancer avant chaque PR)
make clean     # Supprime __pycache__, .pyc, caches
```

### Tests

```bash
# Tous les tests
uv run pytest

# Avec couverture
uv run pytest --cov=src/pyconnectors

# Un fichier spécifique
uv run pytest tests/test_config.py -v
```

**107 tests · 0 dépendances externes pour le core · < 0.5s**

---

## Documentation

| Document | Contenu |
|---|---|
| [`docs/quickstart.md`](docs/quickstart.md) | Démarrage rapide, installation, hooks |
| [`docs/examples.md`](docs/examples.md) | Guide complet des 13 exemples (`examples/`) |
| [`docs/cli.md`](docs/cli.md) | Référence CLI complète, raccourcis shell |
| [`docs/architecture.md`](docs/architecture.md) | Architecture interne, patterns |
| [`docs/contributing.md`](docs/contributing.md) | Guide pour créer un nouveau connecteur |
| [`docs/connectors/`](docs/connectors/) | Documentation par catégorie de connecteur |
| [`examples/`](examples/) | 13 exemples commentés (HTTP, DB, email, S3, OAuth2…) |
| [`CHANGELOG.md`](CHANGELOG.md) | Historique des versions |

---

## License

MIT License
