<!-- README.md -->

# Omarchy Laptop Config

Personal configuration for the Lenovo laptop. The installer targets Omarchy
`4.6.1-1` and Hyprland `0.57.2-12.1`, the versions installed on 2026-12-15.

## Target System

- Laptop: Lenovo IdeaPad Slim 3 15IRH10
- CPU: 13th Gen Intel(R) Core(TM) i7-13620H
- GPU: Integrated graphics

## Configuration workflow

The reviewed setup steps in `setup.py` use Python 3 and TOMLKit. Run the script
from a logged-in Omarchy session, then use the manual steps for app sign-ins
and machine-specific settings. Review and validate each new automated step
before adding another.
Code follows the general and Python rules in the sibling `swe-standards`
repository.

Git history retains the earlier setup. Review any older commands and source
files against the installed Omarchy version before reusing them.

On a fresh or reinstalled system, check each applicable section against the
current machine. Completion on a previous installation is historical context.
Skip steps whose checks already pass and apply missing prerequisites. Application
sign-ins and personal account synchronization remain manual steps.

After running the base setup, restore the
[desk display profiles](#additional-display-profiles), the
[Peru time zone](#time-zone), the [lock and lid policy](#lock-lid-and-bar-recovery),
and the [Zathura reading and presentation settings](#reading-and-presentation-settings).
The compatibility baseline above is the running laptop. Check the affected
settings against the packaged defaults after installing a newer Omarchy release.

## Clone This Repository

On a fresh Omarchy desktop, open a terminal and run the following commands.
The public repository can be cloned before signing in to GitHub. Only this
repository is needed to run setup.

```bash
cd ~/Projects
git clone https://github.com/LuisAlbertoVasquezVargas/omarchy-configs-laptop.git
cd omarchy-configs-laptop
```

Create and activate the project virtual environment.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Activate `.venv` in each terminal before running the script. Reinstall from
`requirements.txt` when dependencies change. TOMLKit preserves comments and
unrelated settings when updating TOML configuration.

## Run setup

Run setup as your desktop user in a terminal in the unlocked graphical session.
The script takes no arguments. Before installing Ghost Pastel or making any
other changes, setup runs `sudo -v`. Enter your password when prompted. If
sudo credentials are still cached, you may see no prompt. If authentication
fails, setup stops. Package managers still ask you to confirm installations.
Run the same command to resume an interrupted installation. Setup checks
each step again.

```bash
python setup.py
```

### Optional sudo password file

To supply the password before setup, fill
`$XDG_RUNTIME_DIR/omarchy-configs-laptop.sudo-password` in the same login
session. This Bash example hides what you type, creates the file outside the
checkout with mode `600`, and removes it when setup exits, including on failure.
It refuses to overwrite an existing file.

```bash
(
  set -e
  set -o noclobber
  sudo_file="${XDG_RUNTIME_DIR:?}/omarchy-configs-laptop.sudo-password"
  IFS= read -rs -p "Sudo password: " password
  printf '\n'
  (umask 077 && printf '%s\n' "$password" > "$sudo_file")
  unset password
  trap 'rm -- "$sudo_file"' EXIT
  python setup.py
)
```

The file holds **one line of plaintext**. Other processes running as your
user can read it. If you create it yourself, remove it after the run.

Setup accepts only a regular file owned by your user with mode `600` and
no other links. At startup and before each installer that can use sudo, setup
passes the line to `sudo -S -v` on standard input. Omarchy runs as your
desktop user and uses the terminal's sudo cache. A failed authentication
stops the installation.
Separate polkit dialogs and application sign-ins still need your attention.

## Ghost Pastel Theme

The script uses `omarchy theme install` with the
[Ghost Pastel repository](https://github.com/row-huh/omarchy-ghost-pastel-theme)
if the theme is missing. Installation also activates the theme. If Ghost Pastel
is already installed, the script prints a message and skips it, even if another
theme is active.

The theme is installed under `~/.config/omarchy/themes/ghost-pastel`. A first
installation requires network access. The script checks the installed theme
list after installation. Verify that the list includes `Ghost Pastel`:

```bash
omarchy theme list
```

Omarchy 4.6 ignores `neovim.lua` and `vscode.json` supplied by the theme's
Git repository. The warning is expected and leaves the theme colors available.

After a new installation, confirm the bar, wallpaper, and terminal colors
visually too. Custom border colors will be reviewed in the later window-layout
step.

## Brave

Run `python setup.py` to install Brave after the Ghost Pastel step. If the
`brave` executable is already available, the script prints a message and skips
installation. Otherwise, it uses Omarchy's browser installer:

```bash
omarchy install browser brave
```

After installing Brave, or skipping an existing installation, the script checks
the current default browser and sets Brave as the default if needed. The
equivalent commands are:

```bash
omarchy default browser
omarchy default browser brave
```

If Brave is already the default, the second command is skipped. Otherwise, the
script backs up the existing `mimeapps.list`, sets the default, and checks it
again. A failed update restores the previous MIME settings. The script respects
`XDG_CONFIG_HOME` and preserves unrelated associations, including the PDF reader.

### Setup

1. Open Brave.
2. Go to **Settings → Appearance → Theme** and select **Dark**.
3. Go to **Settings → Sync** and select **I have a Sync Code**.
4. On your smartphone:
   1. Open Brave.
   2. Go to **Settings → Sync**.
   3. Select **Add a new device**.
   4. Scan the QR code displayed on your laptop.
5. Wait for synchronization to complete, including bookmarks, passwords, history, tabs, and other data.
6. Go to **Settings → Search engine** and set:
   - Normal: Google
   - Private: Google
7. ~~Go to **Settings → System** and disable **Use graphics acceleration when available**.~~

## WhatsApp

Omarchy's global installation includes the WhatsApp web app. Setup checks
`~/.local/share/applications/WhatsApp.desktop` and reports a missing launcher.
Open WhatsApp from the app launcher and link your phone manually.

The script also configures new WhatsApp web-app windows to open on the launching
monitor's tenth workspace, selected with **Super + 0**, if it has no windows.
Opening WhatsApp then switches to that workspace. If it is occupied, WhatsApp
stays on the workspace where it opens. Other windows, including ordinary browser
tabs, are unaffected. The rule runs only when a new window opens; reloading the
configuration or focusing an existing WhatsApp window does not move it.

With Omarchy's native per-monitor mapping, the tenth workspace can have an
internal ID of 10, 20, or another multiple of ten. The rule preserves the
native workspace shortcuts, docking, and clamshell behavior.

The Lua event handler lives in `config/hypr/whatsapp-workspace.lua`. The script
appends it to `~/.config/hypr/hyprland.lua`, preserving other settings, after
backing up the original file beside it with a timestamp suffix. It checks Lua
syntax, reloads Hyprland, verifies `hyprctl configerrors`, and restores the backup
if validation fails. An existing matching configuration is skipped. The script
respects `XDG_CONFIG_HOME`.

To verify, launch a new WhatsApp window while the tenth workspace is empty, then
repeat with another window on that workspace. The first launch should go to the
tenth workspace; the second should remain on the current one. Close the WhatsApp
window between launches so the browser creates a new one.

## Slack

`python setup.py` prints `Slack can be installed as a service.`
Slack installation and sign-in are manual steps. The web-app option is:

```bash
omarchy webapp install "Slack" "https://app.slack.com/client" ""
```

The empty icon argument lets Omarchy download Slack's icon automatically. Open
the app launcher with `Super + Space`, search for **Slack**, and sign in to the
workspace. Allow notifications when the browser prompts for permission.

If Brave is the configured default browser, Slack opens in a standalone Brave
web-app window.

The script also configures new native Slack and Slack web-app windows to use
the launching monitor's ninth workspace (**Super + 9**) when it has no windows.
Placement is silent: the current workspace stays visible. If workspace 9 is
occupied, the new Slack window stays on the workspace where it opens. Ordinary
browser tabs are unaffected. Reloading the configuration, focusing Slack, or
manually moving an existing window does not rerun placement.

This restores the Slack behavior from the PC repository's
[`b6b17c8` chat-placement rule](https://github.com/LuisAlbertoVasquezVargas/omarchy-configs/blob/b6b17c8/scripts/chat-workspaces.lua),
using Omarchy's native per-monitor workspace mapping.
On another monitor, the ninth workspace may have an internal
ID of 19, 29, or another block's ninth ID.

The handler lives in `config/hypr/slack-workspace.lua`. As with WhatsApp, setup
backs up `~/.config/hypr/hyprland.lua`, appends the handler, validates Lua syntax,
and reloads Hyprland. Failed validation restores the backup. Existing matching
handlers are skipped even when another configuration follows them in the file.

To verify, open a new Slack window with workspace 9 empty and check that it lands
there without switching workspaces. Repeat with a window already on workspace 9;
the new Slack window should stay on the current workspace. Focusing an existing
Slack window does not create a new window or test the rule.

## Discord

Omarchy's global installation includes the Discord web app. Setup checks
`~/.local/share/applications/Discord.desktop` and reports a missing launcher.
Open the app launcher with `Super + Space`, search for **Discord**, and sign in
manually.

If Brave is the configured default browser, Discord opens in a standalone Brave
web-app window.

The script configures new Discord web-app and native Discord windows to use the
launching monitor's eighth workspace (**Super + 8**) when it has no windows.
Placement is silent: the current workspace stays visible. If workspace 8 is
occupied, Discord stays on the workspace where it opens. This restores the PC
chat-placement rule using Omarchy's native per-monitor mapping. Another
monitor's eighth workspace may have internal ID 18, 28, or another block's
eighth ID.

The handler lives in `config/hypr/discord-workspace.lua` and uses the same backup,
Lua validation, reload, rollback, and skip behavior as the WhatsApp and Slack
steps. It only runs when a new window opens. Ordinary browser tabs, configuration
reloads, and later manual window moves do not trigger placement.

To verify, create a new Discord window with workspace 8 empty, then repeat with
another window on workspace 8. The first should move silently to workspace 8;
the second should stay on the current workspace. Focusing an existing Discord
window does not test the rule.

## Zathura

`python setup.py` installs any missing packages below and verifies that Zathura
loads its `pdf-mupdf` plugin. It then checks the PDF association, skips it if
already correct, or backs up the existing `mimeapps.list` before setting and
verifying Zathura as the default. Backups have a timestamp suffix alongside
the original file. The script respects `XDG_CONFIG_HOME`.

The equivalent manual steps are:

Install the reader, its PDF backend, and the XDG association tools. `omarchy pkg
add` skips packages that are already installed.

```bash
omarchy pkg add zathura zathura-pdf-mupdf xdg-utils
```

Run the association commands as the logged-in desktop user. If the association
already matches the check below, keep it. Otherwise, back up the existing MIME
configuration and set the PDF handler:

```bash
mimeapps="${XDG_CONFIG_HOME:-$HOME/.config}/mimeapps.list"
if [[ -f "$mimeapps" ]]; then
  cp -a -- "$mimeapps" "$mimeapps.backup-$(date +%Y%m%d-%H%M%S)"
fi
xdg-mime default org.pwmt.zathura.desktop application/pdf
```

Verify both PDF support and the default application:

```bash
zathura --version
xdg-mime query default application/pdf
```

The version output must list the `pdf-mupdf` plugin, and the MIME query must
return `org.pwmt.zathura.desktop`. Zathura's [document formats are provided by
plugins](https://pwmt.org/projects/zathura/plugins/), so installing the reader
alone is insufficient. The [manual PDF test](#compile-and-open-a-test-pdf-manual)
checks the complete build-and-view workflow.

### Reading and Presentation Settings

The laptop opens PDF links directly (`open-link-confirm false`) and uses a
scroll step of `80`, double Zathura's default of `40`. Copy those two settings
from [zathurarc](config/zathura/zathurarc) into
`${XDG_CONFIG_HOME:-$HOME/.config}/zathura/zathurarc` for reading.

For the red presentation pointer, the laptop uses Hyprlaser 0.1.1 with a
[fractional-scale startup fix](config/zathura/hyprlaser-fractional-scale.patch).
The fix waits for the first layer-surface configure before setting the viewport
size. Build the helper from the pinned source archive.

```bash
omarchy pkg add cargo pkgconf wayland vulkan-icd-loader
(
  set -e
  laser_build=$(mktemp -d)
  trap 'rm -rf "$laser_build"' EXIT
  curl --fail --location \
    https://github.com/dcaixinha/hyprlaser/archive/refs/tags/v0.1.1.tar.gz \
    --output "$laser_build/hyprlaser.tar.gz"
  printf '%s  %s\n' b041fb72c9a4b5d1fffa237918786d2d437a8cdb4f6d2130cf0ef380ba0aefc2 \
    "$laser_build/hyprlaser.tar.gz" | sha256sum --check
  tar -xzf "$laser_build/hyprlaser.tar.gz" -C "$laser_build"
  laser_source="$laser_build/hyprlaser-0.1.1"
  patch --batch --fuzz=0 -d "$laser_source" -p1 < config/zathura/hyprlaser-fractional-scale.patch
  cargo build --locked --release --manifest-path "$laser_source/Cargo.toml" \
    --target-dir "$laser_build/target"
  install -Dm755 "$laser_build/target/release/hyprlaser" "$HOME/.local/libexec/zathura-hyprlaser"
)
install -Dm755 config/zathura/zathura-laser "$HOME/.local/bin/zathura-laser"
```

Back up any existing `zathurarc`, then merge the full source file with your
settings. The presentation bindings call `zathura-laser` through the session's
`PATH`, which should include `$HOME/.local/bin`. The helper starts a transient
user service. It stops when presentation mode exits or the owning PDF closes
and restores the normal cursor.

Reopen the PDF. Use **F5** to present, **F9** while presenting to toggle the
red pointer, and **Esc** or **F5** to leave presentation mode.

Check the setup with `command -v zathura-laser` and
`systemctl --user status zathura-laser.service` while the pointer is on.

## LaTeX and Carlito

`python setup.py` installs missing packages and quietly verifies the tools and
TeX file lookups below. Existing packages are skipped. Routine runs print short
status messages without compiling a sample document or opening a PDF viewer.

The equivalent manual checks are:

Install the baseline for the MOVER Beamer slides and Portuguese activity reports:

```bash
omarchy pkg add texlive-binextra texlive-latexrecommended texlive-latexextra \
  texlive-fontsrecommended texlive-fontsextra texlive-pictures \
  texlive-langportuguese poppler
```

These packages provide `latexmk`, pdfLaTeX, Beamer/TikZ, the required font
collections, Portuguese language support, and PDF inspection tools. Project
Python environments and additional project-specific dependencies are described
in their own repositories.

The [TeX Live additional fonts collection](https://archlinux.org/packages/extra/any/texlive-fontsextra/)
provides [Carlito's TeX support](https://ctan.org/pkg/carlito), including the style,
font metrics, and map needed by `\usepackage[sfdefault]{carlito}`. TeX Live
registers the font map during installation; loading it explicitly again causes
duplicate fontmap warnings. The [desktop `ttf-carlito` package](https://archlinux.org/packages/extra/any/ttf-carlito/files/)
contains TTF fonts and Fontconfig settings; it does not supply these TeX files.
`texlive-fontsextra` is a large collection; `pacman -Si texlive-fontsextra` shows
its current download and installed sizes.

Check the tools and TeX's file lookup after installation:

```bash
command -v latexmk pdflatex pdffonts
kpsewhich beamer.cls
kpsewhich carlito.sty
kpsewhich carlito.map
kpsewhich mweights.sty
```

Every lookup must print a path. If Carlito files are missing, inspect
`pacman -Q texlive-fontsextra` and `pacman -Qkk texlive-fontsextra` before
continuing. Installing a desktop font or opening an existing PDF does not verify
that new PDFs can be built.

### Compile and open a test PDF (manual)

Run this only when you want to verify PDF compilation and viewing, such as on
a fresh installation or when troubleshooting. It exercises the same
pdfLaTeX/Carlito setup as the slides and keeps its output in a temporary folder:

```bash
smoke_dir=$(mktemp -d "${TMPDIR:-/tmp}/omarchy-carlito.XXXXXX")
cat > "$smoke_dir/carlito-check.tex" <<'TEX'
\documentclass{beamer}
\usepackage[sfdefault]{carlito}
\usefonttheme{professionalfonts}
\begin{document}
\begin{frame}{Carlito PDF check}
Regular text, \textbf{bold text}, \textit{italic text},
and \textbf{\textit{bold italic text}}.
\end{frame}
\end{document}
TEX
pdflatex -interaction=nonstopmode -halt-on-error \
  -output-directory="$smoke_dir" "$smoke_dir/carlito-check.tex"
```

After compilation succeeds, inspect the embedded fonts and open the result from
the same terminal in an unlocked graphical session:

```bash
pdffonts "$smoke_dir/carlito-check.pdf"
xdg-open "$smoke_dir/carlito-check.pdf"
```

The font table should list `Crlt`, `Crlt-Bold`, `Crlt-Italic`, and
`Crlt-BoldItalic` with `emb` set to `yes`. These are Carlito's PDF font names.
Zathura should open the PDF. Then run each project's documented build to check its full
dependency set. Record any build failure before considering the setup complete.

## Touchpad Right Click

`python setup.py` reloads Hyprland, checks for configuration errors, and reads
the effective touchpad setting. If lower-right clicking is already enabled,
the step prints a message and skips editing. Otherwise, it appends the override
below to the existing `input.lua`, preserving unrelated settings and backing
up the original with a timestamp suffix. The script validates Lua syntax before
writing, reloads Hyprland, and verifies the setting. Failed validation restores
the backup and reloads the previous configuration. Run this from the active
graphical session, then test a lower-right touchpad click manually.

Use the touchpad's lower-right click area for right-click. In Hyprland, this is
controlled by the `clickfinger_behavior` touchpad setting:

Path: `~/.config/hypr/input.lua`

```lua
hl.config({
  input = {
    touchpad = {
      clickfinger_behavior = false,
    },
  },
})
```

## Neovim

### Neo-tree

`python setup.py` creates the visibility override below and skips it on later
runs if unchanged. Existing plugin specifications are retained as a nested
Lazy.nvim specification, followed by this visibility override so unrelated
options and plugins are preserved. Changed files are backed up beside the
original with a timestamp suffix. Lua syntax is checked before writing.

Show hidden, filtered, and Git-ignored items in Neo-tree by default while keeping their filtered styling.

Path: `~/.config/nvim/lua/plugins/neo-tree.lua`

```lua
return {
  {
    "nvim-neo-tree/neo-tree.nvim",
    opts = {
      filesystem = {
        filtered_items = {
          visible = true,
        },
      },
    },
  },
}
```

Restart Neovim to load the plugin override, then open Neo-tree and confirm
hidden and Git-ignored files are visible with their filtered styling.

### Image Rendering

`python setup.py` installs ImageMagick if its `magick` command is missing,
then creates or merges the image-rendering override. Existing plugin settings
are preserved, changed files are backed up, and Lua syntax is validated before
writing. An unchanged override is skipped.

Enable Snacks image rendering so supported image files can be displayed inside Neovim.

Path: `~/.config/nvim/lua/plugins/image-rendering.lua`

```lua
return {
  {
    "folke/snacks.nvim",
    opts = {
      image = {
        enabled = true,
      },
    },
  },
}
```

Restart Neovim after creating the file. Open an image in a terminal supporting
the Kitty graphics protocol, such as Ghostty or Kitty, and confirm it renders.
Run `:checkhealth snacks` if rendering fails. Configuration and syntax checks
alone do not verify terminal image support.

## Codex CLI Approval Defaults

Codex is optional in Omarchy 4.6. Setup checks for the CLI with
`omarchy install ai cli --check codex`. This recognizes a separate installation
and ignores a stale Omarchy account launcher. If the CLI is missing, setup runs
`omarchy install ai cli codex` and repeats the check before editing any defaults.
Sign in manually when you first open Codex.

Setup uses `CODEX_HOME` when set, then the active account directory reported by
`omarchy agent account home codex`. The primary account uses `~/.codex`.
TOMLKit merges the three top-level defaults below. Matching settings are
skipped. Setup backs up an existing file before editing it, runs
`codex features list` against the same directory, and restores the backup if
validation fails.

Make **Approve for me** the default for new Codex CLI sessions.

Path: `~/.codex/config.toml`

Back up the existing file, then merge these settings at the top level, before
any TOML table headers. Preserve all unrelated settings.

```toml
approval_policy = "on-request"
approvals_reviewer = "auto_review"
sandbox_mode = "workspace-write"
```

Eligible approval requests go through automatic review. The workspace sandbox
remains enabled. These defaults apply to new sessions; existing sessions retain
their settings. Start a new session and use `/permissions` to check the active
permission mode.

Official references: [Auto-review](https://learn.chatgpt.com/docs/sandboxing/auto-review) and
[Configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference).

## Steam

Omarchy launches Steam automatically after installation. Setup configures
the workspace rules first so they also apply to that first launch.
`python setup.py` prints a message and skips installation if the `steam`
executable is already available. Otherwise, it uses Omarchy's installer,
which selects the system's graphics dependencies, then checks that the
executable is available:

```bash
omarchy install gaming steam
```

Steam sign-in and game installation remain manual. Set these Dota 2 launch
options manually in Steam:

```bash
SDL_AUDIODRIVER=pulse PULSE_LATENCY_MSEC=60 %command% -console -novid
```

The earlier laptop profile used `GDK_SCALE=1` in `~/.config/hypr/monitors.lua`
for GTK and Steam-related windows. Setup preserves existing GTK scaling.
Restart the affected app after changing that variable.
The [display profiles](#additional-display-profiles) record the Dota resolution
and the home monitor's optional mouse setting.

### Steam and Dota 2 Workspaces

`python setup.py` also appends the reviewed
[placement handler](config/hypr/steam-workspaces.lua) to
`~/.config/hypr/hyprland.lua`, including when Steam is already installed.
It restores the earlier Steam/Dota session rules using Omarchy's native
workspace slots on the launching monitor:

| Window | Workspace slot | Focus |
| --- | --- | --- |
| Steam client, Friends, chat, and dialogs | 1 (**Super + 1**) | Silent |
| Dota 2 (`steam_app_570`, `dota2`, or `Dota 2`) | 2 (**Super + 2**) | Follows the game |
| Steam updater/bootstrap | 1 | Silent, even when slots 1 or 2 are occupied |

Client/game placement starts only when both slots have no other mapped windows
at the beginning of a new Steam/Dota session on that monitor. It continues
while related windows are open and stops if an unrelated application occupies
either destination. A blocked opening is not retried when a slot later becomes
free; close all Steam/Dota windows on that monitor to start a fresh check.
Other games are unaffected.

Slots are resolved with `o.workspaces.workspace_id`, preserving native docking,
clamshell handling, shortcuts, and bar labels. For example, a monitor assigned
block 5 uses internal IDs 51 and 52 for slots 1 and 2. Session state is separate
for each monitor; this does not restore the retired shared-workspace module.

The handler checks new windows and delayed class/title metadata, including the
XWayland updater with no class and title `Steam`. It handles each opening once,
allowing a generic client to become an updater, while preserving later manual
moves. Existing windows stay put when Hyprland reloads. The implementation uses
the [Hyprland 0.56 Lua window-rule/event interface](https://wiki.hypr.land/0.56.0/configuring/basics/window-rules/).

Matching configuration is skipped even when other settings follow it. Setup
validates Lua syntax, backs up the destination, reloads Hyprland, and checks
`hyprctl configerrors`; a failure restores the saved file. It preserves the
existing chat-placement handlers and Steam's default window geometry.

To verify, close Steam and Dota, leave both destination slots empty, then open
Steam from another slot. Steam should move silently to slot 1; launching Dota
should move to slot 2 and follow the game. Repeat with an unrelated window on
either destination to check the occupancy condition, and manually move a Steam
window to confirm later title changes do not move it back.

```bash
lua tests/steam-workspaces.test.lua
hyprctl configerrors
hyprctl -j clients | jq '[.[] | select(.class | test("steam|dota"; "i")) | {class, workspace: .workspace.id, monitor}]'
```

On 2026-11-20, the handler was applied on this laptop with Omarchy 4.5.0-3 and
Hyprland 0.56.2. Disposable clients using Steam and Dota identities verified
placement in slots 1/2 (internal IDs 51/52 on the connected display), silent
Steam placement, Dota focus, the occupancy condition, and manual moves surviving
title changes, delayed checks, and a reload. All test windows were closed and
the original workspace restored. Repeating the setup step skipped the installed
handler, and `hyprctl configerrors` was empty. This check did not launch the
Steam client or Dota itself; the application check above remains manual.

## Clock Format

`python setup.py` merges the three format settings below into the existing
clock entry, preserving its position, other widget options, and unrelated shell
settings. The built-in clock supports week numbers, so a custom plugin is
unnecessary. If all formats match, the script prints a message and skips editing.

Changed files are backed up before the JSON is written atomically. If the user
configuration inherits the default bar layout, the script uses Omarchy's
installed layout as the starting point. A missing clock is added in the center;
duplicate clock entries are reported for resolution. An existing legacy
`lvasquez.clock` entry keeps its plugin ID.

Path: `~/.config/omarchy/shell.json`

```json
{
  "id": "omarchy.clock",
  "format": "dd MMM ddd · 'W'ww · HH:mm",
  "formatAlt": "dd MMM ddd · 'W'ww · HH:mm",
  "verticalFormat": "HH\n—\nmm"
}
```

The shell reloads the settings automatically. Confirm the displayed date, week
number, and time in the bar after running the script.

### Time Zone

The system time zone is `America/Lima`. Set and verify it after a fresh install.

```bash
sudo timedatectl set-timezone America/Lima
timedatectl show -p Timezone
```

## Battery Format

`python setup.py` enables the percentage beside the battery icon using the
built-in `omarchy.power` widget. It skips an existing `showPercentage: true`,
preserves the widget's position and unrelated settings, and backs up changes
before writing JSON atomically. A missing power widget is added on the right;
duplicate entries are reported for resolution. An existing legacy
`lvasquez.power` entry keeps its plugin ID.

Path: `~/.config/omarchy/shell.json`

```json
{
  "id": "omarchy.power",
  "showPercentage": true
}
```

The shell reloads the settings automatically. Confirm the percentage appears
beside the battery icon in the horizontal bar.

### Battery Panel Refresh

`python setup.py` changes the open power panel's refresh interval from five
seconds to two seconds. It clones the installed `omarchy.power` plugin with
`omarchy plugin clone omarchy.power`, producing `~/.config/omarchy/plugins/<username>.power/`.
An existing clone is reused. The step changes only the refresh timer in
`Panel.qml`, preserving the rest of the current plugin.

QML syntax is validated before editing. Backups of affected files are stored
under `${XDG_STATE_HOME:-$HOME/.local/state}/omarchy/backups/power-widget-<timestamp>/`,
outside the watched plugin directory. The shell is restarted to load the
change. If activation fails, the script restores the previous files and removes
a clone created by this attempt. An active two-second configuration is skipped.
An unexpected timer implementation stops the step for review.

Open the battery panel and confirm details refresh every two seconds; close it
and confirm polling stops. The percentage continues to update through UPower
independently.

### Charging Icon

The charging icon follows UPower's AC/battery state without waiting for its
charging-rate or time-to-full estimates. Those estimates can lag plug-in by
about 10 seconds or fluctuate during charging. The custom `Model.js` uses
UPower's `PendingCharge` state, or `FullyCharged` below 99%, to recognize a
charge hold; it does not infer a hold from a zero rate or a long estimate.

`python setup.py` applies this change to the power clone created by the
preceding refresh step. It runs the Node.js regression checks against a staged
model before editing, backs up `Model.js` under
`${XDG_STATE_HOME:-$HOME/.local/state}/omarchy/backups/charging-icon-<timestamp>/`,
and restarts the shell. A failed restart restores the backup. An unchanged
model is skipped. Setup recognizes both the 4.5 rule and the 4.6 rule with
charge-rate and charge-limit checks. Unfamiliar logic stops the step for review.

Node.js is required for the regression checks. To run them manually against
the current user's clone:

```bash
POWER_MODEL_PATH="$HOME/.config/omarchy/plugins/$USER.power/Model.js" \
  node tests/power-model.test.cjs
```

Unplug the charger, wait five seconds, and plug it back in. Confirm that the
charging icon appears promptly and stays visible while charging, including
with the battery panel closed. Model tests do not replace this live check.

## Agents Widget

`python setup.py` leaves the Agents configuration unchanged. Its step currently
only prints `Using default Agents widget from Omarchy version CURRENT_VERSION`,
reading the installed version with `omarchy version`. It does not install the
experimental customization below. Provider preferences and account setup remain
in Omarchy's current interface.

### Experimental: Weekly Percentage and Reset Countdown

> **Experimental.** This customization was visually verified on the previous
> installation on 2026-11-09 with Omarchy 4.5.0-3. It remains outside `setup.py`.

The reviewed [Agents panel patch](config/omarchy/agents-weekly.patch) is copied
from the PC repository's
[`62e2f56` configuration](https://github.com/LuisAlbertoVasquezVargas/omarchy-configs/blob/62e2f56ad0dda0ac692e758f0d6d1616add225fb/config/omarchy/agents-weekly.patch).
The laptop was using the stock widget when checked; applying this patch to a
new `lvasquez.agents` clone restored the display described below.

Show the percentage of the weekly allowance **used** beside the time until that
allowance resets, immediately when the Agents panel opens:

```text
Weekly  ━━━━━░░░░░  35% · 3d 19h
```

Previously, this position showed only `3d 19h`; the percentage was available
on hover. The example values change with usage and the reset countdown. Session
and other limit rows retain their existing display, and the widget continues
using Omarchy's own usage data and tooltips.

The change lives in a user-owned clone:

```text
~/.config/omarchy/plugins/<username>.agents/Panel.qml
```

Before cloning or editing, back up `~/.config/omarchy/shell.json` and any
existing cloned `Panel.qml` outside the watched plugin directory, under
`${XDG_STATE_HOME:-$HOME/.local/state}/omarchy/backups/agents-widget-<timestamp>/`.
Keep the packaged plugin under `/usr/share/omarchy/` unchanged.

To reproduce it, inspect and reuse an existing Agents clone, or create one with
`omarchy plugin clone omarchy.agents` if absent. Cloning activates
`<username>.agents` in the existing bar position.

The patch changes only `component CompactLimit`: it reserves room for
`100% · 00h 00m`, expands the value width for longer text, and uses Omarchy's
locale formatter to show the rounded weekly percentage beside the countdown.
Plain-text rendering and native usage collection are preserved.

If the clone already contains these bindings, skip applying the patch. Otherwise,
after backing up and cloning as described above, run this from the repository
root to stage, validate, and install the change:

```bash
(
  set -e
  agents_panel="$HOME/.config/omarchy/plugins/$USER.agents/Panel.qml"
  agents_stage=$(mktemp -d)
  trap 'rm -rf "$agents_stage"' EXIT
  cp "$agents_panel" "$agents_stage/Panel.qml"
  patch --batch --forward --fuzz=0 "$agents_stage/Panel.qml" config/omarchy/agents-weekly.patch
  /usr/lib/qt6/bin/qmlformat --ignore-settings "$agents_stage/Panel.qml" >/dev/null
  cp "$agents_stage/Panel.qml" "$agents_panel"
  omarchy restart shell
)
```

A patch-context or QML validation failure stops before changing the live panel;
review it against the installed Omarchy version before proceeding. Confirm that
`<username>.agents` is enabled with `omarchy plugin list --json`, open the Agents
panel, and check that the weekly number and countdown fit without hovering.
This laptop passed QML validation and the live visual check. Its bar position
and unrelated shell settings were also verified unchanged. Preserve the active
clone during routine setup; repeat the check after revising it for a newer
Omarchy version.

## Compact Window Layout and Focus Border

`python setup.py` appends the reviewed
[compact layout configuration](config/hypr/compact-layout.lua) to
`~/.config/hypr/looknfeel.lua`, preserving existing appearance settings. It sets
inner and outer window gaps to zero and border width to three pixels.

The Lua block reads the current theme's `colors.toml` on every Hyprland reload.
Focused borders use `color6`, falling back to `accent`; inactive borders use
`background`. The same colors apply to grouped windows. Six- and eight-digit
hex colors are supported. If the needed palette fields are unavailable, the
existing theme's border colors are retained.

The script validates Lua syntax, backs up changed files with a timestamp
suffix, reloads Hyprland, and checks `hyprctl configerrors`. A failed reload
restores the original file and reloads it. An unchanged configuration is
skipped after validating the existing Hyprland configuration.

After running the script, focus different windows and confirm the spacing,
three-pixel borders, and theme colors. Repeat the visual check after switching
themes.

## Displays and Ten Workspaces per Monitor

`python setup.py` appends the reviewed [display profiles](config/hypr/displays.lua)
to `~/.config/hypr/monitors.lua`. Existing fallback rules, GTK scaling, and
unrelated monitor settings are preserved. Changed files are backed up, Lua
syntax is validated, and Hyprland is reloaded and checked for configuration
errors. A failed reload restores the backup. An unchanged override is skipped.

The display profiles are:

- Laptop `eDP-1`: preferred resolution, positioned to the left, retaining the
  existing `omarchy_monitor_scale` value. If that variable is absent, Hyprland's
  automatic scale is used.
- Samsung LU28R55 (`HX5W200353`): 3840×2160 at 60 Hz, scale 2, at `0x0`.
- BenQ G610HDAL (`A5B03247019`): 1366×768 at 59.79 Hz, scale 1, using
  `auto-right` so it can sit beside the Samsung rather than overlap it.

External monitors are matched by their descriptions, including model and serial,
so their connector names can change across docks. Unrecognized monitors keep
the existing fallback rule. Placement follows Hyprland's
[automatic positioning](https://wiki.hypr.land/configuring/core/monitors/positioning/).
The monitor calls stay on single lines so Omarchy's clamshell helper can read
the laptop's position and scale.

Omarchy 4.6 applies saved monitor panel choices after `monitors.lua`. Setup
leaves those choices intact. If the effective layout differs from the profiles,
check the monitor panel and `~/.local/state/omarchy/monitors/settings`.

### Additional Display Profiles

These rules were used in the previous laptop installation. Keep the
existing `preferred` fallback and merge a rule for each display you use.
Get its full description from `hyprctl monitors all` and use that text after
`desc:`. The two LU28R55 monitors have different full descriptions.

| Display and use | Mode | Scale | Position |
| --- | --- | --- | --- |
| Samsung LU28R55, additional work monitor | `2560x1440@59.95` | 1.25 | `0x0` |
| Samsung TV, HDMI | `1920x1080@60` | 1 | `0x0` |
| Samsung LS27DG30X, home desktop | `1920x1080@60` | 1 | `0x0` |
| Samsung LS27DG30X, home Dota | `1280x720@60` | 1 | `0x0` |
| Xiaomi Mi Monitor, persistent gaming profile | `1280x720@60` | 1 | `0x0` |

For example, set the following rule using the Xiaomi's full description.
Saving it in `monitors.lua` applies it at login and after a reboot.

```lua
hl.monitor({ output = "desc:<full Xiaomi description>", mode = "1280x720@60", position = "0x0", scale = 1 })
```

For the home Samsung, use the following profile switch and fill in the
monitor description. Select `"dota"` for 720p and the G300s gaming sensitivity.
The Xiaomi gaming rule sets the display mode and scale.

```lua
local samsung_preset = "desktop"
local samsung_mode = samsung_preset == "dota" and "1280x720@60" or "1920x1080@60"
hl.monitor({ output = "desc:<full Samsung LS27DG30X description>", mode = samsung_mode, position = "0x0", scale = 1 })
if samsung_preset == "dota" then
  hl.device({ name = "logitech-g300s-optical-gaming-mouse", sensitivity = -0.18 })
end
```

Back up `monitors.lua`, update the existing rule for each matching description,
and run `hyprctl reload` followed by `hyprctl configerrors` and
`hyprctl monitors all`. Verify the active resolution and scale for each
connected monitor.

### Workspace Slots

Workspaces use **Omarchy's native ten slots per monitor**. The script prints
`Using native Omarchy workspace behavior: 10 workspaces per monitor in version CURRENT_VERSION`.
The bar labels each monitor's workspaces locally, while Hyprland's underlying
IDs use blocks of ten. `Super + 1` through `Super + 0` select slots on the
focused monitor; the default window-moving shortcuts are retained. Native
docking and clamshell handling manage workspace migration when screens are
connected, disconnected, or disabled. No custom workspace-placement module is
installed.

The stock workspace widget always shows the first five slots and adds later
slots only when they exist. `python setup.py` clones `omarchy.workspaces` into
`~/.config/omarchy/plugins/<username>.workspaces/` and changes its button list
to show all ten slots, including empty ones. The tenth button is labeled `0`,
matching the keyboard shortcut; the active button keeps Omarchy's layout glyph.
Guest workspaces remain visible after the monitor's own ten slots.

The step validates QML and runs workspace-list checks before changing the
widget. Backups are stored under
`${XDG_STATE_HOME:-$HOME/.local/state}/omarchy/backups/workspaces-widget-<timestamp>/`.
It restarts the shell after activation, restores previous files if that fails,
and skips an already active, updated clone. It changes the bar display while
retaining Omarchy's native workspace manager.

After applying, check the live output:

```bash
hyprctl monitors all
hyprctl configerrors
hyprctl -j workspaces | jq 'sort_by(.id) | map({id, monitor, windows})'
```

Verify each external monitor's resolution and refresh rate when connected.
If both are connected, confirm they do not overlap and the laptop stays left.
Test workspace shortcuts on each focused monitor, then unplug/reconnect the
external display and close/reopen the lid while docked. These hardware checks
remain necessary; only the laptop display was connected during development.

## Lock, Lid, and Bar Recovery

In `~/.config/omarchy/shell.json`, the `idle` object sets the screensaver
to `150` seconds and the lock to `300` seconds. Merge those values into
the existing shell configuration.

The [logind drop-in](config/systemd/logind.conf.d/60-keep-working.conf)
keeps the laptop running while it is locked or the lid is closed, including
on battery. Back up an existing drop-in at this path before replacing it.

```bash
sudo install -Dm644 config/systemd/logind.conf.d/60-keep-working.conf \
  /etc/systemd/logind.conf.d/60-keep-working.conf
systemd-analyze cat-config systemd/logind.conf
```

The policy takes effect on the next boot. Check that logind's effective
configuration includes the four `ignore` settings. Manual suspend remains
available.

If the top bar stops updating after locking, restart Omarchy Shell.

```bash
omarchy restart shell
```

Confirm that the clock, workspace buttons, battery percentage, and Agents
widget update after unlocking.

## Terminal and Herdr

Foot is the selected terminal (`omarchy default terminal`). In
`~/.config/foot/foot.ini`, it uses `font=JetBrainsMono Nerd Font:size=9`. In
`~/.config/herdr/config.toml`, the `[keys]` table uses
`prefix = "ctrl+space"`, `zoom = "prefix+z"`, and
`reload_config = "prefix+q"`. Press **Ctrl + Space**, then **Z** to toggle
Herdr pane zoom. The `[terminal]` setting `new_cwd = "follow"` starts new
panes from the current working directory.

## Experimental: Intel GPU Driver Update

Update Omarchy, the kernel, and Intel graphics packages together:

```bash
omarchy update
omarchy system reboot
lspci -k -s 00:02.0
```

## Apply Configs with an Agent

Implement one reviewed section at a time in `setup.py` rather than copying an
entire configuration tree. Apply it to the live desktop when the user requests.
Before changing each destination, back up its existing contents and inspect
its current settings. Merge the documented overrides while retaining unrelated
user settings and Omarchy's default imports. Skip settings already applied.

### Custom plugin installation

The old plugin sources and installer were removed. Review each widget against
the installed Omarchy implementation before reintroducing custom code. Install any
reviewed user-owned plugins under `~/.config/omarchy/plugins/`, back up changed
destinations, and preserve executable permissions on collectors. Packaged
plugins under `/usr/share/omarchy/` stay untouched.

The automated setup uses the built-in `omarchy.clock` widget and leaves the
Agents configuration unchanged. The laptop's experimental Agents customization
uses `<username>.agents`. The reviewed power and workspace-display
customizations use the `<username>.power` and `<username>.workspaces` clones
created by Omarchy's CLI. Preserve widget positions and unrelated bar options
when applying these steps.

### Verification and recovery

Run the installer regression checks from the repository root. They use
temporary files and simulate sudo and package installation. The power widget
check reads the installed model when available.

```bash
.venv/bin/python -m unittest discover -s tests
```

Validate edited Lua files with `luac -p` and JSON files with
`python -m json.tool` before applying. Reload Hyprland and check
`hyprctl configerrors`; verify the native ten-workspace slots on each monitor.
Restart Omarchy Shell after installing reviewed plugins and verify the affected
widgets in the running shell. Restart Neovim to load its plugin overrides.

For a fresh installation, also complete the **Zathura** and **LaTeX and Carlito**
dependency checks. The compilation and PDF-viewing example is a separate manual
check. Routine setup must not compile or open sample PDFs. Verify prerequisites
from the installed system instead of relying on a previous machine's completion
history.

If a change fails validation, restore the affected files from the backups and
reload the affected component. Report what was applied and any remaining work.
The experimental GPU update and reboot are a separate optional operation;
perform them only when the user asks for that update.
