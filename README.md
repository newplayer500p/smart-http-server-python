# Smart HTTP Server

Serveur HTTP Python moderne avec upload de fichiers, drag & drop et interface élégante.

## ✨ Fonctionnalités

- 📤 **Upload de fichiers** - Glissez-déposez ou cliquez pour uploader plusieurs fichiers
- 🎨 **Double vue** - Basculez entre affichage grille et liste
- 🌓 **Mode sombre** - Thème automatique avec préférence sauvegardée
- 🖼️ **Vignettes** - Aperçu automatique pour les images
- 📊 **Progression en temps réel** - Suivi visuel de l'upload
- 🔍 **Recherche instantanée** - Filtrez les fichiers en temps réel
- ↕️ **Tri intelligent** - Triez par nom, type, taille ou date
- 📱 **Design responsive** - Fonctionne sur mobile et desktop
- 🌐 **Accès réseau** - Partagez sur votre réseau local
- 🚀 **Léger** - Aucune dépendance externe

## 📋 Prérequis

- Python 3.6 ou supérieur
- Aucune dépendance externe requise !

### Installer Python

Si vous n'avez pas Python installé :

1. Téléchargez depuis [python.org](https://www.python.org/downloads/)
2. **Important** : Cochez "Add Python to PATH" lors de l'installation
3. Vérifiez l'installation :
   ```bash
   python --version
   ```

## 🚀 Installation rapide

1. **Clonez ou téléchargez** le projet :
   ```bash
   git clone https://github.com/votre-username/smart-http-server.git
   cd smart-http-server
   ```

2. **Rendez les scripts exécutables** (macOS/Linux uniquement) :
   ```bash
   chmod +x server.sh
   ```

3. **⭐ Ajoutez au PATH (FORTEMENT RECOMMANDÉ)** :
   
   Cela vous permettra de lancer `server` depuis n'importe quel dossier !
   
   ### Windows
   
   1. Copiez le chemin complet du dossier (ex: `C:\Users\VotreNom\smart-http-server`)
   2. Recherchez **"Variables d'environnement"** dans le menu Démarrer
   3. Cliquez sur **"Modifier les variables d'environnement pour votre compte"**
   4. Dans "Variables utilisateur", sélectionnez **"Path"** et cliquez sur **"Modifier"**
   5. Cliquez sur **"Nouveau"** et collez le chemin du dossier
   6. Cliquez sur **"OK"** pour tout fermer
   7. **Redémarrez votre terminal** pour appliquer les changements
   
   ### macOS / Linux
   
   1. Ouvrez votre fichier de configuration shell :
      ```bash
      # Pour bash
      nano ~/.bashrc
      
      # Pour zsh (macOS récent)
      nano ~/.zshrc
      ```
   
   2. Ajoutez cette ligne à la fin (remplacez le chemin) :
      ```bash
      export PATH="$PATH:/chemin/vers/smart-http-server"
      ```
   
   3. Sauvegardez (Ctrl+O, Entrée, Ctrl+X pour nano)
   
   4. Rechargez la configuration :
      ```bash
      source ~/.bashrc  # ou source ~/.zshrc
      ```
   
   ### ✅ Vérification
   
   Après l'ajout au PATH, testez dans un **nouveau terminal** :
   
   ```bash
   # Naviguez vers n'importe quel dossier
   cd ~/Documents
   
   # Lancez le serveur directement !
   server          # Windows: server.bat, macOS/Linux: server.sh
   ```
   
   Si ça fonctionne, vous pouvez maintenant lancer le serveur depuis n'importe où ! 🎉

## 💻 Utilisation

### Démarrage rapide

> 💡 **Astuce** : Si vous avez ajouté le dossier au PATH, vous pouvez lancer le serveur depuis n'importe quel répertoire !

**Windows (CMD)** :
```cmd
server.bat
```

**Windows (PowerShell)** :
```powershell
.\server.ps1
```

**macOS / Linux** :
```bash
./server.sh
```

**Ou directement avec Python** :
```bash
python smart_server_with_upload.py
```

Par défaut, le serveur démarre sur `http://localhost:5000` et sert le répertoire courant.

### Exemples d'utilisation

```bash
# Port personnalisé
server 8080

# Répertoire spécifique
server 5000 /chemin/vers/dossier

# Localhost uniquement (pas d'accès réseau)
python smart_server_with_upload.py --bind-local

# Toujours afficher la liste des fichiers
python smart_server_with_upload.py --force-listing
```

## 🎯 Fonctionnalités avancées

### Navigation intelligente

Lorsque vous accédez à un répertoire :

- **Comportement par défaut** : Affiche `index.html` s'il existe, sinon liste les fichiers
- **Forcer la liste** : Ajoutez `?view=list` à l'URL
  ```
  http://localhost:5000/mon-dossier/?view=list
  ```
- **Forcer index.html** : Ajoutez `?view=app` à l'URL
  ```
  http://localhost:5000/mon-dossier/?view=app
  ```

### Upload de fichiers

1. Cliquez sur "Uploader des fichiers" ou glissez-déposez
2. Sélectionnez un ou plusieurs fichiers
3. Cliquez sur "📤 Uploader"
4. Suivez la progression en temps réel

### Raccourcis clavier

- **Recherche** : Commencez à taper pour filtrer
- **Thème** : Cliquez sur 🌙/☀️ pour changer de thème

## ⚙️ Options de ligne de commande

| Option            | Description                                                    | Défaut            |
|-------------------|----------------------------------------------------------------|-------------------|
| `port`            | Port d'écoute du serveur                                       | `5000`            |
| `--dir`           | Répertoire à servir                                            | `.` (courant)     |
| `--force-listing` | Toujours afficher la liste, même si `index.html` existe        | Désactivé         |
| `--bind-local`    | N'accepter que les connexions localhost (pas d'accès réseau)   | Désactivé         |

### Exemples complets

```bash
# Servir le dossier Documents sur le port 8080
python smart_server_with_upload.py 8080 --dir ~/Documents

# Serveur local uniquement, toujours en mode liste
python smart_server_with_upload.py --bind-local --force-listing

# Partage sur le réseau local
python smart_server_with_upload.py 5000 --dir /chemin/vers/partage
```

## 🛠️ Cas d'usage typiques

Grâce à l'ajout au PATH, vous pouvez utiliser le serveur de manière très flexible :

### Scénario 1 : Servir un projet web
```bash
cd /chemin/vers/mon-site-web
server
# Visitez http://localhost:5000
```

### Scénario 2 : Partager rapidement des fichiers
```bash
cd ~/Documents/Presentations
server 8080
# Partagez http://votre-ip:8080 avec vos collègues
```

### Scénario 3 : Zone de drop temporaire
```bash
cd ~/Downloads/temp
server --dir .
# Les autres peuvent uploader des fichiers directement
```

### Scénario 4 : Serveur de développement
```bash
cd ~/projets/mon-app
server 3000
# Travaillez avec vos fichiers locaux
```

## 🔒 Sécurité

⚠️ **Important** : Ce serveur est conçu pour un usage **sur réseau local uniquement**.

- Ne l'exposez **jamais** directement à Internet sans mesures de sécurité appropriées
- Aucune authentification n'est requise par défaut
- Tous les utilisateurs du réseau local peuvent uploader des fichiers

### Configuration du pare-feu

Pour permettre l'accès depuis d'autres appareils :

**Windows (PowerShell Admin)** :
```powershell
New-NetFirewallRule -DisplayName "Python HTTP Server" -Direction Inbound -Protocol TCP -LocalPort 5000 -Action Allow
```

**Linux (UFW)** :
```bash
sudo ufw allow 5000/tcp
```

**macOS** :
Le pare-feu macOS autorise généralement les serveurs locaux par défaut.

## 🛠️ Ajout au PATH (Optionnel)

Pour lancer le serveur depuis n'importe où :

### Windows

1. Recherchez "Variables d'environnement"
2. Éditez la variable "Path"
3. Ajoutez le chemin du dossier du serveur
4. Redémarrez votre terminal

### macOS / Linux

Ajoutez à `~/.bashrc`, `~/.zshrc` ou `~/.profile` :

```bash
export PATH="$PATH:/chemin/vers/smart-http-server"
```

Puis rechargez :
```bash
source ~/.bashrc  # ou ~/.zshrc
```

---

> 🎯 **Pourquoi c'est fortement recommandé ?**
> 
> Sans ajout au PATH :
> ```bash
> cd /chemin/complet/vers/smart-http-server
> ./server.sh
> ```
> 
> Avec ajout au PATH :
> ```bash
> cd n'importe/quel/dossier
> server
> ```
> 
> **Vous gagnez un temps fou !** 🚀

---

## 🎨 Captures d'écran

*(Ajoutez ici des screenshots de l'interface)*

## 📝 License

MIT License - Voir le fichier `LICENSE` pour plus de détails.

## 🤝 Contribution

Les contributions sont les bienvenues ! N'hésitez pas à :

- 🐛 Signaler des bugs
- 💡 Proposer des fonctionnalités
- 🔧 Soumettre des pull requests

## 📧 Support

Si vous rencontrez des problèmes, ouvrez une issue sur GitHub.

---
