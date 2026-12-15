#!/usr/bin/python3
"""V/E tray icon for IBus Bamboo.

Uses XApp.StatusIcon on Cinnamon, MATE and Xfce, and an AppIndicator on GNOME
(Ubuntu enables the AppIndicator extension by default).
"""
import os
import shutil
import subprocess

import gi
gi.require_version('Gtk', '3.0')
gi.require_version('IBus', '1.0')
from gi.repository import GLib, Gtk, IBus

ICONS = '/usr/share/ibus-bamboo/icons'
PANEL = shutil.which('bamboo-panel') or '/usr/bin/bamboo-panel'
US = 'xkb:us::eng'


def load_backend():
    gnome = 'GNOME' in os.environ.get('XDG_CURRENT_DESKTOP', '')
    for name in (('appindicator', 'xapp') if gnome else ('xapp', 'appindicator')):
        try:
            if name == 'xapp':
                gi.require_version('XApp', '1.0')
                from gi.repository import XApp
                return name, XApp
            gi.require_version('AyatanaAppIndicator3', '0.1')
            from gi.repository import AyatanaAppIndicator3
            return name, AyatanaAppIndicator3
        except (ValueError, ImportError):
            continue
    raise SystemExit('bamboo-tray: cần gir1.2-xapp-1.0 hoặc gir1.2-ayatanaappindicator3-0.1')


GLib.set_prgname('bamboo-tray')
IBus.init()
bus = IBus.Bus()
bus.set_watch_ibus_signal(True)
backend, lib = load_backend()
menu = Gtk.Menu()


def is_vietnamese():
    engine = bus.get_global_engine() if bus.is_connected() else None
    return bool(engine) and engine.get_name().split('::')[0] == 'Bamboo'


def refresh(*_):
    vi = is_vietnamese()
    name = 'tray-v' if vi else 'tray-e'
    state = 'Tiếng Việt' if vi else 'Tiếng Anh'
    if backend == 'xapp':
        icon.set_icon_name(os.path.join(ICONS, name + '.svg'))
        icon.set_tooltip_text(f'Bamboo • {state}\nNhấp để chuyển Việt / Anh. Chuột phải để mở menu.')
    else:
        icon.set_icon_full(name, 'Bamboo • ' + state)
    toggle.set_label('Chuyển sang tiếng Anh' if vi else 'Chuyển sang tiếng Việt')
    return vi


def change(*_):
    if bus.is_connected():
        bus.set_global_engine(US if is_vietnamese() else 'Bamboo')
        refresh()


def add(title, callback):
    item = Gtk.MenuItem(label=title)
    item.connect('activate', callback)
    menu.append(item)
    return item


toggle = add('Việt / Anh', change)
add('Bảng điều khiển…', lambda *_: subprocess.Popen(
    [PANEL], start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
menu.append(Gtk.SeparatorMenuItem())
add('Ẩn biểu tượng đến lần đăng nhập sau', lambda *_: Gtk.main_quit())
menu.show_all()

if backend == 'xapp':
    icon = lib.StatusIcon.new()
    icon.set_name('Bamboo')
    icon.set_secondary_menu(menu)
    icon.connect('activate', lambda _, button, timestamp: change() if button == 1 else None)
    icon.set_visible(True)
else:
    icon = lib.Indicator.new('bamboo-tray', 'tray-v', lib.IndicatorCategory.APPLICATION_STATUS)
    icon.set_icon_theme_path(ICONS)
    icon.set_title('Bamboo')
    icon.set_menu(menu)
    icon.set_secondary_activate_target(toggle)  # middle click toggles
    icon.set_status(lib.IndicatorStatus.ACTIVE)

for signal in ('global-engine-changed', 'connected', 'disconnected'):
    bus.connect(signal, refresh)
refresh()
Gtk.main()
