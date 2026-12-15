#!/usr/bin/python3
"""Drive the installed Bamboo control panel: screenshot every page, change
settings, press Apply and check what was written.

Usage: panel_check.py PANEL_SCRIPT OUT_DIR
Exits non-zero on failure.
"""
import importlib.machinery
import json
import sys
from pathlib import Path

panel_path, out = sys.argv[1], Path(sys.argv[2])
mod = importlib.machinery.SourceFileLoader('panel', panel_path).load_module()
from gi.repository import GLib, Gdk, Gtk  # noqa: E402  (versions set by the panel)

failures = []


def check(name, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + name + (f' ({detail})' if detail else ''))
    if not ok:
        failures.append(name)


w = mod.Panel()
w.show_all()
w.hotkey_capture_row.set_visible(w.hotkey_radios[-1].get_active())
check('panel connects to IBus', w.bus.is_connected())
check('panel starts without unsaved changes', not w.dirty)
pages = ['general', 'spelling', 'macros', 'apps', 'shortcuts', 'system']


def screenshot(name):
    import cairo
    x, y = w.get_titlebar().translate_coordinates(w, 0, 0)
    a = w.get_child().get_allocation()
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, a.width, a.y + a.height - y)
    cr = cairo.Context(surface)
    cr.translate(-x, -y)
    w.draw(cr)
    surface.write_to_png(str(out / f'panel-{name}.png'))


def step(i=[0]):
    if i[0]:
        try:
            screenshot(pages[i[0] - 1])
        except Exception as exc:  # screenshots are a bonus, not a test
            print('NOTE screenshot failed:', exc)
    if i[0] < len(pages):
        w.stack.set_visible_child_name(pages[i[0]])
        i[0] += 1
        return True
    run_apply()
    Gtk.main_quit()
    return False


def run_apply():
    w.method.set_active_id('Telex')
    w.mode.set_active_id('3')
    w.new_tone.set_active(True)
    w.macro_on.set_active(True)
    w.macros.append(['tp', 'thành phố'])
    check('editing marks the panel dirty', w.dirty)
    ok = w.apply()
    check('apply succeeds', ok, w.status.get_text())
    cfg = json.loads(mod.CONFIG.read_text())
    check('config: default input mode 3', cfg['DefaultInputMode'] == 3, cfg['DefaultInputMode'])
    check('config: new tone style (Flags bit 2 off)', not cfg['Flags'] & 2, cfg['Flags'])
    check('config: macros enabled (IBflags bit 2)', bool(cfg['IBflags'] & 2), cfg['IBflags'])
    macro = mod.MACRO.read_text()
    check('macro file keeps header', macro.startswith(mod.MACRO_HEADER))
    check('macro file has new entry', 'tp:thành phố' in macro.splitlines())
    w.macros.append(['bad:key', 'x'])
    check('apply rejects a macro containing ":"', not w.apply())
    w.macros.remove(w.macros.get_iter(len(w.macros) - 1))
    engine = w.bus.get_global_engine()
    check('Bamboo is the active engine after apply',
          engine is not None and engine.get_name() == 'Bamboo')


GLib.timeout_add(700, step)
GLib.timeout_add(60000, Gtk.main_quit)
Gtk.main()
sys.exit(1 if failures else 0)
