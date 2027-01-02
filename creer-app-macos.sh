#!/bin/bash
# Kaolu Orchestrator sur le Mac : crée (ou recrée) « Kaolu Orchestrator.app » dans ~/Applications (ou le dossier donné
# en argument), avec son icône. Ensuite : un double-clic, ou la garder dans le Dock.
# - L'application est une copie de l'Electron installé par npm install (node_modules/electron), renommée : son nom, son
#   identifiant (local.kaona.orchestrator) et son icône, puis signée localement (signature ad hoc, rien n'est envoyé). Elle ne contient pas le cockpit : elle charge electron/main.js de CE dossier, qui reste la seule source.
# - Rien n'est téléchargé ici : npm install (fait avant, ou par ce script s'il manque) télécharge Electron et vérifie son
#   archive.
# - node-pty : son spawn-helper doit être exécutable (une copie ou une archive peut perdre ce droit) ; ce script le rétablit.
#   Sur le Mac, node-pty passe par son PTY Unix : ni conpty.dll ni ConPTY.
# - Après un npm install (nouvelle version d'Electron), relancer ce script : l'application est recréée.
# Usage : bash creer-app-macos.sh [dossier de destination]
set -euo pipefail

if [ "$(uname -s)" != "Darwin" ]; then
  echo "Ce script est pour macOS. Sous Windows : creer-raccourci.vbs (ou npm run shortcut)." >&2
  exit 1
fi

ICI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
DESTINATION="${1:-$HOME/Applications}"
NOM="Kaolu Orchestrator"
APPLI="$DESTINATION/$NOM.app"
IDENTIFIANT="local.kaona.orchestrator"

# Node.js 22.12 ou plus : le serveur local du cockpit tourne sous le Node du système (pas celui d'Electron).
NODE=""
for c in /opt/homebrew/bin/node /usr/local/bin/node "$HOME/.volta/bin/node" "$HOME/.local/bin/node" "$(command -v node || true)"; do
  if [ -n "$c" ] && [ -x "$c" ]; then NODE="$c"; break; fi
done
if [ -z "$NODE" ]; then
  echo "Node.js introuvable : installe Node.js 22.12 ou plus (par exemple : brew install node), puis relance ce script." >&2
  exit 1
fi
if ! "$NODE" -e 'const [a, b] = process.versions.node.split(".").map(Number); process.exit(a > 22 || (a === 22 && b >= 12) ? 0 : 1)'; then
  echo "Node.js $("$NODE" -v) trouvé ($NODE) : il faut la version 22.12 ou plus (Electron 45 l'exige)." >&2
  exit 1
fi

# Dépendances (node-pty, ws, Electron) : npm install, seulement s'il n'a pas encore été fait.
if [ ! -d "$ICI/node_modules/electron" ] || [ ! -d "$ICI/node_modules/node-pty" ]; then
  echo "[kaolu] npm install dans $ICI…"
  (cd "$ICI" && PATH="$(dirname "$NODE"):$PATH" npm install)
fi

ELECTRON="$ICI/node_modules/electron/dist/Electron.app"
if [ ! -x "$ELECTRON/Contents/MacOS/Electron" ]; then
  echo "Electron absent de $ELECTRON : relance « npm install » dans $ICI." >&2
  exit 1
fi

# spawn-helper de node-pty : exécutable (sinon aucun terminal intégré ne s'ouvre).
for archi in arm64 x64; do
  if [ -f "$ICI/node_modules/node-pty/prebuilds/darwin-$archi/spawn-helper" ]; then
    chmod +x "$ICI/node_modules/node-pty/prebuilds/darwin-$archi/spawn-helper"
  fi
done

# Copie d'Electron, recréée à chaque fois (jamais une ancienne copie à moitié à jour).
mkdir -p "$DESTINATION"
if [ -e "$APPLI" ]; then rm -rf "$APPLI"; fi
cp -R "$ELECTRON" "$APPLI"

# Le cockpit : un point d'entrée qui charge electron/main.js de ce dossier (chemin écrit en JSON, guillemets échappés).
APP="$APPLI/Contents/Resources/app"
mkdir -p "$APP"
"$NODE" -e '
  const fs = require("fs");
  const [app, main, node] = process.argv.slice(1);
  fs.writeFileSync(`${app}/package.json`, JSON.stringify({ name: "kaolu-orchestrator", productName: "Kaolu Orchestrator", version: "1.0.0", private: true, main: "index.js" }, null, 2) + "\n");
  fs.writeFileSync(`${app}/index.js`, `"use strict";\n// Point d entree de Kaolu Orchestrator.app : le cockpit reste dans son dossier.\n// Application ouverte depuis le Finder ou le Dock : pas de PATH du shell. Le Node trouvé à la création de cette application\n// (nvm, fnm, asdf, mise, Homebrew…) est transmis à electron/politique.js (trouverNode) et ajouté au PATH des sessions.\nif (!process.env.KAONA_NODE) process.env.KAONA_NODE = ${JSON.stringify(node)};\nrequire(${JSON.stringify(main)});\n`);
' "$APP" "$ICI/electron/main.js" "$NODE"

# Nom, identifiant et icône de l'application.
PLIST="$APPLI/Contents/Info.plist"
PB=/usr/libexec/PlistBuddy
"$PB" -c "Set :CFBundleName \"$NOM\"" "$PLIST"
"$PB" -c "Set :CFBundleDisplayName \"$NOM\"" "$PLIST" 2>/dev/null || "$PB" -c "Add :CFBundleDisplayName string \"$NOM\"" "$PLIST"
"$PB" -c "Set :CFBundleIdentifier $IDENTIFIANT" "$PLIST"
"$PB" -c "Set :CFBundleIconFile orchestrateur.icns" "$PLIST" 2>/dev/null || "$PB" -c "Add :CFBundleIconFile string orchestrateur.icns" "$PLIST"
"$PB" -c "Delete :CFBundleIconName" "$PLIST" 2>/dev/null || true

# Icône : electron/icone-mac.png (1024 px, grille d'Apple : coins arrondis sur un corps de 824 px centré, comme les autres
# icônes du Dock ; voir scripts/kaolu-icons.py), convertie par les outils du Mac (sips, iconutil).
JEU="$(mktemp -d)/orchestrateur.iconset"
mkdir -p "$JEU"
for taille in 16 32 128 256 512; do
  sips -z "$taille" "$taille" "$ICI/electron/icone-mac.png" --out "$JEU/icon_${taille}x${taille}.png" >/dev/null
  double=$((taille * 2))
  if [ "$double" -le 1024 ]; then
    sips -z "$double" "$double" "$ICI/electron/icone-mac.png" --out "$JEU/icon_${taille}x${taille}@2x.png" >/dev/null
  fi
done
iconutil -c icns "$JEU" -o "$APPLI/Contents/Resources/orchestrateur.icns"
rm -rf "$(dirname "$JEU")"

# Signature ad hoc (locale) : le Mac à puce Apple refuse une application modifiée sans signature valide.
codesign --force --deep --sign - "$APPLI" >/dev/null 2>&1 || echo "[kaolu] signature ad hoc impossible : l'application peut demander une autorisation au premier lancement."
# Le Finder relit l'icône.
touch "$APPLI"

echo "Application créée : $APPLI"
echo "Lancer : open \"$APPLI\"   (ou double-clic ; clic droit sur l'icône du Dock > Options > Garder dans le Dock)"
