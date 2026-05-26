# Commit Message Generator

![works with git hooks](https://img.shields.io/badge/works%20with-git%20hooks-blue)

CLI Python qui lit le diff Git stagé, l'envoie à OpenAI et propose un message au format Conventional Commits. L'utilisateur peut accepter, modifier ou régénérer la proposition.

Ce projet sert à apprendre les bases utiles d'un outil LLM réel : `subprocess`, Git CLI, prompts structurés, limitation de contexte et packaging Python.

## Installation

Depuis GitHub, pour utiliser l'outil dans n'importe quel autre repo :

```bash
python -m pip install git+https://github.com/idrissdev-130/commit-message-generator.git
```

Puis, dans le repo où tu veux générer des messages de commit :

```bash
commit-msg-gen suggest
commit-msg-gen install-hook
```

Pour développer ce projet en local :

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

Sur PowerShell :

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

Crée ensuite un fichier `.env` à partir de `.env.example` :

```env
OPENAI_API_KEY=sk-your-api-key
OPENAI_MODEL=gpt-4o-mini
```

## Utilisation

Stage d'abord tes changements :

```bash
git add .
commit-msg-gen suggest
```

La commande affiche une proposition, puis demande :

- `a` pour accepter ;
- `e` pour modifier manuellement ;
- `r` pour régénérer avec une instruction ;
- `q` pour quitter.

Pour comprendre le flux sans appeler OpenAI :

```bash
commit-msg-gen suggest --offline --no-interactive
```

## Hook Git

Installe le hook `prepare-commit-msg` :

```bash
commit-msg-gen install-hook
```

Ensuite, lors d'un `git commit`, le hook peut remplir le fichier de message si celui-ci est vide.

Si un hook existe déjà :

```bash
commit-msg-gen install-hook --force
```

## Ce que le code enseigne

### 1. Lire Git depuis Python

`src/commit_msg_generator/git.py` encapsule `git diff --cached` avec `subprocess.run`. Le code vérifie aussi que le dossier courant est bien un dépôt Git et remonte une erreur claire quand rien n'est stagé.

### 2. Gérer les longs diffs

`src/commit_msg_generator/diff.py` limite le diff avant l'appel LLM. C'est important parce qu'un modèle ne peut pas recevoir un contexte infini : il faut choisir ce qu'on garde et signaler ce qui a été tronqué.

### 3. Demander une sortie structurée

`src/commit_msg_generator/llm.py` demande à OpenAI un JSON strict :

```json
{
  "type": "feat",
  "scope": "cli",
  "description": "add commit suggestion command",
  "body": "Optional context",
  "breaking_change": null
}
```

Le JSON est ensuite validé et transformé en message Conventional Commit.

### 4. Penser developer experience

`src/commit_msg_generator/cli.py` ne commit pas automatiquement. Il propose d'abord un message, puis laisse l'utilisateur accepter, modifier ou régénérer. C'est plus sûr et plus proche d'un outil que des développeurs peuvent réellement adopter.

## Tests

```bash
pytest
```

Les tests mockent Git et OpenAI pour rester rapides, reproductibles et gratuits.

## Exemple de sortie

Voir `examples/generated-message.txt`.

## Screencast à ajouter

Pour finaliser la présentation GitHub, ajoute une courte vidéo montrant :

1. `git add .`
2. `commit-msg-gen suggest`
3. acceptation ou régénération du message
4. installation du hook Git
