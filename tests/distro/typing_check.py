#!/usr/bin/python3
"""Type Telex keystrokes into a GTK entry through IBus and print the result.

Usage: typing_check.py KEYS
Prints the entry text on stdout, e.g. `tieengs vieetj ` -> `tiếng việt `.
"""
import os
import subprocess
import sys

import gi
gi.require_version('Gtk', '3.0')
from gi.repository import GLib, Gtk

keys = sys.argv[1]
win = Gtk.Window(title='bamboo-typing-check')
win.set_wmclass('bamboo-typing-check', 'Bamboo-typing-check')
entry = Gtk.Entry()
win.add(entry)
win.connect('destroy', Gtk.main_quit)
win.show_all()


def type_keys():
    wid = str(win.get_window().get_xid())
    subprocess.run(['xdotool', 'windowactivate', '--sync', wid], stderr=subprocess.DEVNULL)
    subprocess.run(['xdotool', 'windowfocus', '--sync', wid], stderr=subprocess.DEVNULL)
    entry.grab_focus()
    GLib.timeout_add(800, send)
    return False


def send():
    subprocess.run(['xdotool', 'type', '--delay', os.environ.get('TYPE_DELAY', '120'), keys])
    GLib.timeout_add(1500, finish)
    return False


def finish():
    print(entry.get_text())
    Gtk.main_quit()
    return False


GLib.timeout_add(1500, type_keys)
GLib.timeout_add(30000, Gtk.main_quit)
Gtk.main()
