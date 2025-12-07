import os
import io
import html
import urllib
import argparse
import sys
import signal
import threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlsplit, parse_qs
from datetime import datetime


class SmartHandler(SimpleHTTPRequestHandler):
    server_version = "SmartHTTP/0.3"

    def do_POST(self):
        """Handle file uploads"""
        content_type = self.headers.get('Content-Type', '')
        
        if not content_type.startswith('multipart/form-data'):
            self.send_error(400, "Bad Request: Expected multipart/form-data")
            return
        
        try:
            # Extract boundary
            boundary = content_type.split('boundary=')[-1].strip()
            boundary_bytes = ('--' + boundary).encode()
            end_boundary_bytes = ('--' + boundary + '--').encode()
            
            # Read body
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length)
            
            # Get current directory
            path = self.translate_path(self.path)
            if not os.path.isdir(path):
                self.send_error(404, "Directory not found")
                return
            
            uploaded_files = []
            
            # Split by boundary
            parts = body.split(boundary_bytes)
            
            for part in parts:
                if not part or part == b'--\r\n' or part == b'--':
                    continue
                
                # Find the double newline that separates headers from content
                header_end = part.find(b'\r\n\r\n')
                if header_end == -1:
                    continue
                
                headers = part[:header_end].decode('utf-8', errors='ignore')
                content = part[header_end+4:]  # Skip \r\n\r\n
                
                # Remove trailing \r\n
                if content.endswith(b'\r\n'):
                    content = content[:-2]
                
                # Check if this part has a filename
                if 'filename=' in headers:
                    # Extract filename
                    filename = None
                    for line in headers.split('\r\n'):
                        if 'Content-Disposition' in line and 'filename=' in line:
                            # Parse filename
                            parts_disp = line.split(';')
                            for p in parts_disp:
                                p = p.strip()
                                if p.startswith('filename='):
                                    filename = p.split('=', 1)[1].strip('"')
                                    break
                            break
                    
                    if filename:
                        # Secure filename
                        filename = os.path.basename(filename)
                        filepath = os.path.join(path, filename)
                        
                        # Handle duplicates
                        counter = 1
                        base, ext = os.path.splitext(filename)
                        while os.path.exists(filepath):
                            filename = f"{base}_{counter}{ext}"
                            filepath = os.path.join(path, filename)
                            counter += 1
                        
                        # Save file
                        with open(filepath, 'wb') as f:
                            f.write(content)
                        
                        uploaded_files.append(filename)
                        print(f"Uploaded: {filename} ({len(content)} bytes)")
            
            # Redirect back
            self.send_response(303)
            self.send_header('Location', self.path)
            self.end_headers()
            
        except Exception as e:
            print(f"Upload error: {e}")
            import traceback
            traceback.print_exc()
            self.send_error(500, f"Internal Server Error: {str(e)}")

    def list_directory(self, path):
        """Return a BytesIO containing styled HTML directory listing with upload."""
        try:
            names = os.listdir(path)
        except OSError:
            self.send_error(404, "No permission to list directory")
            return None
        names.sort(key=lambda a: a.lower())

        displaypath = html.escape(urllib.parse.unquote(self.path))

        # Count files and folders
        files_count = sum(1 for n in names if os.path.isfile(os.path.join(path, n)))
        dirs_count = sum(1 for n in names if os.path.isdir(os.path.join(path, n)))

        lines = []
        lines.append(f'<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Index of {displaypath}</title>')
        lines.append('''<style>
:root {
  --bg: #f8fafc;
  --fg: #0f172a;
  --card: #fff;
  --border: #e2e8f0;
  --hover: #f1f5f9;
  --accent: #3b82f6;
  --accent-hover: #2563eb;
  --text-muted: #64748b;
  --shadow: rgba(15, 23, 42, 0.08);
  --navbar-bg: #ffffff;
  --navbar-shadow: 0 2px 8px rgba(15, 23, 42, 0.1);
  --success: #10b981;
  --danger: #ef4444;
}
[data-theme="dark"] {
  --bg: #0f172a;
  --fg: #f1f5f9;
  --card: #1e293b;
  --border: #334155;
  --hover: #293548;
  --accent: #60a5fa;
  --accent-hover: #3b82f6;
  --text-muted: #94a3b8;
  --shadow: rgba(0, 0, 0, 0.3);
  --navbar-bg: #1e293b;
  --navbar-shadow: 0 2px 8px rgba(0, 0, 0, 0.3);
  --success: #34d399;
  --danger: #f87171;
}
* { margin:0; padding:0; box-sizing:border-box }
body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
  background: var(--bg);
  color: var(--fg);
  transition: background 0.2s, color 0.2s;
  padding-top: 70px;
}

/* Navigation Bar */
.navbar {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  background: var(--navbar-bg);
  border-bottom: 1px solid var(--border);
  box-shadow: var(--navbar-shadow);
  z-index: 1000;
  transition: all 0.2s;
}
.nav-container {
  max-width: 1400px;
  margin: 0 auto;
  padding: 0.75rem 1rem;
  display: flex;
  align-items: center;
  gap: 0.75rem;
  flex-wrap: nowrap;
}
.nav-left {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  flex: 1;
  min-width: 0;
  overflow: hidden;
}
.back-btn {
  padding: 0.5rem 0.9rem;
  border: 1px solid var(--border);
  background: var(--card);
  color: var(--fg);
  border-radius: 8px;
  cursor: pointer;
  font-size: 0.9rem;
  transition: all 0.15s;
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  text-decoration: none;
  font-weight: 500;
  white-space: nowrap;
  flex-shrink: 0;
}
.back-btn:hover {
  background: var(--hover);
  border-color: var(--accent);
  transform: translateX(-2px);
}
.nav-title {
  font-size: 1.1rem;
  font-weight: 700;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.nav-title-full { display: none; }
.nav-title-short { display: inline; }
.nav-right {
  display: flex;
  gap: 0.5rem;
  align-items: center;
  flex-shrink: 0;
}

.container { max-width: 1200px; margin: 0 auto; padding: 1rem }

.btn {
  padding: 0.5rem 0.9rem;
  border: 1px solid var(--border);
  background: var(--card);
  color: var(--fg);
  border-radius: 8px;
  cursor: pointer;
  font-size: 0.9rem;
  transition: all 0.15s;
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  font-weight: 500;
  white-space: nowrap;
}
.btn:hover { background: var(--hover); border-color: var(--accent) }
.btn.active { background: var(--accent); color: white; border-color: var(--accent) }
.btn.success { background: var(--success); color: white; border-color: var(--success) }
.btn.success:hover { opacity: 0.9; }

.theme-btn {
  padding: 0.5rem;
  width: 38px;
  height: 38px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.1rem;
  gap: 0;
}

/* Upload Area */
.upload-section {
  margin-bottom: 1rem;
}
.upload-toggle {
  width: 100%;
  background: var(--card);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 0.75rem 1rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
  cursor: pointer;
  transition: all 0.2s;
  font-weight: 500;
}
.upload-toggle:hover {
  background: var(--hover);
  border-color: var(--accent);
}
.upload-toggle-text {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}
.upload-area {
  background: var(--card);
  border: 2px dashed var(--border);
  border-radius: 10px;
  padding: 1.5rem;
  text-align: center;
  margin-top: 0.75rem;
  cursor: pointer;
  transition: all 0.2s;
  display: none;
}
.upload-area.show {
  display: block;
}
.upload-area:hover {
  border-color: var(--accent);
  background: var(--hover);
}
.upload-area.dragover {
  border-color: var(--accent);
  background: var(--hover);
  transform: scale(1.01);
}
.upload-icon {
  font-size: 2.5rem;
  margin-bottom: 0.5rem;
  display: block;
}
.upload-text {
  font-size: 1rem;
  font-weight: 600;
  margin-bottom: 0.25rem;
}
.upload-hint {
  color: var(--text-muted);
  font-size: 0.85rem;
}
#fileInput {
  display: none;
}
.file-list {
  margin-top: 1rem;
  display: none;
}
.file-list.show {
  display: block;
}
.file-item {
  padding: 0.75rem;
  background: var(--hover);
  border-radius: 8px;
  margin-bottom: 0.5rem;
  display: flex;
  align-items: center;
  gap: 0.75rem;
  transition: all 0.2s;
}
.file-item:hover {
  background: var(--border);
}
.file-item-icon {
  width: 40px;
  height: 40px;
  border-radius: 6px;
  object-fit: cover;
  flex-shrink: 0;
  background: var(--card);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.5rem;
}
.file-item-info {
  flex: 1;
  min-width: 0;
}
.file-item-name {
  font-weight: 500;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  margin-bottom: 0.25rem;
}
.file-item-size {
  font-size: 0.85rem;
  color: var(--text-muted);
}
.file-item-remove {
  background: var(--danger);
  color: white;
  border: none;
  border-radius: 6px;
  padding: 0.4rem 0.6rem;
  cursor: pointer;
  font-size: 0.85rem;
  transition: all 0.15s;
  flex-shrink: 0;
}
.file-item-remove:hover {
  opacity: 0.8;
  transform: scale(1.05);
}
.upload-actions {
  display: none;
  gap: 0.5rem;
  margin-top: 0.75rem;
}
.upload-actions.show {
  display: flex;
}

/* Progress Bar */
.progress-container {
  display: none;
  margin-top: 1rem;
  background: var(--card);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 1rem;
}
.progress-container.show {
  display: block;
}
.progress-text {
  display: flex;
  justify-content: space-between;
  margin-bottom: 0.5rem;
  font-size: 0.9rem;
  font-weight: 500;
}
.progress-bar-bg {
  width: 100%;
  height: 8px;
  background: var(--border);
  border-radius: 10px;
  overflow: hidden;
}
.progress-bar {
  height: 100%;
  background: linear-gradient(90deg, var(--accent), var(--accent-hover));
  border-radius: 10px;
  width: 0%;
  transition: width 0.3s ease;
}

/* Dropdown Sort Menu */
.dropdown {
  position: relative;
  display: inline-block;
}
.dropdown-content {
  display: none;
  position: absolute;
  background: var(--card);
  min-width: 200px;
  box-shadow: 0 4px 12px var(--shadow);
  border: 1px solid var(--border);
  border-radius: 8px;
  z-index: 1001;
  margin-top: 0.5rem;
  overflow: hidden;
  right: 0;
}
.dropdown:hover .dropdown-content {
  display: block;
}
.dropdown-content a {
  color: var(--fg);
  padding: 0.75rem 1rem;
  text-decoration: none;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  transition: background 0.15s;
  cursor: pointer;
}
.dropdown-content a:hover {
  background: var(--hover);
}
.dropdown-content .divider {
  height: 1px;
  background: var(--border);
  margin: 0.25rem 0;
}
.dropdown-content .label {
  padding: 0.5rem 1rem;
  font-size: 0.75rem;
  text-transform: uppercase;
  font-weight: 600;
  color: var(--text-muted);
  letter-spacing: 0.5px;
}

.search {
  width: 100%;
  padding: 0.7rem 1rem;
  border: 1px solid var(--border);
  background: var(--card);
  color: var(--fg);
  border-radius: 8px;
  font-size: 0.95rem;
  margin-bottom: 1rem;
  transition: border-color 0.2s;
}
.search:focus {
  outline: none;
  border-color: var(--accent);
}
.stats {
  color: var(--text-muted);
  font-size: 0.9rem;
  margin-bottom: 1rem;
  padding: 0.5rem 0;
}
.stats strong { color: var(--fg) }

/* List View */
.list-view {
  background: var(--card);
  border-radius: 10px;
  overflow: hidden;
  box-shadow: 0 1px 3px var(--shadow);
}
.list-view table { width: 100%; border-collapse: collapse }
.list-view th, .list-view td {
  padding: 0.75rem 1rem;
  text-align: left;
  border-bottom: 1px solid var(--border);
}
.list-view th {
  background: var(--hover);
  font-weight: 600;
  font-size: 0.85rem;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}
.list-view tbody tr:hover { background: var(--hover) }
.list-view a {
  color: var(--accent);
  text-decoration: none;
  font-weight: 500;
}
.list-view a:hover { text-decoration: underline }

/* Grid View */
.grid-view {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
  gap: 1rem;
}
.grid-item {
  background: var(--card);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 1.25rem;
  text-align: center;
  cursor: pointer;
  transition: all 0.2s;
  box-shadow: 0 1px 3px var(--shadow);
}
.grid-item:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px var(--shadow);
  border-color: var(--accent);
}
.grid-icon {
  font-size: 3rem;
  margin-bottom: 0.5rem;
  display: block;
}
.grid-name {
  font-weight: 500;
  color: var(--fg);
  text-decoration: none;
  word-break: break-word;
  display: block;
  margin-bottom: 0.3rem;
}
.grid-meta {
  font-size: 0.8rem;
  color: var(--text-muted);
}

/* Thumbnail specific styling (images) */
.thumb {
  width: 96px;
  height: 96px;
  object-fit: cover;
  border-radius: 8px;
  display: block;
  margin: 0 auto 0.5rem;
  background: linear-gradient(135deg, rgba(0,0,0,0.02), rgba(0,0,0,0.01));
}
.thumb-sm {
  width: 36px;
  height: 36px;
  object-fit: cover;
  border-radius: 6px;
  display: inline-block;
  vertical-align: middle;
  margin-right: 0.6rem;
  background: linear-gradient(135deg, rgba(0,0,0,0.02), rgba(0,0,0,0.01));
}

.hidden { display: none !important }
.small { color: var(--text-muted); font-size: 0.85rem }

/* Responsive */
@media (min-width: 768px) {
  body { padding-top: 80px; }
  .nav-container { padding: 1rem 1.5rem; gap: 1rem; }
  .nav-left { gap: 1rem; }
  .back-btn { padding: 0.6rem 1rem; font-size: 0.95rem; }
  .nav-title { font-size: 1.25rem; }
  .nav-title-full { display: inline; }
  .nav-title-short { display: none; }
  .btn { padding: 0.6rem 1.2rem; font-size: 0.95rem; gap: 0.5rem; }
  .theme-btn { width: 42px; height: 42px; font-size: 1.2rem; }
  .nav-right { gap: 0.75rem; }
  .container { padding: 1.5rem; }
}

@media (max-width: 767px) {
  .grid-view {
    grid-template-columns: repeat(auto-fill, minmax(140px, 1fr));
    gap: 0.75rem;
  }
  .grid-item { padding: 1rem; }
  .grid-icon { font-size: 2.5rem; }
  .list-view th:nth-child(3),
  .list-view td:nth-child(3),
  .list-view th:nth-child(4),
  .list-view td:nth-child(4) {
    display: none;
  }
}
</style>''')
        lines.append('</head><body>')
        
        # Navigation Bar
        parent_path = '../' if self.path != '/' else '#'
        lines.append('<nav class="navbar">')
        lines.append('<div class="nav-container">')
        lines.append('<div class="nav-left">')
        if self.path != '/':
            lines.append(f'<a href="{parent_path}" class="back-btn">← Retour</a>')
        lines.append(f'<div class="nav-title"><span class="nav-title-full">📂 {displaypath}</span><span class="nav-title-short">📂 ...</span></div>')
        lines.append('</div>')
        lines.append('<div class="nav-right">')
        lines.append('<button class="btn active" id="listBtn" onclick="switchView(\'list\')">📋 Liste</button>')
        lines.append('<button class="btn" id="gridBtn" onclick="switchView(\'grid\')">🎨 Grille</button>')
        
        # Sort dropdown
        lines.append('<div class="dropdown">')
        lines.append('<button class="btn">↕️ Trier</button>')
        lines.append('<div class="dropdown-content">')
        lines.append('<div class="label">Trier par</div>')
        lines.append('<a onclick="sortFiles(\'name\')">📝 Nom</a>')
        lines.append('<a onclick="sortFiles(\'type\')">📑 Type</a>')
        lines.append('<a onclick="sortFiles(\'size\')">📊 Taille</a>')
        lines.append('<a onclick="sortFiles(\'date\')">📅 Date</a>')
        lines.append('<div class="divider"></div>')
        lines.append('<div class="label">Ordre</div>')
        lines.append('<a onclick="toggleOrder()"><span id="orderIcon">⬆️</span> <span id="orderText">Croissant</span></a>')
        lines.append('</div></div>')
        
        lines.append('<button class="btn theme-btn" onclick="toggleTheme()" id="themeBtn">🌙</button>')
        lines.append('</div></div></nav>')
        
        lines.append('<div class="container">')
        
        # Upload Section - Compact and collapsible
        lines.append('<div class="upload-section">')
        lines.append('<div class="upload-toggle" onclick="toggleUpload()">')
        lines.append('<span class="upload-toggle-text"><span id="uploadIcon">📤</span> <span>Uploader des fichiers</span></span>')
        lines.append('<span id="uploadChevron">▼</span>')
        lines.append('</div>')
        lines.append('<form id="uploadForm" method="POST" enctype="multipart/form-data">')
        lines.append('<div class="upload-area" id="uploadArea">')
        lines.append('<span class="upload-icon">📤</span>')
        lines.append('<div class="upload-text">Cliquez ou glissez-déposez</div>')
        lines.append('<div class="upload-hint">Fichiers multiples acceptés</div>')
        lines.append('<input type="file" id="fileInput" name="file" multiple onchange="handleFiles(this.files)">')
        lines.append('</div>')
        lines.append('<div class="file-list" id="fileList"></div>')
        lines.append('<div class="upload-actions" id="uploadActions">')
        lines.append('<button type="submit" class="btn success">📤 Uploader (<span id="fileCount">0</span>)</button>')
        lines.append('<button type="button" class="btn" onclick="clearFiles()">✕ Annuler</button>')
        lines.append('</div>')
        lines.append('</form>')
        lines.append('<div class="progress-container" id="progressContainer">')
        lines.append('<div class="progress-text">')
        lines.append('<span id="progressLabel">Upload en cours...</span>')
        lines.append('<span id="progressPercent">0%</span>')
        lines.append('</div>')
        lines.append('<div class="progress-bar-bg"><div class="progress-bar" id="progressBar"></div></div>')
        lines.append('</div>')
        lines.append('</div>')
        
        lines.append(f'<div class="stats">📊 <strong>{dirs_count}</strong> dossier(s) • <strong>{files_count}</strong> fichier(s) • <strong>{len(names)}</strong> total</div>')
        lines.append('<input id="q" class="search" placeholder="🔍 Filtrer les fichiers..." oninput="filterFiles()" />')

        # List view
        lines.append('<div id="listView" class="list-view">')
        lines.append('<table><thead><tr><th>Nom</th><th class="small">Taille</th><th class="small">Type</th><th class="small">Date</th></tr></thead><tbody id="fileTableBody">')
        for name in names:
            fullname = os.path.join(path, name)
            display_name = name + ('/' if os.path.isdir(fullname) else '')
            linkname = urllib.parse.quote(name)
            is_dir = os.path.isdir(fullname)

            image_exts = {'.jpg', '.jpeg', '.png', '.gif', '.svg', '.webp', '.bmp', '.ico'}
            icon_map = {
                '.jpg': '🖼️', '.jpeg': '🖼️', '.png': '🖼️', '.gif': '🖼️', '.svg': '🖼️', '.webp': '🖼️', '.bmp': '🖼️', '.ico': '🖼️',
                '.mp4': '🎬', '.avi': '🎬', '.mov': '🎬', '.mkv': '🎬', '.webm': '🎬', '.flv': '🎬', '.wmv': '🎬',
                '.mp3': '🎵', '.wav': '🎵', '.flac': '🎵', '.aac': '🎵', '.ogg': '🎵', '.m4a': '🎵',
                '.pdf': '📕', '.doc': '📘', '.csv': '📊',
                '.zip': '📦', '.rar': '📦', '.7z': '📦', '.tar': '📦', '.gz': '📦', '.bz2': '📦',
                '.sh': '⚙️', '.bash': '⚙️', '.bat': '⚙️', '.ps1': '⚙️',
                '.exe': '💻', '.msi': '💻', ".deb": '💻', '.rpm':'💻', '.apk': '📱', '.ipa': '📱',
                '.iso': '💿', '.img': '💿',
            }
            
            if is_dir:
                icon_html = '📁'
            else:
                ext = os.path.splitext(name)[1].lower()
                if ext in image_exts:
                    alt = html.escape(name)
                    icon_html = f'<img class="thumb-sm" src="{linkname}" alt="{alt}" loading="lazy" onerror="this.style.display=\'none\'"/>'
                else:
                    icon_html = icon_map.get(ext, '📄')

            try:
                if is_dir:
                    size = '-'
                    size_bytes = 0
                else:
                    bytes_size = os.path.getsize(fullname)
                    size_bytes = bytes_size
                    if bytes_size < 1024:
                        size = f'{bytes_size} B'
                    elif bytes_size < 1024*1024:
                        size = f'{bytes_size/1024:.1f} KB'
                    else:
                        size = f'{bytes_size/(1024*1024):.1f} MB'
            except OSError:
                size = '?'
                size_bytes = 0
                
            try:
                mtime = os.path.getmtime(fullname)
                date_str = datetime.fromtimestamp(mtime).strftime('%Y-%m-%d %H:%M')
            except:
                date_str = '?'
                mtime = 0
                
            kind = 'dossier' if is_dir else os.path.splitext(name)[1].lstrip('.') or 'fichier'
            lines.append(f'<tr class="file-row" data-name="{html.escape(name.lower())}" data-type="{kind}" data-size="{size_bytes}" data-date="{mtime}" data-isdir="{1 if is_dir else 0}"><td>{icon_html} <a href="{linkname}">{html.escape(display_name)}</a></td><td class="small">{size}</td><td class="small">{kind}</td><td class="small">{date_str}</td></tr>')
        lines.append('</tbody></table></div>')

        # Grid view
        lines.append('<div id="gridView" class="grid-view hidden">')
        for name in names:
            fullname = os.path.join(path, name)
            linkname = urllib.parse.quote(name)
            is_dir = os.path.isdir(fullname)

            image_exts = {'.jpg', '.jpeg', '.png', '.gif', '.svg', '.webp', '.bmp', '.ico'}
            icon_map = {
                '.jpg': '🖼️', '.jpeg': '🖼️', '.png': '🖼️', '.gif': '🖼️', '.svg': '🖼️', '.webp': '🖼️', '.bmp': '🖼️', '.ico': '🖼️',
                '.mp4': '🎬', '.avi': '🎬', '.mov': '🎬', '.mkv': '🎬', '.webm': '🎬', '.flv': '🎬', '.wmv': '🎬',
                '.mp3': '🎵', '.wav': '🎵', '.flac': '🎵', '.aac': '🎵', '.ogg': '🎵', '.m4a': '🎵',
                '.pdf': '📕', '.doc': '📘', '.csv': '📊',
                '.zip': '📦', '.rar': '📦', '.7z': '📦', '.tar': '📦', '.gz': '📦', '.bz2': '📦',
                '.sh': '⚙️', '.bash': '⚙️', '.bat': '⚙️', '.ps1': '⚙️',
                '.exe': '💻', '.msi': '💻', ".deb": '💻', '.rpm':'💻', '.apk': '📱', '.ipa': '📱',
                '.iso': '💿', '.img': '💿',
            }
            
            if is_dir:
                icon_html = '📁'
            else:
                ext = os.path.splitext(name)[1].lower()
                if ext in image_exts:
                    alt = html.escape(name)
                    icon_html = f'<img class="thumb" src="{linkname}" alt="{alt}"/>'
                else:
                    icon_html = icon_map.get(ext, '📄')

            try:
                if is_dir:
                    try:
                        items = len(os.listdir(fullname))
                        meta = f'{items} élément(s)'
                    except:
                        meta = 'dossier'
                    size_bytes = 0
                else:
                    bytes_size = os.path.getsize(fullname)
                    size_bytes = bytes_size
                    if bytes_size < 1024:
                        meta = f'{bytes_size} B'
                    elif bytes_size < 1024*1024:
                        meta = f'{bytes_size/1024:.1f} KB'
                    else:
                        meta = f'{bytes_size/(1024*1024):.1f} MB'
            except OSError:
                meta = '?'
                size_bytes = 0
                
            try:
                mtime = os.path.getmtime(fullname)
            except:
                mtime = 0
                
            kind = 'dossier' if is_dir else os.path.splitext(name)[1].lstrip('.') or 'fichier'
            lines.append(f'<div class="grid-item file-row" data-name="{html.escape(name.lower())}" data-type="{kind}" data-size="{size_bytes}" data-date="{mtime}" data-isdir="{1 if is_dir else 0}" onclick="window.location.href=\'{linkname}\'">')
            lines.append(f'<span class="grid-icon">{icon_html}</span>')
            lines.append(f'<span class="grid-name">{html.escape(name)}</span>')
            lines.append(f'<span class="grid-meta">{meta}</span>')
            lines.append('</div>')
        lines.append('</div>')

        lines.append('''<script>
// Theme management
const theme = localStorage.getItem('theme') || 'light';
document.documentElement.setAttribute('data-theme', theme);
updateThemeIcon();

function updateThemeIcon() {
  const current = document.documentElement.getAttribute('data-theme');
  const btn = document.getElementById('themeBtn');
  btn.textContent = current === 'dark' ? '☀️' : '🌙';
}

function toggleTheme() {
  const current = document.documentElement.getAttribute('data-theme');
  const newTheme = current === 'dark' ? 'light' : 'dark';
  document.documentElement.setAttribute('data-theme', newTheme);
  localStorage.setItem('theme', newTheme);
  updateThemeIcon();
}

// Upload Section Toggle
function toggleUpload() {
  const area = document.getElementById('uploadArea');
  const chevron = document.getElementById('uploadChevron');
  const isOpen = area.classList.contains('show');
  
  if (isOpen) {
    area.classList.remove('show');
    chevron.textContent = '▼';
  } else {
    area.classList.add('show');
    chevron.textContent = '▲';
  }
}

// Upload functionality
const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');
const fileList = document.getElementById('fileList');
const uploadActions = document.getElementById('uploadActions');
const uploadForm = document.getElementById('uploadForm');
const progressContainer = document.getElementById('progressContainer');
const progressBar = document.getElementById('progressBar');
const progressPercent = document.getElementById('progressPercent');
const progressLabel = document.getElementById('progressLabel');
const fileCountSpan = document.getElementById('fileCount');

let selectedFiles = [];

// Prevent default drag behaviors
['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
  uploadArea.addEventListener(eventName, preventDefaults, false);
  document.body.addEventListener(eventName, preventDefaults, false);
});

function preventDefaults(e) {
  e.preventDefault();
  e.stopPropagation();
}

// Highlight drop area
['dragenter', 'dragover'].forEach(eventName => {
  uploadArea.addEventListener(eventName, () => {
    uploadArea.classList.add('dragover');
  }, false);
});

['dragleave', 'drop'].forEach(eventName => {
  uploadArea.addEventListener(eventName, () => {
    uploadArea.classList.remove('dragover');
  }, false);
});

// Click to select files
uploadArea.addEventListener('click', (e) => {
  if (e.target.id !== 'fileInput') {
    fileInput.click();
  }
});

// Handle dropped files
uploadArea.addEventListener('drop', (e) => {
  const dt = e.dataTransfer;
  const files = dt.files;
  handleFiles(files);
}, false);

function handleFiles(files) {
  selectedFiles = Array.from(files);
  renderFileList();
}

function renderFileList() {
  fileList.innerHTML = '';
  
  if (selectedFiles.length > 0) {
    fileList.classList.add('show');
    uploadActions.classList.add('show');
    fileCountSpan.textContent = selectedFiles.length;
    
    selectedFiles.forEach((file, index) => {
      const div = document.createElement('div');
      div.className = 'file-item';
      
      const icon = document.createElement('div');
      icon.className = 'file-item-icon';
      
      // Show thumbnail for images
      if (file.type.startsWith('image/')) {
        const img = document.createElement('img');
        img.className = 'file-item-icon';
        const reader = new FileReader();
        reader.onload = (e) => {
          img.src = e.target.result;
        };
        reader.readAsDataURL(file);
        div.appendChild(img);
      } else {
        icon.textContent = getFileIcon(file.name);
        div.appendChild(icon);
      }
      
      const info = document.createElement('div');
      info.className = 'file-item-info';
      info.innerHTML = '<div class="file-item-name" title="' + file.name + '">' + file.name + '</div><div class="file-item-size">' + formatSize(file.size) + '</div>';
      div.appendChild(info);
      
      const removeBtn = document.createElement('button');
      removeBtn.className = 'file-item-remove';
      removeBtn.textContent = '✕';
      removeBtn.onclick = (e) => {
        e.stopPropagation();
        removeFile(index);
      };
      div.appendChild(removeBtn);
      
      fileList.appendChild(div);
    });
  } else {
    fileList.classList.remove('show');
    uploadActions.classList.remove('show');
  }
}

function removeFile(index) {
  selectedFiles.splice(index, 1);
  renderFileList();
}

function clearFiles() {
  selectedFiles = [];
  fileInput.value = '';
  renderFileList();
}

function getFileIcon(filename) {
  const ext = filename.split('.').pop().toLowerCase();
  const icons = {
    'jpg': '🖼️', 'jpeg': '🖼️', 'png': '🖼️', 'gif': '🖼️', 'svg': '🖼️', 'webp': '🖼️',
    'mp4': '🎬', 'avi': '🎬', 'mov': '🎬', 'mkv': '🎬',
    'mp3': '🎵', 'wav': '🎵', 'flac': '🎵',
    'pdf': '📕', 'doc': '📘', 'docx': '📘',
    'zip': '📦', 'rar': '📦', '7z': '📦',
    'txt': '📄', 'md': '📄'
  };
  return icons[ext] || '📄';
}

function formatSize(bytes) {
  if (bytes < 1024) return bytes + ' B';
  if (bytes < 1024*1024) return (bytes/1024).toFixed(1) + ' KB';
  return (bytes/(1024*1024)).toFixed(1) + ' MB';
}

// Handle form submission with progress
uploadForm.addEventListener('submit', function(e) {
  e.preventDefault();
  
  if (selectedFiles.length === 0) return;
  
  const formData = new FormData();
  selectedFiles.forEach(file => {
    formData.append('file', file);
  });
  
  // Show progress
  progressContainer.classList.add('show');
  uploadActions.classList.remove('show');
  progressLabel.textContent = 'Upload de ' + selectedFiles.length + ' fichier(s)...';
  
  const xhr = new XMLHttpRequest();
  
  xhr.upload.addEventListener('progress', (e) => {
    if (e.lengthComputable) {
      const percent = Math.round((e.loaded / e.total) * 100);
      progressBar.style.width = percent + '%';
      progressPercent.textContent = percent + '%';
    }
  });
  
  xhr.addEventListener('load', () => {
    if (xhr.status === 303 || xhr.status === 200) {
      progressLabel.textContent = '✓ Upload terminé !';
      progressBar.style.width = '100%';
      progressPercent.textContent = '100%';
      
      setTimeout(() => {
        window.location.reload();
      }, 800);
    } else {
      progressLabel.textContent = "✗ Erreur d'upload";
      progressBar.style.background = 'var(--danger)';
    }
  });
  
  xhr.addEventListener('error', () => {
    progressLabel.textContent = '✗ Erreur réseau';
    progressBar.style.background = 'var(--danger)';
  });
  
  xhr.open('POST', window.location.pathname);
  xhr.send(formData);
});

// View management
const viewMode = localStorage.getItem('viewMode') || 'list';
if (viewMode === 'grid') switchView('grid');

function switchView(mode) {
  const listView = document.getElementById('listView');
  const gridView = document.getElementById('gridView');
  const listBtn = document.getElementById('listBtn');
  const gridBtn = document.getElementById('gridBtn');
  
  if (mode === 'list') {
    listView.classList.remove('hidden');
    gridView.classList.add('hidden');
    listBtn.classList.add('active');
    gridBtn.classList.remove('active');
  } else {
    listView.classList.add('hidden');
    gridView.classList.remove('hidden');
    listBtn.classList.remove('active');
    gridBtn.classList.add('active');
  }
  
  localStorage.setItem('viewMode', mode);
}

// Sort functionality
let currentSort = localStorage.getItem('sortBy') || 'name';
let isAscending = localStorage.getItem('sortOrder') !== 'desc';

function sortFiles(sortBy) {
  currentSort = sortBy;
  localStorage.setItem('sortBy', sortBy);
  applySorting();
}

function toggleOrder() {
  isAscending = !isAscending;
  localStorage.setItem('sortOrder', isAscending ? 'asc' : 'desc');
  document.getElementById('orderIcon').textContent = isAscending ? '⬆️' : '⬇️';
  document.getElementById('orderText').textContent = isAscending ? 'Croissant' : 'Décroissant';
  applySorting();
}

function applySorting() {
  const rows = Array.from(document.querySelectorAll('#fileTableBody .file-row'));
  const items = Array.from(document.querySelectorAll('#gridView .file-row'));
  
  const sortFunction = (a, b) => {
    const aIsDir = parseInt(a.dataset.isdir);
    const bIsDir = parseInt(b.dataset.isdir);
    
    if (aIsDir !== bIsDir) return bIsDir - aIsDir;
    
    let aVal, bVal;
    switch(currentSort) {
      case 'name':
        aVal = a.dataset.name;
        bVal = b.dataset.name;
        break;
      case 'type':
        aVal = a.dataset.type;
        bVal = b.dataset.type;
        break;
      case 'size':
        aVal = parseFloat(a.dataset.size);
        bVal = parseFloat(b.dataset.size);
        break;
      case 'date':
        aVal = parseFloat(a.dataset.date);
        bVal = parseFloat(b.dataset.date);
        break;
    }
    
    if (currentSort === 'size' || currentSort === 'date') {
      return isAscending ? aVal - bVal : bVal - aVal;
    } else {
      if (aVal < bVal) return isAscending ? -1 : 1;
      if (aVal > bVal) return isAscending ? 1 : -1;
      return 0;
    }
  };
  
  rows.sort(sortFunction);
  items.sort(sortFunction);
  
  const tbody = document.getElementById('fileTableBody');
  const gridView = document.getElementById('gridView');
  
  rows.forEach(row => tbody.appendChild(row));
  items.forEach(item => gridView.appendChild(item));
}

// Filter files
function filterFiles() {
  const q = document.getElementById('q').value.toLowerCase();
  document.querySelectorAll('.file-row').forEach(row => {
    const name = row.getAttribute('data-name');
    row.style.display = name.includes(q) ? '' : 'none';
  });
}

// Initialize
document.getElementById('orderIcon').textContent = isAscending ? '⬆️' : '⬇️';
document.getElementById('orderText').textContent = isAscending ? 'Croissant' : 'Décroissant';
if (currentSort !== 'name') applySorting();
</script>''')
        lines.append('</div></body></html>')

        encoded = '\n'.join(lines).encode('utf-8', 'surrogateescape')
        f = io.BytesIO(encoded)
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        return f

    def do_GET(self):
        parts = urlsplit(self.path)
        qs = parse_qs(parts.query)
        view = qs.get('view', [None])[0]
        path_no_q = parts.path
        fs_path = self.translate_path(path_no_q)

        if path_no_q.endswith('/') or os.path.isdir(fs_path):
            if view == 'list' or getattr(self.server, 'force_listing', False):
                f = self.list_directory(fs_path)
                if f:
                    try:
                        self.copyfile(f, self.wfile)
                    finally:
                        f.close()
                return
            elif view == 'app':
                self.path = path_no_q
                f = super().send_head()
                if f:
                    try:
                        self.copyfile(f, self.wfile)
                    finally:
                        f.close()
                return
            else:
                self.path = path_no_q
                f = super().send_head()
                if f:
                    try:
                        self.copyfile(f, self.wfile)
                    finally:
                        f.close()
                return
        else:
            self.path = path_no_q
            f = super().send_head()
            if f:
                try:
                    self.copyfile(f, self.wfile)
                finally:
                    f.close()

def get_local_ips():
    """Get all local IP addresses"""
    import socket
    ips = []
    
    # Get hostname IP
    try:
        hostname = socket.gethostname()
        ips.append(socket.gethostbyname(hostname))
    except:
        pass
    
    # Get all network interfaces
    try:
        import netifaces
        for interface in netifaces.interfaces():
            addrs = netifaces.ifaddresses(interface)
            if netifaces.AF_INET in addrs:
                for addr in addrs[netifaces.AF_INET]:
                    ip = addr['addr']
                    if not ip.startswith('127.'):
                        ips.append(ip)
    except ImportError:
        # Fallback without netifaces
        pass
    
    return list(set(ips))


def run_server(port=5000, directory='.', force_listing=False, bind_all=True):
    os.chdir(directory)
    addr = ('', port) if bind_all else ('127.0.0.1', port)
    httpd = ThreadingHTTPServer(addr, SmartHandler)
    httpd.force_listing = force_listing
    
    print(f"Serving {os.path.abspath(directory)} on port {port}")
    print("\n📱 Access from:")
    print(f"   Local: http://127.0.0.1:{port}/")
    
    if bind_all:
        ips = get_local_ips()
        for ip in ips:
            print(f"   Network: http://{ip}:{port}/")
    
    print("\n✨ Features:")
    print("   - File upload (drag & drop)")
    print("   - Grid/List view")
    print("   - Dark mode")
    print("\n⚠️  Press Ctrl+C to stop\n")
    
    # Flag to track if we're shutting down
    shutdown_flag = threading.Event()
    
    def signal_handler(sig, frame):
        if not shutdown_flag.is_set():
            shutdown_flag.set()
            print("\n\nStopping server...")
            # Use a thread to shutdown to avoid blocking
            threading.Thread(target=httpd.shutdown, daemon=True).start()
    
    signal.signal(signal.SIGINT, signal_handler)
    if hasattr(signal, 'SIGBREAK'):  # Windows
        signal.signal(signal.SIGBREAK, signal_handler)
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        if not shutdown_flag.is_set():
            print("\n\nStopping server...")
    finally:
        httpd.server_close()
        sys.exit(0)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description="Smart server with file upload support")
    p.add_argument('port', nargs='?', type=int, default=5000, help='Port to serve')
    p.add_argument('--dir', default='.', help='Directory to serve')
    p.add_argument('--force-listing', action='store_true', help='Always show listing')
    p.add_argument('--bind-local', action='store_true', help='Bind to localhost only')
    args = p.parse_args()
    run_server(port=args.port, directory=args.dir, force_listing=args.force_listing, bind_all=not args.bind_local)