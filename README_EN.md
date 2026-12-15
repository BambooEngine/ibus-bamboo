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
  - [First install](#first-install)
  - [Edge/Chrome extension](#edgechrome-extension)
  - [Updating](#updating)
  - [Rolling back](#rolling-back)
- [Usage](#usage)
  - [Turning Vietnamese on and off](#turning-vietnamese-on-and-off)
  - [Per-application input modes](#per-application-input-modes)
  - [Per-website input modes](#per-website-input-modes)
  - [Notes](#notes)

## Installation

Every distro installs with one command, `./install.sh`. You get the engine, the **GTK control panel** and the **V/E tray icon**.

| Desktop | V/E icon | Tested on |
|---|---|---|
| Linux Mint Cinnamon, MATE, Xfce | XApp: left-click toggles Vietnamese/English, right-click opens the menu | Linux Mint 22.3 (real machine) |
| Ubuntu GNOME | AppIndicator (enabled by default on Ubuntu): click to open the menu | Ubuntu 22.04, 24.04, 26.04 (Docker, no real GNOME session yet) |

An **Xorg (X11)** session works best.

<img src="docs/bamboo-panel.png" width="640" alt="Bamboo control panel, General page: typing method, charset, switch shortcut and default input mode">

### First install

**1. Get the source code**

```sh
sudo apt install git
git clone git@github.com:irisvn/ibus-bamboo.git ~/Dev/ibus-bamboo
```

**2. Install**

Run this in a regular terminal in your desktop session, as your normal user (no `sudo`; the script asks for your password when it needs it):

```sh
cd ~/Dev/ibus-bamboo && ./install.sh
```

The script:

1. Installs missing packages (Go, GTK, IBus, tray icon libraries, and so on).
2. Runs the tests and builds the engine.
3. Removes an old per-user install from `~/.local`, if there is one.
4. Installs the engine, control panel and V/E icon into `/usr`.
5. Restarts IBus.
6. Adds Bamboo to your input methods: **Settings → Keyboard → Input Sources** on GNOME, the IBus list elsewhere.
7. Starts the V/E icon.

If IBus isn't your input method framework yet (the Linux Mint default), the script selects it with `im-config`. Then **log out and back in**.

**3. Configure it in the control panel**

Open **Bamboo – Bộ gõ tiếng Việt** from the application menu or from the V/E icon's menu. The panel is in Vietnamese. On the **Chung** (General) page, set **Chế độ gõ** (input mode) to **3. ForwardKeyEvent I** (no underline), then click **Áp dụng** (Apply) or press <kbd>Ctrl</kbd>+<kbd>S</kbd>. The other pages:

- **Chính tả & dấu** (spelling & tone marks): free tone placement, new-style tone marks (hoà vs hòa), spell checking, free đ.
- **Gõ tắt** (macros): turn macros on and edit the macro table.
- **Ứng dụng** (applications): view, change or remove per-application and per-website input modes.
- **Phím tắt** (shortcuts): the input mode menu key (<kbd>Shift</kbd>+<kbd>~</kbd> by default), emoji, Unicode hex input.
- **Hệ thống** (system): the V/E icon, turning Vietnamese on at login (not on GNOME), the advanced editor.

Per-application modes still take precedence over the default mode. The Vietnamese/English switch shortcut applies to all of IBus.

**4. Restart any running applications** (Zed, browsers, and so on) so they reconnect to IBus.

To uninstall: `./install.sh --uninstall`. Your settings in `~/.config/ibus-bamboo` are kept.

These steps are tested automatically on clean Ubuntu 22.04, 24.04 and 26.04 with Docker: packages, build, install, upgrading from the old `~/.local` install, the control panel, the tray icon, typing through IBus on a virtual X server, and uninstalling. Rerun them with `tests/distro/run.sh` (needs Docker). This doesn't replace a real GNOME session: the IBus systemd service, Wayland and how GNOME shows the tray icon aren't covered.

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

After you change the code or pull new commits, run the installer again:

```sh
cd ~/Dev/ibus-bamboo
git pull
./install.sh
```

- Before replacing the engine, the script backs it up as `/usr/lib/ibus-bamboo/ibus-engine-bamboo.bak-<timestamp>`.
- To run the tests and build without installing: `./install.sh --build`.

To pull in new changes from the original project:

```sh
git remote add upstream https://github.com/BambooEngine/ibus-bamboo.git   # first time only
git fetch upstream
git merge upstream/master
./install.sh
```

### Rolling back

When an install replaces the engine, `./install.sh` prints the matching rollback command. On GNOME it looks like this:

```sh
sudo install -m755 /usr/lib/ibus-bamboo/ibus-engine-bamboo.bak-<timestamp> /usr/lib/ibus-bamboo/ibus-engine-bamboo
systemctl --user restart org.freedesktop.IBus.session.GNOME.service
```

Or `git checkout` an older commit and run `./install.sh` again.

## Usage

### Turning Vietnamese on and off

- To switch between English and Bamboo, press <kbd>Super</kbd>+<kbd>Space</kbd> (GNOME's input source shortcut). On Linux Mint, use the IBus switch shortcut (set in the Bamboo control panel or `ibus-setup`), or left-click the V/E icon. On every desktop you can also switch from the V/E icon's menu.
- The default typing method is **Telex**. You can switch to VNI, VIQR and others in the Bamboo control panel, or from the Bamboo menu in the GNOME top bar.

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
  On Linux Mint Cinnamon, IBus doesn't run under systemd, so use `ibus restart --type=direct`. `./install.sh` picks the right one.
- Prefer an **Xorg** session. IBus support for Wayland is still limited.
- Don't install the `ibus-bamboo` package from the PPA or apt alongside: it writes to the same places in `/usr`. `./install.sh` stops if it finds that package and tells you how to remove it (`sudo apt remove ibus-bamboo`).

## License

GNU General Public License v3.0, the same as the original project.
