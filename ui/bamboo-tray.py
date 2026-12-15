#!/usr/bin/python3
import subprocess
from pathlib import Path
import gi
gi.require_version('Gtk', '3.0')
gi.require_version('XApp', '1.0')
gi.require_version('IBus', '1.0')
from gi.repository import GLib, Gtk, IBus, XApp

GLib.set_prgname('bamboo-tray')
IBus.init()
root = Path.home() / '.local'
bus = IBus.Bus()
bus.set_watch_ibus_signal(True)
icon = XApp.StatusIcon.new()
icon.set_name('Bamboo')
menu = Gtk.Menu()


def refresh(*args):
    engine = bus.get_global_engine() if bus.is_connected() else None
    name = engine.get_name() if engine else ''
    vi = name.split('::')[0] == 'Bamboo'
    icon.set_icon_name(str(root / 'share/ibus-bamboo/icons' / ('tray-v.svg' if vi else 'tray-e.svg')))
    icon.set_tooltip_text('Bamboo • ' + ('Tiếng Việt' if vi else 'Tiếng Anh') +
                          '\nNhấp để chuyển Việt / Anh. Chuột phải để mở cài đặt.')
    toggle.set_label('Chuyển sang tiếng Anh' if vi else 'Chuyển sang tiếng Việt')
    return vi


def change(*args):
    if bus.is_connected():
        bus.set_global_engine('xkb:us::eng' if refresh() else 'Bamboo')
        refresh()


def add(title, callback):
    item = Gtk.MenuItem(label=title)
    item.connect('activate', callback)
    menu.append(item)
    return item


toggle = add('Việt / Anh', change)
add('Bảng điều khiển…', lambda *_: subprocess.Popen([root / 'bin/bamboo-panel']))
menu.append(Gtk.SeparatorMenuItem())
add('Ẩn biểu tượng đến lần đăng nhập sau', lambda *_: Gtk.main_quit())
menu.show_all()
icon.set_secondary_menu(menu)
icon.connect('activate', lambda _, button, timestamp: change() if button == 1 else None)
for signal in ['global-engine-changed', 'connected', 'disconnected']:
    bus.connect(signal, refresh)
refresh()
icon.set_visible(True)
Gtk.main()
