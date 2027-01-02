<p align="center">
  <img src="public/icone.png" alt="Kaolu Orchestrator" width="112" height="112">
</p>

<h1 align="center">Kaolu Orchestrator</h1>

<p align="center">
  Run several Claude Code sessions side by side, planned by a web orchestrator. Local only.
</p>

<p align="center">
  <img alt="Windows | macOS" src="https://img.shields.io/badge/platform-Windows%20%7C%20macOS-2b2b2b?style=flat-square">
  <img alt="Node.js 22.12+" src="https://img.shields.io/badge/node-%E2%89%A5%2022.12-2b2b2b?style=flat-square">
  <img alt="Electron 45" src="https://img.shields.io/badge/electron-45-2b2b2b?style=flat-square">
  <img alt="Local server on 127.0.0.1" src="https://img.shields.io/badge/server-127.0.0.1%20only-2b2b2b?style=flat-square">
  <a href="LICENSE"><img alt="GPL-3.0 license" src="https://img.shields.io/badge/license-GPL--3.0-2b2b2b?style=flat-square"></a>
</p>

| Home: review the batch, then launch | Tasks: orders and repositories |
| --- | --- |
| ![Home tab with three task cards to review](docs/screenshots/home.png) | ![Tasks tab with personal orders and repository status](docs/screenshots/tasks.png) |
| **Settings: repositories and accounts** | **Settings: updates** |
| ![Settings dialog with repositories and Claude Code accounts](docs/screenshots/settings.png) | ![Settings, Updates section with a new version found on origin](docs/screenshots/updates.png) |

<sub>Screenshots taken with demo data only: fictional repositories, accounts and orders.</sub>

---

A local desktop cockpit (Windows and macOS) for running several **Claude Code CLI** sessions side by side, with a
**web orchestrator** (Gemini Web by default, any https chat works) that plans the work as small tasks you review and
launch with one click.

- Everything runs on your machine: a local server on `127.0.0.1`, an Electron window, built-in terminals.
- It uses **your own Claude Code CLI login**. No API key, no password, nothing about your account is stored by the app.
  An optional *API-key account* reads its key from a local file that you create yourself (see
  [API-key accounts](#api-key-accounts)); the key never goes into `config.json`, the UI or the logs.
- The web orchestrator is only opened in your default browser. The app never talks to it: you copy and paste.

> Version française plus bas : [Français](#français).

---

## Install (3 steps)

### 1. Prerequisites

| | |
| --- | --- |
| **Node.js 22.12 or newer** | Windows: installer from <https://nodejs.org>. macOS: `brew install node` ([Homebrew](https://brew.sh)) or the installer from nodejs.org. Check with `node -v`. |
| **Git** | Your projects must be Git repositories. |
| **Claude Code CLI, signed in** | Install it (see Anthropic's Claude Code docs), then run `claude` once in a terminal and sign in with `/login`. |
| A web chat account (optional) | Gemini Web by default. Any https chat works as the "web orchestrator". |

### 2. Get the code and install

```bash
git clone https://github.com/kaona-ya/kaolu-orchestrator.git
cd kaolu-orchestrator
npm install
```

`npm install` also downloads the Electron desktop runtime and the native terminal module (`node-pty`).

### 3. Start

```bash
npm start
```

Or without a terminal:

- **Windows:** double-click `start-windows.vbs`. To get a shortcut, run `npm run shortcut` (or double-click
  `creer-raccourci.vbs`): it creates `Kaolu Orchestrator.lnk` in the folder **and on your Desktop**. Right-click it,
  then *Pin to taskbar*.
- **macOS:** double-click `start-macos.command`. The first time, macOS may block it: right-click it, choose *Open*,
  then *Open* again. If the file isn't executable after a download, run `chmod +x start-macos.command`.
  `npm run app:mac` builds `~/Applications/Kaolu Orchestrator.app` for the Dock and Launchpad.

---

## First launch: Settings

Nothing has to be edited by hand. On the first launch **Settings** opens by itself.

1. **Claude Code**: the top line says whether the `claude` CLI was found.
2. **Repositories**: click *Add a repository* and fill in these fields.
   - **Name**: what the cards show.
   - **Id**: short, lowercase. It's what the web orchestrator writes in its batches.
   - **Folder**: an absolute path, or `~/…`. It must be a Git repository.
   - **Default model**: `opus`, `sonnet` or `haiku`.
   - **Effort**.
   - **Worktree**: `Yes` runs each session in its own git worktree.
   - You can edit or remove a repository at any time. Removing it never touches the folder on disk.
3. **Claude Code accounts** (optional).
   - The **default account** is your usual CLI login (`~/.claude`).
   - To use a second subscription, *Add an account* with a short folder name, such as `work`. The app then uses
     `~/.claude-work` through `CLAUDE_CONFIG_DIR`.
   - Copy the **sign-in command** shown under the account and run it once in a terminal. Then sign in inside Claude
     Code with `/login`.
   - The app never runs that command and never reads anything from the account folder.
   - To bill a session to an Anthropic API key instead of a subscription, tick *API-key account* when you add the
     account. See [API-key accounts](#api-key-accounts).
4. **Models**: `opus`, `sonnet` and `haiku` are built in. You can add a custom model alias that your account can use;
   it is passed to `claude --model`.
5. **Language**: Français / English. It switches live. **Theme**: Dark (default) or Light, applied at once to the whole
   cockpit, terminals included. The same page shows the **local address** (`127.0.0.1:<port>`, a new port at each
   launch, this computer only).
6. **Web orchestrator address**: `https://` only. The default is <https://gemini.google.com/app>. A Skill's URL (formerly a Gem) works too.
7. **Optional modules**: *Coordination document* (off by default) shows a Markdown file of your choice in the *Tasks*
   tab and gives a filtered summary to the orchestrators.
8. **Gemini Web guide** (also in the sidebar): *Copy the Gemini bootstrap prompt*, then paste it into the instructions of
   a Gemini Web **Skill** (formerly "Gems"), or at the start of a **new** conversation. It teaches it your repositories,
   accounts and models, the exact batch format, and its safety rules: no assumed paths or servers (a read-only scout
   card first), a Step 0 check in every prompt, never an automatic merge or push on a public repository, never a
   service exposed on the local network over plain HTTP.

## Daily use

1. In the web chat, describe what you want done. It answers with **one JSON batch** of tasks.
2. Copy the answer, then click **Import from clipboard** on *Home*. Each task becomes a card. Review and adjust the
   account, model, effort and worktree on each card.
3. **Launch** one card, or **Launch all**. Each session opens in a built-in terminal (*Terminals* tab).
4. When sessions finish or ask something, **Copy full summary** (or the per-session summary). Paste it back to the web
   orchestrator. It answers with what to type, `FERMER` (the cockpit's keyword for "close this session", the same in
   both languages), or local commands to run yourself.
5. **Claude Orchestrator** (optional) runs a *read-only* Claude Code session in plan mode with `Read`, `Grep` and
   `Glob` only. It proposes a batch the same way.

## Updates

**Settings → Updates** shows the current version and commit, with three buttons:

- **Check for updates**: the local server runs `git fetch origin <branch>` and lists what's new. Nothing in the
  folder changes.
- **Install update**: `git pull --ff-only origin <branch>`. It refuses cleanly when tracked files are modified, when
  you have local commits (no fast-forward possible), on a detached HEAD, or when the branch doesn't track `origin`.
- **Restart**: the app closes and opens again. If built-in terminals are running, a second click is required and says
  how many will be stopped. After the app exits, `npm ci` runs **only if `package-lock.json` changed**, and the
  Windows shortcut or the macOS app is rebuilt **only if the icon changed** (and only if you had created one).

All of this runs in the local Node server, only on your click, and only towards the `origin` remote of the folder you
cloned. The Electron window itself never makes a network request. In browser mode started from a console
(`npm run browser`), restart the cockpit yourself after an update.

## API-key accounts

An account can use an Anthropic API key (pay as you go) instead of a Claude subscription. The key is never typed in
the app and never stored in `config.json`.

1. In **Settings → Claude Code accounts**, *Add an account*, tick *API-key account*, and give a folder name that ends
   with `-api`, for example `my-account-api`. The account id is the same name; its Claude Code folder is
   `~/.claude-my-account-api`.
2. Create the key file shown under the account: **one line, the key alone** (UTF-8 with or without BOM, or UTF-16
   with BOM; LF or CRLF). The file is `cles/<id>.txt` inside the app's data folder:

   | | |
   | --- | --- |
   | Windows | `%LOCALAPPDATA%\KaonaOrchestrator\cles\my-account-api.txt` |
   | macOS | `~/Library/Application Support/KaonaOrchestrator/cles/my-account-api.txt` |

   On Windows (PowerShell), for example: create the folder, then paste the key in Notepad and save it there. On macOS,
   keep the file private (`chmod 600`). The data folder is already restricted to you.
3. Pick that account on a card and launch it. Claude Code may ask once, in that session, to confirm the key.

Rules, all checked by the server and again by the relay:

- `config.json` only says `"cleApi": "fichier"` for that account. A key pasted into `config.json` or into a Settings
  field is refused, and the error never repeats it.
- An API-key account always has its own folder (never `~/.claude`), its id ends with `-api`, and it can never be the
  default account: a card without an account always runs on a subscription.
- Before a launch (a card, *Launch all*, or the Claude orchestrator) the server checks that the key file exists,
  **without reading it**. If it is missing, the launch is refused with the exact path expected.
- Only the relay (`relais.js`) reads the file, at launch, and puts the key in the environment of `claude` and nowhere
  else: not in the task file, not in the API responses (the preview shows a masked marker), not in the logs.
- Subscriptions stay isolated: `ANTHROPIC_API_KEY` and `ANTHROPIC_AUTH_TOKEN` inherited from the environment that
  started the cockpit (any letter case) are removed for every account and for the console hosts; an API-key account
  also gets no inherited `CLAUDE_CODE_OAUTH_TOKEN`.
- There is no sign-in command for an API-key account (`/login` would attach a subscription to its folder). To trust a
  repository before using worktrees, launch one card without a worktree first.

## Where your data lives

| | |
| --- | --- |
| Windows | `%LOCALAPPDATA%\KaonaOrchestrator\` |
| macOS | `~/Library/Application Support/KaonaOrchestrator/` |

That folder holds the following, and **nothing from it is ever inside the Git repository**:

- `config.json` (repositories, accounts, language, address, modules);
- the settings and file list of the context mirror, if you use it (`miroir.json`, `miroir-registre.json`);
- personal orders (`ordres.json`);
- pasted screenshots (`captures/`);
- one-time task files and logs (`taches/`, with `lanceur.log`, `bureau.log` and `mise-a-jour.log`);
- the key files of API-key accounts, if you create any (`cles/<id>.txt`, written by you, read only by the relay);
- the Electron profile.

The folder is restricted to you: an explicit ACL for you and SYSTEM on Windows, mode `0700` on macOS.

If `config.json` becomes invalid, Settings says why and refuses to overwrite it. Fix it, or click
*Set config.json aside*: it is renamed to `.bak` and the app starts fresh.

## Security model (short version)

- **Local server.**
  - It listens on `127.0.0.1` only and checks the `Host` and `Origin` of every request.
  - Each launch gets a random session token, delivered to the desktop window over IPC and never written into the page.
    In browser mode it arrives as an `HttpOnly; SameSite=Strict` cookie instead.
  - **Browser mode assumes a single-user machine.** The one-time opening secret is passed on the command line of the
    browser (or `open`, `rundll32`), where other accounts of a shared computer can read it (`ps` on macOS) and use it
    before the browser does; the cookie is also sent to any other local port on `127.0.0.1`. Use the desktop
    application (the default) on a shared computer, and keep browser mode (`npm run browser`) for a machine only you use.
  - Strict CSP with a per-page nonce.
  - POST routes accept JSON with an exact list of keys.
- **Launching Claude Code.**
  - No shell is ever used, and executables are called by absolute path.
  - Every value comes from closed lists (repository ids, accounts, models, efforts), and the relay re-checks them.
  - `--dangerously-skip-permissions` and similar flags can never be produced.
  - A second session in a repository that already has one requires a worktree.
- **What leaves the machine.** Summaries copied for the web orchestrator go through a secret filter (tokens, keys,
  passwords, private addresses).
- **Context mirror (Beta, off by default).** *Settings → Sanitised context mirror* writes a snapshot of the sessions and
  configured repositories (status, recent commits, diffs of text files, end of terminal output, coordination document if
  its module is on) into a local folder you choose, and never reads that folder back. The same secret filter applies; it
  cannot catch everything, so check the folder before sharing or syncing it.
- **What the repository contains.** No telemetry. The only outside page is the web orchestrator, which you open
  yourself. The only network call of its own is *Settings → Updates*, on your click: `git fetch` / `git pull
  --ff-only` towards the `origin` remote, run by the local server (never by the window).
- **Mobile access (off by default).** *Settings → Mobile access* starts a second, separate HTTPS server that listens
  on this computer's Tailscale address only (the `Tailscale` / `tailscale0` interface, or a `utunN` address confirmed
  by Tailscale on macOS), never on the local network or `0.0.0.0`, and never in clear HTTP. It uses the certificate of
  `tailscale cert` for this computer's `*.ts.net` name, and refuses to start without it (MagicDNS and *HTTPS
  Certificates* must be on in the Tailscale admin console).
  - A phone pairs with a one-time code (QR link or short code, 2 minutes) and gets its own `__Host-…; Secure; HttpOnly;
    SameSite=Strict` device cookie, kept in memory only and bound to the phone's Tailscale address.
  - *Revoke all devices* signs every phone out, and repeated failures block the caller.
  - The phone is read-only by default: it follows sessions (masked last lines). Two separate options in Settings let
    it pick an option of a displayed menu (and close a session), or import and launch a batch. See
    [docs/ACCES-MOBILE.md](docs/ACCES-MOBILE.md).

## Tests

```bash
npm test
```

- This runs `test.js`, `test-bureau.js` (including a real Electron run) and `test-mobile.js` (mobile access; one test uses
  this computer's real Tailscale address and is skipped when Tailscale is not running).
- The tests are hermetic: they use a temporary data folder (`KAONA_ORCHESTRATOR_DATA_DIR`) and never touch your
  settings.
- They never send anything to Claude Code.
- `KAONA_ORCHESTRATOR_PROFILS_ESSAI=<folder>` chooses where the temporary Chromium test profile goes.

## Troubleshooting

- **"Built-in terminals unavailable"**: run `npm install` again in this folder, then restart. The external console
  (Windows) still works.
- **`claude` not found**: the app only runs `claude` from fixed absolute locations, never through your `PATH`
  (so a stray `claude` in the current folder or an odd `PATH` entry is never picked up). Supported installs:
  - Windows: the official native installer (`~\.local\bin\claude.exe`) or `npm install -g @anthropic-ai/claude-code`
    with the default npm prefix (`%APPDATA%\npm`).
  - macOS: the official native installer (`~/.local/bin/claude` or `~/.claude/local/claude`), Homebrew
    (`/opt/homebrew/bin`, `/usr/local/bin`), npm global in `~/.npm-global`, Volta, or nvm.
  - Settings shows the exact folders searched when `claude` isn't found.
- **Logs**: `taches/lanceur.log` (server) and `taches/bureau.log` (desktop app), in the data folder above.

## App icon

`python scripts/kaolu-icons.py` (Pillow, numpy) draws `assets/icone-source.png` (1024 px, edge to edge), `icone.ico`
(Windows, 16 to 256 px), `public/icone.png` (favicon and sidebar) and `electron/icone-mac.png` (macOS: an 824 px body
on a 1024 px canvas, like other Dock icons), with the same orb, at the same size, as the other Kaolu apps.
`--check` tells whether a file departs from the model.

The interface uses the Kaolu design tokens and the Inter typeface, served by the app itself from `public/fonts/`
(SIL Open Font License 1.1, `public/fonts/OFL.txt`): the page loads nothing from outside.

## License

Copyright (C) 2026 Kaolu Orchestrator

Kaolu Orchestrator is free software under the [GNU General Public License, version 3](LICENSE) (`GPL-3.0-only`):
use it, read its code, change it and share it, changed or not. If you distribute your version, give its source code
too, under the same license. The bundled xterm.js keeps its [MIT license](public/vendor/xterm/LICENSE) and the Inter
typeface its [SIL Open Font License](public/fonts/OFL.txt).

---

## Français

Un cockpit de bureau local (Windows et macOS) pour lancer plusieurs sessions **Claude Code CLI** côte à côte. Un
**orchestrateur Web** (Gemini Web par défaut, ou tout chat en https) découpe le travail en chantiers que tu relis et
lances d'un clic.

- Tout tourne sur ta machine : serveur local sur `127.0.0.1`, fenêtre Electron, terminaux intégrés.
- Le cockpit utilise **ta propre connexion à Claude Code CLI** : aucune clé API, aucun mot de passe, rien de ton
  compte n'est gardé par l'application. Un *compte par clé API*, facultatif, lit sa clé dans un fichier local que tu
  crées toi-même (voir plus bas) : elle n'entre jamais dans `config.json`, l'interface ni les journaux.
- L'orchestrateur Web s'ouvre seulement dans ton navigateur. L'application ne lui parle jamais : tu copies et colles.
- **Mode navigateur (`npm run browser`) : poste à un seul utilisateur.** Le secret d'ouverture, à usage unique, passe
  par la ligne de commande du navigateur (ou de `open`, `rundll32`) : sur un ordinateur partagé, un autre compte peut
  la lire (`ps` sur le Mac) et s'en servir avant le navigateur ; le cookie de session part aussi vers tout autre port
  de `127.0.0.1`. Sur un ordinateur partagé, utilise l'application de bureau (le mode par défaut).

### Installation (3 étapes)

1. **Prérequis**
   - **Node.js 22.12 ou plus** (Electron 45 l'exige pour son installation). Windows : installeur de <https://nodejs.org>. Mac : `brew install node`. Vérifie avec `node -v`.
   - **Git** : tes projets doivent être des dépôts Git.
   - **Claude Code CLI installé et connecté** : lance `claude` une fois dans un terminal, puis `/login`.
2. **Récupérer et installer** :
   ```bash
   git clone https://github.com/kaona-ya/kaolu-orchestrator.git
   cd kaolu-orchestrator
   npm install
   ```
3. **Lancer** : `npm start`. Sans terminal :
   - **Windows** : double-clic sur `start-windows.vbs`. `npm run shortcut` crée un raccourci dans le dossier et sur le
     Bureau.
   - **Mac** : double-clic sur `start-macos.command`. La première fois : clic droit, *Ouvrir*. `npm run app:mac` crée
     l'application dans `~/Applications`.

### Premier lancement

**Paramètres** s'ouvre tout seul. Tout se règle là, rien n'est à écrire à la main.

- **Dépôts** : ajout, modification et retrait. Pour chacun, tu choisis :
  - le nom et l'id ;
  - le dossier (absolu ou `~/…`, avec un `.git`) ;
  - le modèle (`opus`, `sonnet`, `haiku`, ou un alias ajouté) ;
  - l'effort et le worktree.
- **Comptes Claude Code** :
  - Le compte par défaut (`~/.claude`) est toujours là.
  - Un compte de plus, c'est un nom de dossier (`.claude-<nom>`, via `CLAUDE_CONFIG_DIR`).
  - Copie la **commande de connexion** affichée, lance-la une fois dans un terminal, puis `/login` dans Claude Code.
  - **Compte par clé API** (facturé à l'usage) : coche *Compte par clé API* à l'ajout, avec un nom de dossier qui se
    termine par `-api` (par exemple `mon-compte-api`). Crée ensuite le fichier affiché sous le compte, une ligne, la
    clé seule :
    - Windows : `%LOCALAPPDATA%\KaonaOrchestrator\cles\mon-compte-api.txt`
    - Mac : `~/Library/Application Support/KaonaOrchestrator/cles/mon-compte-api.txt`

    `config.json` ne dit que `"cleApi": "fichier"` ; une clé collée dans la configuration ou dans un champ est refusée
    sans être recopiée. Le serveur vérifie que le fichier existe avant chaque lancement, sans le lire (sinon refus avec
    le chemin attendu) ; seul le relais le lit et pose la clé dans l'environnement de `claude`. Un compte par clé API a
    toujours son propre dossier, n'est jamais le compte par défaut, et les comptes abonnement ne reçoivent jamais de
    clé héritée (`ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN`, toutes casses).
- **Langue Français / English** : appliquée tout de suite. **Thème** Sombre (par défaut) ou Clair, appliqué à tout le
  cockpit, terminaux compris. La même page montre l'**adresse locale** (`127.0.0.1:<port>`, ce poste seulement).
- **Adresse de l'orchestrateur Web** : https seulement.
- **Modules** : le document de coordination est éteint par défaut.
- **Guide Gemini Web** (aussi dans la barre latérale) : *Copier le prompt d'amorçage Gemini*, puis colle-le dans les
  instructions d'un **Skill** de Gemini Web (les anciens « Gems »), ou au début d'une **nouvelle** conversation. Il y
  apprend aussi ses règles de prudence : rien de présumé (une carte « éclaireur » en lecture seule d'abord), une Étape 0
  de vérification dans chaque prompt, jamais de fusion ni de push automatiques sur un dépôt public, jamais de service
  exposé sur le réseau local en HTTP clair.

### Au quotidien

1. Demande des chantiers au chat. Il répond par **un lot JSON**.
2. Copie la réponse, puis clique sur **Importer depuis le presse-papiers**. Relis les cartes.
3. Lance une carte, ou **Tout lancer**. Chaque session s'ouvre dans un terminal intégré.
4. **Copier le bilan complet**, puis colle-le au chat. Il répond par le texte à taper, `FERMER`, ou des actions locales.

### Mises à jour

**Paramètres → Mises à jour** montre la version et le commit, avec trois boutons :

- **Vérifier les mises à jour** : `git fetch origin <branche>`, puis la liste des nouveautés. Rien ne change dans le
  dossier.
- **Installer la mise à jour** : `git pull --ff-only origin <branche>`. Refus propre si des fichiers suivis sont
  modifiés, s'il y a des commits locaux, sur une tête détachée, ou si la branche ne suit pas `origin`.
- **Redémarrer** : l'application se ferme et se rouvre. Avec des terminaux intégrés actifs, un second clic est demandé
  et dit combien seront arrêtés. `npm ci` ne repasse que si `package-lock.json` a changé ; le raccourci Windows ou
  l'application du Mac n'est refait que si l'icône a changé.

Tout passe par le serveur Node local, seulement sur ton clic, et seulement vers le dépôt `origin`. La fenêtre Electron
ne fait aucune requête réseau.

### Données

Le dossier de données :

- Windows : `%LOCALAPPDATA%\KaonaOrchestrator\`
- Mac : `~/Library/Application Support/KaonaOrchestrator/`

Il contient `config.json`, les réglages du miroir de contexte (Bêta, éteint par défaut), les ordres perso, les captures, les tâches, les journaux et, si tu en crées, les fichiers
de clé des comptes par clé API (`cles/<id>.txt`). Il est protégé (ACL sous
Windows, `0700` sur Mac) et n'est jamais dans le dépôt Git.

### Tests

`npm test`. Les tests sont hermétiques : ils ne lisent ni n'écrivent tes vrais réglages et ne lancent jamais Claude Code.

### Licence

Copyright (C) 2026 Kaolu Orchestrator

Kaolu Orchestrator est un logiciel libre, sous [licence publique générale GNU, version 3](LICENSE) (`GPL-3.0-only`) :
tu peux l'utiliser, lire son code, le modifier et le redistribuer, modifié ou non. Si tu distribues ta version, donne
aussi son code source, sous la même licence. xterm.js, fourni avec l'appli, garde sa
[licence MIT](public/vendor/xterm/LICENSE), et la police Inter sa
[licence SIL OFL](public/fonts/OFL.txt).
