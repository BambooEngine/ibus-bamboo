IBus Bamboo (fork)
==================

A Vietnamese input method for Linux. This is a fork of [BambooEngine/ibus-bamboo](https://github.com/BambooEngine/ibus-bamboo) (v0.8.5).

This fork sends text to applications **one character at a time**. That fixes these bugs:

- **Zed** (X11): letters go missing after a tone mark, e.g. `tieengs` becomes `tiếg`.
- **Web terminals in Edge/Chrome**: text disappears after a tone mark, e.g. `ps ãu` followed by `x` becomes `ps `.

The fork can also **use a different input mode for each website** in Edge/Chrome (with an extension). That fixes **PowerPoint Online** losing text in mode 3, e.g. `Giải pháp đề xuất` becoming `Giai pháp đe xúâ`: PowerPoint gets mode 1 while other sites keep mode 3.

[Tiếng Việt](README.md)

## Contents

- [Installation](#installation)
  - [First install (Ubuntu GNOME)](#first-install-ubuntu-gnome)
  - [First install (Linux Mint Cinnamon)](#first-install-linux-mint-cinnamon)
  - [Edge/Chrome extension](#edgechrome-extension)
  - [Updating](#updating)
  - [Rolling back](#rolling-back)
- [Usage](#usage)
  - [Turning Vietnamese on and off](#turning-vietnamese-on-and-off)
  - [Per-application input modes](#per-application-input-modes)
  - [Per-website input modes](#per-website-input-modes)
  - [Notes](#notes)

## Installation

There are two ways to install. **Pick only one**: both register an input method named `Bamboo` with IBus, and with both installed IBus only uses the one in `/usr`. The install scripts stop with an error if they find the other install.

| | Install into `/usr` | Per-user install |
|---|---|---|
| For | Ubuntu GNOME | Linux Mint Cinnamon |
| Tested on | Ubuntu 22.04, Xorg (X11) | Linux Mint 22.3, X11 |
| Needs `sudo` to install | Yes | No |
| GTK control panel, V/E tray icon | No | Yes |

Both work best in an **Xorg (X11)** session.

The README install steps are tested automatically on clean Ubuntu 22.04, 24.04 and 26.04 with Docker: packages, build, both install scripts, the control panel, and typing through IBus on a virtual X server. Rerun them with `tests/distro/run.sh` (needs Docker). This doesn't replace a real GNOME session: the IBus systemd service, Wayland and Settings → Input Sources aren't covered.

### First install (Ubuntu GNOME)

**1. Install the dependencies**

```sh
sudo apt install ibus git golang-go gcc libx11-dev libxtst-dev libgtk-3-dev
```

**2. Get the source code**

```sh
git clone git@github.com:irisvn/ibus-bamboo.git ~/Dev/ibus-bamboo
```

**3. Build and install**

Run this in a regular terminal, because it asks for your `sudo` password:

```sh
cd ~/Dev/ibus-bamboo && scripts/local-install.sh
```

The script runs the tests, builds the engine, installs it into `/usr` and restarts IBus. If bamboo isn't installed yet, it also installs the icons and the IBus component file.

**4. Add Bamboo to your input sources** (you only need to do this once)

Go to **Settings → Keyboard → Input Sources → +** and choose **Vietnamese → Vietnamese (Bamboo)**.

Or run:

```sh
gsettings set org.gnome.desktop.input-sources sources "[('xkb', 'us'), ('ibus', 'Bamboo')]"
```

**5. Restart any running applications** (Zed, browsers, and so on) so they reconnect to IBus.

### First install (Linux Mint Cinnamon)

This installs into `~/.local`, with a GTK control panel and a V/E icon in the system tray.

<img src="docs/bamboo-panel.png" width="640" alt="Bamboo control panel, General page: typing method, charset, switch shortcut and default input mode">

**1. Install the dependencies**

```sh
sudo apt install ibus git make golang-go gcc libx11-dev libxtst-dev libgtk-3-dev python3-gi gir1.2-gtk-3.0 gir1.2-ibus-1.0 gir1.2-xapp-1.0
```

If IBus isn't your input method framework yet, open **Menu → Input Method** (`im-config`), choose **IBus**, then log out and back in.

**2. Get the source code**

```sh
git clone git@github.com:irisvn/ibus-bamboo.git ~/Dev/ibus-bamboo
```

**3. Build and install** (no `sudo` needed)

```sh
cd ~/Dev/ibus-bamboo
make
scripts/install-user
ibus restart --type=direct
```

**4. Add Bamboo to your input methods** (you only need to do this once)

Run `ibus-setup`, open the **Input Method** tab and add **Vietnamese → Bamboo** and **English (US)**.

**5. Configure it in the control panel**

Open **Bamboo – Bộ gõ tiếng Việt** from the application menu. The panel is in Vietnamese. On the **Chung** (General) page, set **Chế độ gõ** (input mode) to **3. ForwardKeyEvent I** (no underline), then click **Áp dụng** (Apply) or press <kbd>Ctrl</kbd>+<kbd>S</kbd>. The other pages:

- **Chính tả & dấu** (spelling & tone marks): free tone placement, new-style tone marks (hoà vs hòa), spell checking, free đ.
- **Gõ tắt** (macros): turn macros on and edit the macro table.
- **Ứng dụng** (applications): view, change or remove per-application and per-website input modes.
- **Phím tắt** (shortcuts): the input mode menu key (<kbd>Shift</kbd>+<kbd>~</kbd> by default), emoji, Unicode hex input.
- **Hệ thống** (system): turn on at login, the V/E tray icon, the advanced editor.

Per-application modes still take precedence over the default mode. The Vietnamese/English switch shortcut applies to all of IBus.

**6. The V/E icon**

The script adds two **Startup Applications** entries that turn on Bamboo and the V/E icon from your next login. To show the icon right away, run `~/.local/bin/bamboo-tray &` once. Left-click toggles Vietnamese/English, right-click opens the control panel.

**7. Restart any running applications** so they reconnect to IBus.

#### Installed both ways by mistake

If `scripts/install-user` says `Bamboo đã được cài vào /usr`, or the control panel has no effect, remove the `/usr` install and reinstall the per-user one:

```sh
cd ~/Dev/ibus-bamboo
sudo make uninstall PREFIX=/usr
make
scripts/install-user
ibus restart --type=direct
```

To check, this should print a path under `~/.local`:

```sh
ibus read-cache | grep -o '<exec>[^<]*bamboo[^<]*</exec>'
```

### Edge/Chrome extension

Optional. You only need it to use a different input mode per website (see [Per-website input modes](#per-website-input-modes)).

**1. Load the extension**

1. Open `edge://extensions` (Chrome: `chrome://extensions`).
2. Turn on **Developer mode**.
3. Click **Load unpacked** and pick `~/Dev/ibus-bamboo/extension/bamboo-tab-tag`.
4. Pin the **Bamboo Tab Tag** icon to the toolbar to open the input mode overview.

The browser warns that the extension can "read and change all your data on all websites". It needs to run on every site, but it only adds an invisible tag to the tab title and neither reads nor sends any data.

**2. Register the native host** (lets the overview read bamboo's config)

```sh
~/Dev/ibus-bamboo/extension/bamboo-tab-tag/native-host/install.sh
```

No `sudo` needed. It writes manifests into `~/.config/{microsoft-edge,google-chrome,chromium}/NativeMessagingHosts/`. Remove them with `install.sh --remove`.

**3. Reload (F5) open tabs** so the extension tags them.

After updating the source (`git pull`), open `edge://extensions` and click the reload button ↻ of Bamboo Tab Tag.

### Updating

After you change the code or pull new commits, run the same install commands again.

Ubuntu GNOME (installed into `/usr`):

```sh
cd ~/Dev/ibus-bamboo
git pull
scripts/local-install.sh
```

Linux Mint Cinnamon (per-user install):

```sh
cd ~/Dev/ibus-bamboo
git pull
make
scripts/install-user
ibus restart --type=direct
```

With `scripts/local-install.sh`:

- Before replacing anything, the script backs up the current engine as `/usr/lib/ibus-bamboo/ibus-engine-bamboo.bak-<timestamp>`.
- If the new build is identical to the installed engine, the script does nothing.
- To run the tests and build without installing: `scripts/local-install.sh --build`.

To pull in new changes from the original project:

```sh
git remote add upstream https://github.com/BambooEngine/ibus-bamboo.git   # first time only
git fetch upstream
git merge upstream/master
scripts/local-install.sh   # or: make && scripts/install-user && ibus restart --type=direct
```

### Rolling back

For the `/usr` install: after each install, `scripts/local-install.sh` prints the matching rollback command. On GNOME it looks like this:

```sh
sudo install -m755 /usr/lib/ibus-bamboo/ibus-engine-bamboo.bak-<timestamp> /usr/lib/ibus-bamboo/ibus-engine-bamboo
systemctl --user restart org.freedesktop.IBus.session.GNOME.service
```

For the per-user install: `git checkout` an older commit, then run `make && scripts/install-user && ibus restart --type=direct` again.

## Usage

### Turning Vietnamese on and off

- To switch between English and Bamboo, press <kbd>Super</kbd>+<kbd>Space</kbd> (GNOME's input source shortcut). On Linux Mint, use the IBus switch shortcut (set in the Bamboo control panel or `ibus-setup`), or left-click the V/E icon.
- The default typing method is **Telex**. You can switch to VNI, VIQR and others from the Bamboo menu in the GNOME top bar, or in the Bamboo control panel on Linux Mint.

### Per-application input modes

Each application keeps its own **input mode**. An *input mode* is different from a *typing method* (Telex, VNI, and so on).

To change the input mode, click a text field in the application, press <kbd>Shift</kbd>+<kbd>~</kbd>, then press the matching number:

| No. | Mode | Notes |
|---|---|---|
| 1 | Pre-edit | Underlines text while you type; the most reliable mode |
| 2 | Surrounding Text | No underline; the application must support it |
| 3 | ForwardKeyEvent I | No underline; works with most applications |
| 4 | ForwardKeyEvent II | No underline; corrects text with Shift+Left |
| 5 | Forward as commit | No underline; **don't use it in Edge/Chrome**, which get the wrong characters |
| 6 | XTestFakeKeyEvent | No underline; simulates key presses at the X11 level |
| 7 | Exclude | Turns off Vietnamese input for this application |

Recommended modes:

| Application | Mode |
|---|---|
| Zed | 3 |
| Edge / Chrome (including web terminals) | 3 |
| PowerPoint, Word, Excel on the web | 1 (needs the extension, see below) |
| VS Code, JetBrains IDEs, terminals | 3 |
| Other applications | 3, or 1 if you run into problems |

### Per-website input modes

Requires the [extension](#edgechrome-extension). It adds an invisible tag with the site name (e.g. `docs.google.com`) to each tab title. Word, Excel and PowerPoint document editors on the web get the tag `office365`. Bamboo reads the tag and treats each site as a separate application.

- **Set a site's mode:** open a tab of the site, click a text field, press <kbd>Shift</kbd>+<kbd>~</kbd> and pick a number. The last menu line shows the site, e.g. `Microsoft-edge@docs.google.com`.
- Sites without their own mode use the browser's mode.
- **See the modes of open tabs:** click the Bamboo Tab Tag icon. It lists each tab with the mode it uses and whether that mode is the site's own, the browser's or the default. Click a row to switch to that tab.

For PowerPoint Online, open a presentation, press <kbd>Shift</kbd>+<kbd>~</kbd> in a text box and pick **1**. Every Office document then uses mode 1. In this mode PowerPoint always underlines the word being typed, and bamboo cannot turn that underline off.

Without the extension, bamboo still recognizes an Office tab when its title shows a `.pptx`, `.docx` or `.xlsx` file name. New documents that have not been named yet are not recognized.

Choices are saved in `~/.config/ibus-bamboo/ibus-bamboo.config.json`, for example:

```json
"InputModeMapping": {
  "microsoft-edge:Microsoft-edge": 3,
  "microsoft-edge:Microsoft-edge@office365": 1
}
```

Browser pages (`edge://`, the PDF viewer, the extension store) cannot run extensions, so they always use the browser's mode. Web app (PWA) windows keep the mode set for that app.

### Notes

- To type `~`, press <kbd>Shift</kbd>+<kbd>~</kbd> twice.
- **On Ubuntu GNOME, don't use `ibus restart`.** On Ubuntu 22.04 it stops IBus without starting it again. To restart IBus, use:
  ```sh
  systemctl --user restart org.freedesktop.IBus.session.GNOME.service
  ```
  On Linux Mint Cinnamon, IBus doesn't run under systemd, so use `ibus restart --type=direct`.
- Prefer an **Xorg** session. IBus support for Wayland is still limited.
- Reinstalling `ibus-bamboo` from the PPA or apt overwrites this fork's engine. If that happens, run `scripts/local-install.sh` again. The per-user install needs the apt package removed (`sudo apt remove ibus-bamboo`), otherwise IBus uses the package's engine.

## License

GNU General Public License v3.0, the same as the original project.
