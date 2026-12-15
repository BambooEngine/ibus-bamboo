#!/usr/bin/python3
"""Settings window for IBus Bamboo (installed by ./install.sh)."""
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import gi
gi.require_version('Gdk', '3.0')
gi.require_version('Gtk', '3.0')
gi.require_version('IBus', '1.0')
from gi.repository import Gdk, GdkPixbuf, Gio, GLib, Gtk, IBus, Pango

HOME = Path.home()
ENGINE = Path('/usr/lib/ibus-bamboo/ibus-engine-bamboo')
TRAY = shutil.which('bamboo-tray') or '/usr/bin/bamboo-tray'
CONFIG_DIR = HOME / '.config/ibus-bamboo'
CONFIG = CONFIG_DIR / 'ibus-bamboo.config.json'
MACRO = CONFIG_DIR / 'ibus-bamboo.macro.text'
MACRO_HEADER = '# DO NOT DELETE THIS LINE*** version=1 ***'
AUTOSTART = HOME / '.config/autostart'
SYSTEM_AUTOSTART = Path('/etc/xdg/autostart')
GNOME = 'GNOME' in os.environ.get('XDG_CURRENT_DESKTOP', '')
US = 'xkb:us::eng'
HOT = Gio.Settings.new('org.freedesktop.ibus.general.hotkey')

# Run from the source tree when the assets sit next to this file.
HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent if (HERE / 'bamboo-panel.css').exists() and (HERE.parent / 'icons').exists() \
    else Path('/usr/share/ibus-bamboo')
CSS = HERE / 'bamboo-panel.css' if (HERE / 'bamboo-panel.css').exists() else ASSETS / 'bamboo-panel.css'
LOGO = str(ASSETS / 'icons/bamboo-panel.svg')

# bamboo-core Flags
F_FREE_TONE, F_STD_TONE, F_AUTOCORRECT = 1, 2, 4
F_DEFAULT = 7
# config.IBflags
IB_MACRO, IB_SPELL, IB_RESTORE, IB_DD_FREE, IB_NO_UNDERLINE = 2, 16, 32, 64, 128
IB_SPELL_RULES, IB_SPELL_DICTS, IB_MACRO_CAPS = 256, 512, 32768
IB_DEFAULT = 1081840
# Shortcuts: pairs of (IBus modifier mask, lower-case keyval)
SHORTCUTS_DEFAULT = [1, 126, 0, 0, 0, 0, 0, 0, 5, 117]
SHORTCUTS = [
    (0, 'Mở menu chế độ gõ', 'Trong một ứng dụng, mở menu chọn chế độ gõ riêng cho ứng dụng đó.'),
    (2, 'Khôi phục phím vừa gõ', 'Bỏ dấu của từ đang gõ, trả lại đúng các phím đã nhấn.'),
    (4, 'Chuyển Việt / Anh nội bộ', 'Tạm tắt tiếng Việt mà không đổi bộ gõ IBus.'),
    (6, 'Chọn emoji', 'Mở bảng chọn emoji.'),
    (8, 'Nhập mã Unicode (hex)', 'Gõ mã hex rồi nhấn Space để ra ký tự.'),
]
IBUS_SHIFT, IBUS_CTRL, IBUS_ALT, IBUS_SUPER = 1, 4, 8, 64

MODES = {
    1: ('Pre-edit', 'Có gạch chân khi đang gõ. Ổn định nhất.'),
    2: ('Surrounding Text', 'Không gạch chân. Cần ứng dụng hỗ trợ.'),
    3: ('ForwardKeyEvent I', 'Không gạch chân. Dùng được với hầu hết ứng dụng.'),
    4: ('ForwardKeyEvent II', 'Không gạch chân, sửa từ bằng Shift+Left.'),
    5: ('Forward as commit', 'Không gạch chân. Không dùng cho Edge/Chrome.'),
    6: ('XTestFakeKeyEvent', 'Không gạch chân, giả lập phím ở mức X11.'),
    7: ('Loại trừ', 'Không gõ tiếng Việt trong ứng dụng này.'),
}
HOTKEYS = [('<Control>space', 'Ctrl + Space'), ('<Alt>z', 'Alt + Z'), ('<Super>space', 'Super + Space')]


def spawn(*args):
    """Start a detached helper that does not hold on to our stdout/stderr."""
    return subprocess.Popen([str(a) for a in args], start_new_session=True, stdin=subprocess.DEVNULL,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def engine_settings():
    return json.loads(subprocess.check_output([str(ENGINE), '-settings-json']))


def engine_version():
    try:
        return subprocess.check_output([str(ENGINE), '-version'], text=True).strip()
    except (OSError, subprocess.SubprocessError):
        return '?'


def read_macros():
    header, rows = [], []
    if MACRO.exists():
        for line in MACRO.read_text(encoding='utf-8').splitlines():
            text = line.strip()
            if not text or text.startswith(('#', ';')):
                if not rows:
                    header.append(line)
                continue
            parts = text.split(':')
            if len(parts) == 2:
                rows.append((parts[0].strip(), parts[1].strip()))
    if not header or header[0] != MACRO_HEADER:
        header.insert(0, MACRO_HEADER)
    return header, rows


def atomic_write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile('w', dir=path.parent, delete=False, encoding='utf-8') as tmp:
        tmp.write(text)
    Path(tmp.name).replace(path)


def autostart_file(name):
    """The user's override in ~/.config/autostart wins over /etc/xdg/autostart (XDG spec)."""
    user = AUTOSTART / name
    return user if user.exists() else SYSTEM_AUTOSTART / name


def autostart_enabled(name):
    path = autostart_file(name)
    if not path.exists():
        return False
    text = path.read_text()
    return 'X-GNOME-Autostart-enabled=false' not in text and 'Hidden=true' not in text


def set_autostart(name, enabled):
    source = autostart_file(name)
    if not source.exists() or autostart_enabled(name) == enabled:
        return
    lines = [l for l in source.read_text().splitlines()
             if not l.startswith(('X-GNOME-Autostart-enabled=', 'Hidden='))]
    lines.append('X-GNOME-Autostart-enabled=' + ('true' if enabled else 'false'))
    atomic_write(AUTOSTART / name, '\n'.join(lines) + '\n')


def tray_running():
    return subprocess.run(['pgrep', '-f', 'python3 .*bin/bamboo-tray'],
                          stdout=subprocess.DEVNULL).returncode == 0


def shortcut_label(mask, keyval):
    if not keyval:
        return 'Không dùng'
    mods = Gdk.ModifierType(0)
    for ibus_bit, gdk_bit in ((IBUS_SHIFT, Gdk.ModifierType.SHIFT_MASK),
                              (IBUS_CTRL, Gdk.ModifierType.CONTROL_MASK),
                              (IBUS_ALT, Gdk.ModifierType.MOD1_MASK),
                              (IBUS_SUPER, Gdk.ModifierType.SUPER_MASK)):
        if mask & ibus_bit:
            mods |= gdk_bit
    return Gtk.accelerator_get_label(keyval, mods) or chr(keyval)


def app_label(key):
    app = key.split(':', 1)[-1]
    site = ''
    if '@' in app:
        app, site = app.split('@', 1)
    app = app.replace('-', ' ').strip().title() or key
    if site == 'office365':
        site = 'Word / Excel / PowerPoint trên web'
    return app, site


class ShortcutButton(Gtk.Button):
    """Click, then press a key combination. Backspace clears, Escape cancels."""

    def __init__(self, mask, keyval, on_change, allow_bare=False):
        super().__init__()
        self.mask, self.keyval = mask, keyval
        self.on_change = on_change
        self.allow_bare = allow_bare
        self.listening = False
        self.get_style_context().add_class('shortcut')
        self.connect('clicked', self.start)
        self.connect('key-press-event', self.on_key)
        self.connect('focus-out-event', lambda *_: self.stop())
        self.refresh()

    def refresh(self):
        self.set_label('Nhấn tổ hợp phím…' if self.listening else shortcut_label(self.mask, self.keyval))
        ctx = self.get_style_context()
        (ctx.remove_class if self.keyval or self.listening else ctx.add_class)('unset')

    def start(self, *_):
        self.listening = True
        self.get_style_context().add_class('listening')
        self.refresh()

    def stop(self):
        self.listening = False
        self.get_style_context().remove_class('listening')
        self.refresh()

    def set_value(self, mask, keyval):
        self.mask, self.keyval = mask, keyval
        self.refresh()

    def on_key(self, _, event):
        if not self.listening:
            return False
        if event.is_modifier:
            return True
        key = event.keyval
        state = event.state & Gtk.accelerator_get_default_mod_mask()
        if key == Gdk.KEY_Escape and not state:
            self.stop()
            return True
        if key in (Gdk.KEY_BackSpace, Gdk.KEY_Delete) and not state:
            self.mask, self.keyval = 0, 0
        else:
            mask = 0
            if state & Gdk.ModifierType.SHIFT_MASK:
                mask |= IBUS_SHIFT
            if state & Gdk.ModifierType.CONTROL_MASK:
                mask |= IBUS_CTRL
            if state & Gdk.ModifierType.MOD1_MASK:
                mask |= IBUS_ALT
            if state & (Gdk.ModifierType.SUPER_MASK | Gdk.ModifierType.MOD4_MASK):
                mask |= IBUS_SUPER
            if not mask and not self.allow_bare:
                self.set_label('Cần kèm Ctrl, Alt, Shift hoặc Super')
                return True
            self.mask, self.keyval = mask, Gdk.keyval_to_lower(key)
        self.stop()
        self.on_change()
        return True


class Panel(Gtk.Window):
    def __init__(self):
        IBus.init()
        # Connect before any GTK entry exists: the GTK IBus module shares this
        # singleton bus and would otherwise leave it connecting asynchronously.
        self.bus = IBus.Bus()
        super().__init__(title='Bamboo · Bộ gõ tiếng Việt')
        self.set_name('bamboo')
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_default_size(820, 690)
        self.set_icon_from_file(LOGO)
        css = Gtk.CssProvider()
        css.load_from_path(str(CSS))
        Gtk.StyleContext.add_provider_for_screen(
            self.get_screen(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        self.connect('delete-event', self.on_close)
        self.connect('key-press-event', self.on_key)

        data = engine_settings()
        self.cfg = data['config']
        if CONFIG.exists():
            self.cfg.update(json.loads(CONFIG.read_text(encoding='utf-8')))
        self.charsets = data['charsets']
        self.loading = True
        self.dirty = False

        header = Gtk.HeaderBar(show_close_button=True)
        header.set_title('Bamboo')
        header.set_subtitle('Bộ gõ tiếng Việt · phiên bản ' + engine_version())
        header.pack_start(Gtk.Image.new_from_pixbuf(
            GdkPixbuf.Pixbuf.new_from_file_at_size(LOGO, 28, 28)))
        self.badge = self.label('', 'badge')
        header.pack_end(self.badge)
        self.set_titlebar(header)

        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.add(outer)
        main = Gtk.Box()
        outer.pack_start(main, True, True, 0)
        self.stack = Gtk.Stack(transition_type=Gtk.StackTransitionType.CROSSFADE,
                               transition_duration=120)
        sidebar = Gtk.StackSidebar(stack=self.stack)
        sidebar.set_size_request(190, -1)
        main.pack_start(sidebar, False, False, 0)
        main.pack_start(self.stack, True, True, 0)

        self.page_general()
        self.page_spelling()
        self.page_macros()
        self.page_apps()
        self.page_shortcuts()
        self.page_system()

        outer.add(Gtk.Separator())
        footer = Gtk.Box(spacing=8)
        footer.get_style_context().add_class('footer')
        outer.add(footer)
        reset = Gtk.Button(label='Khôi phục mặc định')
        reset.set_relief(Gtk.ReliefStyle.NONE)
        reset.connect('clicked', self.defaults)
        footer.add(reset)
        self.status = self.label('', 'caption')
        self.status.set_ellipsize(Pango.EllipsizeMode.END)
        footer.pack_start(self.status, True, True, 8)
        self.apply_button = Gtk.Button(label='Áp dụng')
        self.apply_button.get_style_context().add_class('apply')
        self.apply_button.set_tooltip_text('Lưu và tải lại Bamboo (Ctrl+S)')
        self.apply_button.connect('clicked', self.apply)
        close = Gtk.Button(label='Đóng')
        close.connect('clicked', lambda *_: self.on_close())
        footer.pack_end(self.apply_button, False, False, 0)
        footer.pack_end(close, False, False, 0)

        self.bus.set_watch_ibus_signal(True)
        for signal in ('connected', 'disconnected', 'global-engine-changed'):
            self.bus.connect(signal, self.update_badge)
        self.update_badge()
        self.loading = False
        self.set_dirty(False)

    # ---------- small widget helpers ----------

    @staticmethod
    def label(text, style=None, wrap=False):
        widget = Gtk.Label(label=text, xalign=0)
        if style:
            widget.get_style_context().add_class(style)
        if wrap:
            widget.set_line_wrap(True)
            widget.set_max_width_chars(60)
        return widget

    def add_page(self, name, title, intro):
        scroll = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        box.get_style_context().add_class('page')
        box.add(self.label(title, 'heading'))
        if intro:
            box.add(self.label(intro, 'caption', wrap=True))
        scroll.add(box)
        self.stack.add_titled(scroll, name, title)
        return box

    def group(self, parent, title=None):
        if title:
            parent.add(self.label(title, 'group-title'))
        frame = Gtk.ListBox(selection_mode=Gtk.SelectionMode.NONE)
        frame.get_style_context().add_class('group')
        parent.add(frame)
        return frame

    def row(self, group, title, subtitle, widget, expand_widget=False):
        row = Gtk.ListBoxRow(activatable=False)
        box = Gtk.Box(spacing=16)
        box.get_style_context().add_class('row')
        text = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2, valign=Gtk.Align.CENTER)
        text.add(self.label(title, 'field'))
        row.caption = self.label(subtitle or '', 'caption', wrap=True)
        if subtitle is not None:
            text.add(row.caption)
        box.pack_start(text, not expand_widget, True, 0)
        if widget is not None:
            widget.set_valign(Gtk.Align.CENTER)
            box.pack_end(widget, expand_widget, expand_widget, 0)
        row.add(box)
        group.add(row)
        return row

    def switch(self, group, title, subtitle, active):
        sw = Gtk.Switch(active=active)
        sw.get_accessible().set_name(title)
        sw.connect('notify::active', self.changed)
        self.row(group, title, subtitle, sw)
        return sw

    def combo(self, values, active):
        box = Gtk.ComboBoxText()
        for key, text in values:
            box.append(str(key), text)
        box.set_active_id(str(active))
        box.connect('changed', self.changed)
        return box

    # ---------- pages ----------

    def page_general(self):
        page = self.add_page('general', 'Chung', None)
        cfg = self.cfg
        typing = self.group(page, 'Kiểu gõ')
        methods = sorted(cfg['InputMethodDefinitions'], key=lambda s: (s not in ('Telex', 'VNI'), s))
        self.method = self.combo([(m, m) for m in methods], cfg['InputMethod'])
        self.row(typing, 'Kiểu gõ', 'Telex, VNI, VIQR…', self.method)
        self.charset = self.combo([(c, c) for c in sorted(self.charsets, key=lambda s: (s != 'Unicode', s))],
                                  cfg['OutputCharset'])
        self.row(typing, 'Bảng mã', 'Nên dùng Unicode, trừ khi cần tương thích phần mềm cũ.', self.charset)

        switch = self.group(page, 'Chuyển Việt / Anh')
        keys = Gtk.Box(spacing=6)
        keys.get_style_context().add_class('linked')
        self.hotkey_radios = []
        triggers = HOT.get_strv('triggers')
        self.initial_trigger = triggers[0] if triggers else ''
        for accel, name in HOTKEYS:
            b = Gtk.RadioButton.new_with_label_from_widget(
                self.hotkey_radios[0] if self.hotkey_radios else None, name)
            b.set_mode(False)
            b.accel = accel
            b.connect('toggled', self.changed)
            self.hotkey_radios.append(b)
            keys.add(b)
        custom = Gtk.RadioButton.new_from_widget(self.hotkey_radios[0])
        custom.set_mode(False)
        custom.accel = None
        custom.connect('toggled', self.on_custom_hotkey)
        self.hotkey_radios.append(custom)
        keys.add(custom)
        self.custom_hotkey = self.initial_trigger
        self.refresh_custom_hotkey()
        for b in self.hotkey_radios:
            if b.accel == self.initial_trigger:
                b.set_active(True)
                break
        else:
            custom.set_active(True)
        self.row(switch, 'Phím chuyển', 'Dùng chung cho IBus.', keys)
        self.hotkey_capture = ShortcutButton(0, 0, self.on_hotkey_captured)
        self.hotkey_capture.set_no_show_all(True)
        self.hotkey_capture_row = self.row(switch, 'Tự chọn phím chuyển',
                                           'Bấm vào nút rồi nhấn tổ hợp phím mới.', self.hotkey_capture)
        self.hotkey_capture_row.set_no_show_all(True)

        mode = self.group(page, 'Chế độ gõ mặc định')
        self.mode = self.combo([(k, f'{k}. {v[0]}') for k, v in MODES.items() if k != 7],
                               cfg['DefaultInputMode'] if cfg['DefaultInputMode'] in range(1, 7) else 1)
        self.mode.connect('changed', self.update_mode_hint)
        self.mode_hint = self.row(mode, 'Chế độ gõ', '', self.mode).caption
        self.update_mode_hint()

        page.add(self.label('Gõ thử', 'group-title'))
        self.test = Gtk.Entry(placeholder_text='Gõ thử tiếng Việt sau khi nhấn Áp dụng…')
        self.test.set_icon_from_icon_name(Gtk.EntryIconPosition.PRIMARY, 'input-keyboard-symbolic')
        self.test.set_icon_from_icon_name(Gtk.EntryIconPosition.SECONDARY, 'edit-clear-symbolic')
        self.test.connect('icon-release', lambda entry, pos, event: entry.set_text(''))
        page.add(self.test)

    def page_spelling(self):
        page = self.add_page('spelling', 'Chính tả & dấu', None)
        flags, ib = self.cfg['Flags'], self.cfg['IBflags']
        tone = self.group(page, 'Đặt dấu')
        self.free_tone = self.switch(tone, 'Bỏ dấu tự do',
                                     'Gõ dấu ở cuối từ, ví dụ "tieengs" hoặc "tiêngs" đều ra "tiếng".',
                                     bool(flags & F_FREE_TONE))
        self.new_tone = self.switch(tone, 'Đặt dấu kiểu mới',
                                    'Bật: hoà, thuý, khoẻ. Tắt: hòa, thúy, khỏe.',
                                    not flags & F_STD_TONE)
        self.dd_free = self.switch(tone, 'Gõ đ tự do',
                                   'Gõ "d" ở bất kỳ đâu trong từ để thành "đ", ví dụ "dongd" ra "đong".',
                                   bool(ib & IB_DD_FREE))
        self.no_underline = self.switch(tone, 'Ẩn gạch chân ở chế độ Pre-edit',
                                        'Một số ứng dụng vẫn tự vẽ gạch chân.',
                                        bool(ib & IB_NO_UNDERLINE))

        spell = self.group(page, 'Chính tả')
        self.spell = self.switch(spell, 'Kiểm tra chính tả',
                                 'Không bỏ dấu cho từ không phải tiếng Việt, ví dụ "windows".',
                                 bool(ib & IB_SPELL))
        self.spell_method = self.combo([('rules', 'Luật ghép vần'), ('dicts', 'Từ điển')],
                                       'dicts' if ib & IB_SPELL_DICTS else 'rules')
        self.spell_method_row = self.row(spell, 'Cách kiểm tra',
                                         'Từ điển chặt hơn nhưng có thể chặn tên riêng.', self.spell_method)
        self.restore = self.switch(spell, 'Tự khôi phục từ sai chính tả',
                                   'Khi gõ xong một từ không hợp lệ, trả lại đúng các phím đã nhấn.',
                                   bool(ib & IB_RESTORE))
        self.spell.connect('notify::active', self.update_sensitivity)

    def page_macros(self):
        page = self.add_page('macros', 'Gõ tắt',
                             'Gõ chữ viết tắt rồi nhấn Space hoặc dấu câu để thay bằng cụm đầy đủ.')
        ib = self.cfg['IBflags']
        opts = self.group(page)
        self.macro_on = self.switch(opts, 'Bật gõ tắt', None, bool(ib & IB_MACRO))
        self.macro_caps = self.switch(opts, 'Tự viết hoa theo chữ tắt',
                                      '"vn" ra "Việt Nam", "VN" ra "VIỆT NAM".', bool(ib & IB_MACRO_CAPS))
        self.macro_on.connect('notify::active', self.update_sensitivity)

        self.macro_header, rows = read_macros()
        self.macros = Gtk.ListStore(str, str)
        for key, value in rows:
            self.macros.append([key, value])
        self.macros.connect('row-changed', self.changed)
        self.macros.connect('row-deleted', self.changed)
        self.macro_query = ''
        filtered = self.macros.filter_new()
        filtered.set_visible_func(self.macro_visible)
        self.macro_filter = filtered

        tools = Gtk.Box(spacing=6)
        search = Gtk.SearchEntry(placeholder_text='Tìm gõ tắt…')
        search.connect('search-changed', self.on_macro_search)
        tools.pack_start(search, True, True, 0)
        add = Gtk.Button.new_from_icon_name('list-add-symbolic', Gtk.IconSize.BUTTON)
        add.set_tooltip_text('Thêm gõ tắt')
        add.connect('clicked', self.add_macro)
        remove = Gtk.Button.new_from_icon_name('list-remove-symbolic', Gtk.IconSize.BUTTON)
        remove.set_tooltip_text('Xoá dòng đang chọn')
        remove.connect('clicked', self.remove_macro)
        self.samples = [tuple(p.strip() for p in l.lstrip('#').split(':'))
                        for l in self.macro_header[1:] if l.startswith('#') and l.count(':') == 1
                        and not l.lstrip('#').startswith(' ')]
        sample = Gtk.Button(label='Thêm gõ tắt mẫu')
        sample.set_tooltip_text(', '.join(k for k, _ in self.samples))
        sample.connect('clicked', self.add_samples)
        sample.set_no_show_all(True)
        sample.set_visible(bool(self.samples) and not rows)
        self.sample_button = sample
        tools.add(sample)
        tools.add(add)
        tools.add(remove)
        page.add(tools)
        self.macro_tools = tools

        view = Gtk.TreeView(model=filtered)
        view.get_style_context().add_class('table')
        for col, (title, width) in enumerate([('Viết tắt', 140), ('Thay bằng', 300)]):
            cell = Gtk.CellRendererText(editable=True, xpad=10, ypad=6)
            cell.connect('edited', self.on_macro_edited, col)
            column = Gtk.TreeViewColumn(title, cell, text=col)
            column.set_min_width(width)
            column.set_resizable(True)
            column.set_sort_column_id(col)
            view.append_column(column)
        self.macro_view = view
        scroll = Gtk.ScrolledWindow()
        scroll.set_min_content_height(260)
        scroll.get_style_context().add_class('group')
        scroll.add(view)
        page.pack_start(scroll, True, True, 0)
        self.macro_count = self.label('', 'caption')
        page.add(self.macro_count)
        self.update_macro_count()

    def page_apps(self):
        page = self.add_page('apps', 'Ứng dụng',
                             'Chế độ gõ riêng cho từng ứng dụng và trang web. Để thêm, bấm vào ô nhập chữ '
                             'của ứng dụng, nhấn Shift+~ rồi chọn số chế độ.')
        self.app_list = self.group(page)
        empty = self.label('Chưa có ứng dụng nào được đặt chế độ riêng.', 'empty')
        empty.show()
        self.app_list.set_placeholder(empty)
        self.app_rows = {}
        for key, mode in sorted(self.cfg.get('InputModeMapping', {}).items()):
            self.add_app_row(key, mode)

    def add_app_row(self, key, mode):
        app, site = app_label(key)
        box = Gtk.Box(spacing=6)
        combo = self.combo([(k, f'{k}. {v[0]}') for k, v in MODES.items()], mode)
        delete = Gtk.Button.new_from_icon_name('user-trash-symbolic', Gtk.IconSize.BUTTON)
        delete.set_relief(Gtk.ReliefStyle.NONE)
        delete.set_tooltip_text('Bỏ chế độ riêng, dùng chế độ mặc định')
        box.add(combo)
        box.add(delete)
        row = self.row(self.app_list, app + (' · ' + site if site else ''), key, box)
        row.set_tooltip_text(key)
        self.app_rows[key] = combo

        def remove(*_):
            self.app_list.remove(row)
            del self.app_rows[key]
            self.changed()
        delete.connect('clicked', remove)

    def page_shortcuts(self):
        page = self.add_page('shortcuts', 'Phím tắt',
                             'Phím tắt bên trong Bamboo. Bấm vào nút rồi nhấn tổ hợp phím mới; '
                             'nhấn Backspace để bỏ, Esc để huỷ.')
        group = self.group(page)
        values = list(self.cfg.get('Shortcuts') or SHORTCUTS_DEFAULT)
        values += [0] * (10 - len(values))
        self.shortcut_buttons = []
        for index, title, subtitle in SHORTCUTS:
            button = ShortcutButton(values[index], values[index + 1], self.changed, allow_bare=False)
            self.shortcut_buttons.append((index, button))
            self.row(group, title, subtitle, button)
        page.add(self.label('Muốn gõ ký tự của phím tắt (ví dụ ~), nhấn phím tắt đó hai lần.',
                            'caption', wrap=True))

    def page_system(self):
        page = self.add_page('system', 'Hệ thống', None)
        group = self.group(page, 'Khởi động')
        # On GNOME the input source is chosen in Settings → Input Sources instead.
        self.autostart = None if GNOME else self.switch(
            group, 'Bật tiếng Việt khi đăng nhập', 'Chọn Bamboo làm bộ gõ ngay khi vào máy.',
            autostart_enabled('bamboo-login.desktop'))
        self.tray = self.switch(group, 'Biểu tượng V/E trên khay hệ thống',
                                'Bấm vào biểu tượng để mở menu: chuyển Việt/Anh, mở bảng điều khiển.'
                                if GNOME else
                                'Nhấp trái để chuyển Việt/Anh, nhấp phải để mở menu.',
                                autostart_enabled('bamboo-tray.desktop') or tray_running())

        tools = self.group(page, 'Công cụ')
        advanced = Gtk.Button(label='Mở…')
        advanced.connect('clicked', self.advanced)
        self.row(tools, 'Trình chỉnh sửa nâng cao', 'Sửa kiểu gõ tự định nghĩa và file cấu hình JSON.', advanced)
        folder = Gtk.Button(label='Mở thư mục')
        folder.connect('clicked', lambda *_: Gio.AppInfo.launch_default_for_uri(CONFIG_DIR.as_uri(), None))
        self.row(tools, 'Thư mục cấu hình', str(CONFIG_DIR).replace(str(HOME), '~'), folder)
        setup = Gtk.Button(label='Mở…')
        setup.connect('clicked', lambda *_: spawn('ibus-setup'))
        self.row(tools, 'Thiết lập IBus', 'Thêm/bớt bộ gõ, đổi giao diện danh sách gợi ý.', setup)

        about = self.group(page, 'Giới thiệu')
        self.row(about, 'IBus Bamboo ' + engine_version(),
                 'Bản fork gửi chữ từng ký tự một, có chế độ gõ riêng cho từng trang web. Giấy phép GPLv3.',
                 Gtk.LinkButton.new_with_label('https://github.com/irisvn/ibus-bamboo', 'Mã nguồn'))
        self.update_sensitivity()

    # ---------- behaviour ----------

    def changed(self, *_):
        if not self.loading:
            self.set_dirty(True)

    def set_dirty(self, dirty):
        self.dirty = dirty
        self.apply_button.set_sensitive(dirty)
        if dirty:
            self.status.set_text('Có thay đổi chưa lưu')

    def update_sensitivity(self, *_):
        if hasattr(self, 'spell_method_row'):
            self.spell_method_row.set_sensitive(self.spell.get_active())
            self.restore.get_parent().get_parent().set_sensitive(self.spell.get_active())
        if hasattr(self, 'macro_caps'):
            on = self.macro_on.get_active()
            self.macro_caps.get_parent().get_parent().set_sensitive(on)

    def update_mode_hint(self, *_):
        mode = int(self.mode.get_active_id() or 1)
        self.mode_hint.set_text(MODES[mode][1] + ' Chế độ đặt riêng cho từng ứng dụng vẫn được ưu tiên.')

    def refresh_custom_hotkey(self):
        known = [a for a, _ in HOTKEYS]
        custom = self.hotkey_radios[-1]
        if self.custom_hotkey and self.custom_hotkey not in known:
            key, mods = Gtk.accelerator_parse(self.custom_hotkey)
            custom.set_label(Gtk.accelerator_get_label(key, mods) if key else self.custom_hotkey)
        else:
            custom.set_label('Khác…')

    def on_custom_hotkey(self, button):
        visible = button.get_active()
        self.hotkey_capture_row.set_visible(visible)
        self.hotkey_capture.set_visible(visible)
        if visible:
            self.hotkey_capture_row.show_all()
            known = [a for a, _ in HOTKEYS]
            if not self.custom_hotkey or self.custom_hotkey in known:
                self.hotkey_capture.start()
                self.hotkey_capture.grab_focus()
        self.changed()

    def on_hotkey_captured(self):
        b = self.hotkey_capture
        if not b.keyval:
            self.custom_hotkey = ''
        else:
            mods = Gdk.ModifierType(0)
            for ibus_bit, gdk_bit in ((IBUS_SHIFT, Gdk.ModifierType.SHIFT_MASK),
                                      (IBUS_CTRL, Gdk.ModifierType.CONTROL_MASK),
                                      (IBUS_ALT, Gdk.ModifierType.MOD1_MASK),
                                      (IBUS_SUPER, Gdk.ModifierType.SUPER_MASK)):
                if b.mask & ibus_bit:
                    mods |= gdk_bit
            self.custom_hotkey = Gtk.accelerator_name(b.keyval, mods).replace('<Primary>', '<Control>')
        self.refresh_custom_hotkey()
        self.changed()

    def selected_hotkey(self):
        for b in self.hotkey_radios:
            if b.get_active():
                return b.accel if b.accel is not None else self.custom_hotkey
        return ''

    def macro_visible(self, model, it, _):
        q = self.macro_query
        return not q or q in (model[it][0] or '').lower() or q in (model[it][1] or '').lower()

    def on_macro_search(self, entry):
        self.macro_query = entry.get_text().strip().lower()
        self.macro_filter.refilter()

    def on_macro_edited(self, _, path, text, col):
        it = self.macro_filter.convert_iter_to_child_iter(self.macro_filter.get_iter(path))
        self.macros[it][col] = text.strip()
        self.update_macro_count()

    def add_macro(self, *_):
        it = self.macros.append(['', ''])
        ok, fit = self.macro_filter.convert_child_iter_to_iter(it)
        if ok:
            path = self.macro_filter.get_path(fit)
            self.macro_view.set_cursor(path, self.macro_view.get_column(0), True)
        self.update_macro_count()

    def add_samples(self, *_):
        have = {r[0] for r in self.macros}
        for key, value in self.samples:
            if key and value and key not in have:
                self.macros.append([key, value])
        self.sample_button.hide()
        self.update_macro_count()

    def remove_macro(self, *_):
        model, it = self.macro_view.get_selection().get_selected()
        if it:
            self.macros.remove(self.macro_filter.convert_iter_to_child_iter(it))
            self.update_macro_count()

    def update_macro_count(self):
        n = sum(1 for r in self.macros if r[0])
        self.macro_count.set_text(f'{n} gõ tắt · lưu trong {str(MACRO).replace(str(HOME), "~")}')

    def update_badge(self, *_):
        engine = self.bus.get_global_engine() if self.bus.is_connected() else None
        name = engine.get_name() if engine else ''
        ctx = self.badge.get_style_context()
        if name.split('::')[0] == 'Bamboo':
            self.badge.set_text('●  Tiếng Việt')
            ctx.add_class('active')
        else:
            ctx.remove_class('active')
            self.badge.set_text('Tiếng Anh' if name == US else name or 'Chưa kết nối IBus')

    def on_key(self, _, event):
        focus = self.get_focus()
        if isinstance(focus, ShortcutButton) and focus.listening:
            return False
        ctrl = event.state & Gdk.ModifierType.CONTROL_MASK
        if ctrl and event.keyval in (Gdk.KEY_s, Gdk.KEY_S):
            if self.dirty:
                self.apply()
            return True
        if event.keyval == Gdk.KEY_Escape and not isinstance(focus, Gtk.Entry):
            self.on_close()
            return True
        return False

    def on_close(self, *_):
        if self.dirty:
            dialog = Gtk.MessageDialog(transient_for=self, modal=True,
                                       message_type=Gtk.MessageType.QUESTION,
                                       text='Lưu thay đổi trước khi đóng?')
            dialog.add_buttons('Không lưu', Gtk.ResponseType.NO, 'Huỷ', Gtk.ResponseType.CANCEL,
                               'Lưu', Gtk.ResponseType.YES)
            dialog.set_default_response(Gtk.ResponseType.YES)
            response = dialog.run()
            dialog.destroy()
            if response == Gtk.ResponseType.CANCEL or response == Gtk.ResponseType.DELETE_EVENT:
                return True
            if response == Gtk.ResponseType.YES and not self.apply():
                return True
        Gtk.main_quit()
        return False

    def defaults(self, *_):
        self.method.set_active_id('Telex')
        self.charset.set_active_id('Unicode')
        self.hotkey_radios[0].set_active(True)
        self.mode.set_active_id('3')
        self.free_tone.set_active(bool(F_DEFAULT & F_FREE_TONE))
        self.new_tone.set_active(not F_DEFAULT & F_STD_TONE)
        self.dd_free.set_active(bool(IB_DEFAULT & IB_DD_FREE))
        self.no_underline.set_active(bool(IB_DEFAULT & IB_NO_UNDERLINE))
        self.spell.set_active(bool(IB_DEFAULT & IB_SPELL))
        self.spell_method.set_active_id('rules')
        self.restore.set_active(bool(IB_DEFAULT & IB_RESTORE))
        self.macro_on.set_active(bool(IB_DEFAULT & IB_MACRO))
        self.macro_caps.set_active(bool(IB_DEFAULT & IB_MACRO_CAPS))
        for index, button in self.shortcut_buttons:
            button.set_value(SHORTCUTS_DEFAULT[index], SHORTCUTS_DEFAULT[index + 1])
        self.set_dirty(True)
        self.status.set_text('Đã chọn thiết lập mặc định. Gõ tắt và chế độ từng ứng dụng giữ nguyên. '
                             'Nhấn Áp dụng để lưu.')

    def collect_macros(self):
        lines, seen = [], set()
        for key, value in self.macros:
            key, value = (key or '').strip(), (value or '').strip()
            if not key and not value:
                continue
            if not key or not value:
                raise RuntimeError(f'Gõ tắt "{key or value}" còn thiếu một cột.')
            if ':' in key or ':' in value:
                raise RuntimeError(f'Gõ tắt "{key}" không được chứa dấu hai chấm (:).')
            if key.lower() in seen:
                raise RuntimeError(f'Gõ tắt "{key}" bị trùng.')
            seen.add(key.lower())
            lines.append(f'{key}:{value}')
        return '\n'.join(self.macro_header + lines) + '\n'

    def apply(self, *_):
        try:
            if not self.bus.is_connected():
                raise RuntimeError('Chưa kết nối được IBus.')
            macro_text = self.collect_macros()
            cfg = engine_settings()['config']
            if CONFIG.exists():
                cfg.update(json.loads(CONFIG.read_text(encoding='utf-8')))
            cfg['InputMethod'] = self.method.get_active_id()
            cfg['OutputCharset'] = self.charset.get_active_id()
            cfg['DefaultInputMode'] = int(self.mode.get_active_id())

            def bit(value, mask, on):
                return (value & ~mask) | (mask if on else 0)
            flags = cfg['Flags']
            flags = bit(flags, F_FREE_TONE, self.free_tone.get_active())
            flags = bit(flags, F_STD_TONE, not self.new_tone.get_active())
            cfg['Flags'] = flags
            ib = cfg['IBflags']
            ib = bit(ib, IB_DD_FREE, self.dd_free.get_active())
            ib = bit(ib, IB_NO_UNDERLINE, self.no_underline.get_active())
            ib = bit(ib, IB_SPELL, self.spell.get_active())
            dicts = self.spell_method.get_active_id() == 'dicts'
            ib = bit(ib, IB_SPELL_DICTS, dicts)
            ib = bit(ib, IB_SPELL_RULES, not dicts)
            ib = bit(ib, IB_RESTORE, self.restore.get_active())
            ib = bit(ib, IB_MACRO, self.macro_on.get_active())
            ib = bit(ib, IB_MACRO_CAPS, self.macro_caps.get_active())
            cfg['IBflags'] = ib
            shortcuts = list(cfg.get('Shortcuts') or SHORTCUTS_DEFAULT) + [0] * 10
            shortcuts = shortcuts[:10]
            for index, button in self.shortcut_buttons:
                shortcuts[index], shortcuts[index + 1] = button.mask, button.keyval
            cfg['Shortcuts'] = shortcuts
            cfg['InputModeMapping'] = {k: int(c.get_active_id()) for k, c in self.app_rows.items()}

            hotkey = self.selected_hotkey()
            if not hotkey:
                raise RuntimeError('Chưa chọn phím chuyển Việt / Anh.')

            atomic_write(CONFIG, json.dumps(cfg, ensure_ascii=False, indent=2))
            atomic_write(MACRO, macro_text)

            if hotkey != self.initial_trigger:
                triggers = HOT.get_strv('triggers')
                others = [k for k in triggers if k != self.initial_trigger and k != hotkey]
                if not HOT.set_strv('triggers', [hotkey] + others):
                    raise RuntimeError('Không lưu được phím chuyển IBus.')
                Gio.Settings.sync()
                self.initial_trigger = hotkey

            if self.autostart is not None:
                set_autostart('bamboo-login.desktop', self.autostart.get_active())
            set_autostart('bamboo-tray.desktop', self.tray.get_active())
            if self.tray.get_active() and not tray_running():
                spawn(TRAY)
            elif not self.tray.get_active() and tray_running():
                subprocess.run(['pkill', '-f', 'python3 .*bin/bamboo-tray'])

            # Switching engines makes IBus start a fresh Bamboo instance that rereads the config.
            engine = self.bus.get_global_engine()
            if engine and engine.get_name().split('::')[0] == 'Bamboo':
                self.bus.set_global_engine(US)
            if not self.bus.set_global_engine('Bamboo'):
                raise RuntimeError('Không kích hoạt được Bamboo.')
            self.set_dirty(False)
            self.status.set_text('Đã lưu  •  ' + cfg['InputMethod'] + '  •  ' + cfg['OutputCharset'] +
                                 '  •  chế độ ' + str(cfg['DefaultInputMode']))
            return True
        except (OSError, ValueError, RuntimeError, GLib.Error, subprocess.SubprocessError) as exc:
            self.status.set_text('Lỗi: ' + str(exc))
            return False

    def advanced(self, *_):
        if self.dirty and not self.apply():
            return
        spawn(ENGINE, '-advanced')


if __name__ == '__main__':
    window = Panel()
    window.show_all()
    window.hotkey_capture_row.set_visible(window.hotkey_radios[-1].get_active())
    window.hotkey_capture.set_visible(window.hotkey_radios[-1].get_active())
    Gtk.main()
