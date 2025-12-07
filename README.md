# Smart HTTP Server

Un serveur de fichiers statiques simple, multiplateforme et "intelligent" écrit en Python. Ce serveur est idéal pour le développement web local, le partage de fichiers sur un réseau local ou toute autre tâche nécessitant un serveur HTTP rapide et facile à utiliser.

## Prérequis

Pour utiliser ce serveur, vous devez avoir Python installé sur votre système.

1.  **Installer Python**:
    *   Si vous ne l'avez pas, téléchargez la dernière version de Python depuis le [site officiel de Python](https://www.python.org/downloads/).
    *   Pendant l'installation, **cochez la case "Add Python to PATH"** ou "Ajouter Python au PATH". C'est une étape très importante.

2.  **Vérifier l'installation**:
    *   Ouvrez un terminal (Command Prompt, PowerShell, ou Terminal sur macOS/Linux) et tapez :
        ```bash
        python --version
        ```
    *   Si Python est correctement installé, vous verrez la version s'afficher.

## Installation

1.  **Téléchargez ou clonez les fichiers** de ce projet dans un dossier sur votre ordinateur. Par exemple, `C:\Users\VotreNom\Documents\MonServeur`.

2.  **(Optionnel mais recommandé) Ajouter le dossier au PATH**:
    *   Ajouter le dossier du serveur à votre PATH vous permet de lancer le serveur depuis n'importe quel emplacement de votre terminal.
    *   **Windows**:
        1.  Recherchez "Modifier les variables d'environnement pour votre compte".
        2.  Dans la section "Variables utilisateur", sélectionnez "Path" et cliquez sur "Modifier".
        3.  Cliquez sur "Nouveau" et ajoutez le chemin complet du dossier où vous avez placé les fichiers du serveur (ex: `C:\Users\VotreNom\Documents\MonServeur`).
    *   **macOS/Linux**:
        1.  Ouvrez votre fichier de configuration de shell (ex: `~/.bashrc`, `~/.zshrc`, ou `~/.profile`).
        2.  Ajoutez la ligne suivante à la fin du fichier, en remplaçant `/chemin/vers/votre/serveur` par le chemin réel :
            ```bash
            export PATH="$PATH:/chemin/vers/votre/serveur"
            ```
        3.  Sauvegardez le fichier et redémarrez votre terminal ou exécutez `source ~/.bashrc` (ou le nom de votre fichier).

## Utilisation

Ouvrez un terminal et utilisez la commande correspondant à votre système d'exploitation.

*   **Windows (CMD)**:
    ```cmd
    server.bat
    ```
*   **Windows (PowerShell)**:
    ```powershell
    .\server.ps1
    ```
*   **macOS / Linux**:
    ```bash
    server.sh
    ```
    *(Si vous obtenez une erreur de permission, exécutez d'abord `chmod +x server`)*

Par défaut, le serveur démarre sur le port `5000` et sert les fichiers du répertoire courant. Vous pouvez ouvrir votre navigateur et visiter `http://localhost:5000`.

### Exemples

*   **Servir sur un port différent (ex: 8080)**:
    ```bash
    server 8080
    ```

*   **Servir un répertoire spécifique**:
    ```bash
    server 5000 /chemin/vers/votre/site-web
    ```
    *(Si le port n'est pas spécifié, le premier argument est traité comme le répertoire et le port par défaut `5000` est utilisé)*

## Fonctionnalités "Intelligentes"

Lorsque vous naviguez vers un répertoire :

*   **Comportement par défaut**: S'il existe un fichier `index.html` dans le répertoire, il sera affiché. Sinon, une liste des fichiers et dossiers sera affichée.
*   **Forcer l'affichage de la liste**: Ajoutez `?view=list` à l'URL.
    *   Exemple: `http://localhost:5000/mon-dossier/?view=list`
*   **Forcer l'affichage de `index.html`**: Ajoutez `?view=app` à l'URL.
    *   Exemple: `http://localhost:5000/mon-dossier/?view=app`

## Options de Ligne de Commande

| Option         | Alias | Description                                                                 |
|----------------|-------|-----------------------------------------------------------------------------|
| `port`         |       | (Positionnel) Spécifie le port sur lequel écouter. Défaut: `5000`.           |
| `dir`          |       | (Positionnel) Spécifie le répertoire à servir. Défaut: répertoire courant. |
| `--force-listing`| `-f`  | Toujours afficher la liste des fichiers, même si `index.html` existe.       |
| `--bind-local` |       | N'accepter les connexions que depuis localhost (127.0.0.1).                 |

