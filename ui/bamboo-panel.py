#!/usr/bin/python3
"""Compact settings window for the per-user IBus Bamboo installation."""
import json
import tempfile
import subprocess
from pathlib import Path

import gi
gi.require_version('Gdk', '3.0')
gi.require_version('Gtk', '3.0')
gi.require_version('IBus', '1.0')
from gi.repository import Gdk, Gio, Gtk, IBus

HOME = Path.home()
ENGINE = HOME / '.local/lib/ibus-bamboo/ibus-engine-bamboo'
CONFIG = HOME / '.config/ibus-bamboo/ibus-bamboo.config.json'
US = 'xkb:us::eng'
KEYS = ['<Control>space', '<Alt>z', '<Super>space']
HOT = Gio.Settings.new('org.freedesktop.ibus.general.hotkey')


def settings():
    return json.loads(subprocess.check_output([ENGINE, '-settings-json']))


class Panel(Gtk.Window):
    def __init__(self):
        IBus.init()
        super().__init__(title='Bamboo · Bộ gõ tiếng Việt')
        self.set_name('bamboo')
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_resizable(False)
        assets = HOME / '.local/share/ibus-bamboo'
        logo = str(assets / 'icons/bamboo-panel.svg')
        self.set_icon_from_file(logo)
        css = Gtk.CssProvider()
        css.load_from_path(str(assets / 'bamboo-panel.css'))
        Gtk.StyleContext.add_provider_for_screen(
            self.get_screen(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        self.connect('destroy', lambda *_: Gtk.main_quit())
        data = settings()
        cfg = data['config']

        def column(spacing=6):
            return Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=spacing)

        def label(text, style):
            widget = Gtk.Label(label=text, xalign=0)
            widget.get_style_context().add_class(style)
            return widget

        root = column(16)
        root.set_border_width(22)
        root.set_size_request(470, -1)
        self.add(root)
        header = Gtk.Box(spacing=12)
        header.add(Gtk.Image.new_from_file(logo))
        title = column(0)
        title.add(label('Bamboo', 'heading'))
        title.add(label('Bộ gõ tiếng Việt', 'caption'))
        header.add(title)
        self.badge = label('', 'badge')
        self.badge.set_valign(Gtk.Align.CENTER)
        header.pack_end(self.badge, False, False, 0)
        root.add(header)

        group = column(14)
        group.get_style_context().add_class('group')
        root.add(group)
        body = column(14)
        body.set_margin_top(16)
        body.set_margin_bottom(16)
        body.set_margin_start(16)
        body.set_margin_end(16)
        group.add(body)
        fields = Gtk.Box(spacing=14, homogeneous=True)
        body.add(fields)

        def combo(title, values, active):
            field = column()
            box = Gtk.ComboBoxText()
            for val in sorted(values, key=lambda s: (s != active, s)):
                box.append(val, val)
            box.set_active_id(active)
            box.get_accessible().set_name(title)
            box.set_popup_fixed_width(False)
            field.add(label(title, 'field'))
            field.add(box)
            fields.pack_start(field, True, True, 0)
            return box

        self.method = combo('Kiểu gõ', cfg['InputMethodDefinitions'], cfg['InputMethod'])
        self.charset = combo('Bảng mã', data['charsets'], cfg['OutputCharset'])
        shortcuts = column()
        shortcuts.add(label('Phím chuyển Việt / Anh', 'field'))
        keys = Gtk.Box(spacing=6, homogeneous=True)
        keys.get_style_context().add_class('keys')
        keys.set_tooltip_text('Phím chuyển áp dụng cho toàn bộ IBus.')
        shortcuts.add(keys)
        body.add(shortcuts)
        self.radios = []
        triggers = HOT.get_strv('triggers')
        for i, name in enumerate(['Ctrl + Space', 'Alt + Z', 'Super + Space']):
            b = Gtk.RadioButton.new_with_label_from_widget(
                self.radios[0] if self.radios else None, name)
            b.set_mode(False)
            b.get_child().set_xalign(.5)
            self.radios.append(b)
            keys.pack_start(b, True, True, 0)
            if triggers and KEYS[i] == triggers[0]:
                b.set_active(True)
        self.initial_shortcut = next(i for i, b in enumerate(self.radios) if b.get_active())
        self.reset_shortcut = False
        if not triggers or triggers[0] not in KEYS:
            self.initial_shortcut = None
            self.custom = Gtk.RadioButton.new_with_label_from_widget(
                self.radios[0], 'Giữ phím tắt hiện tại của IBus')
            self.custom.set_active(True)
            shortcuts.add(self.custom)
        body.add(Gtk.Separator())
        direct_row = Gtk.Box(spacing=12)
        description = column(2)
        description.add(label('Gõ trực tiếp', 'field'))
        description.add(label('Không gạch chân từ đang gõ', 'caption'))
        direct_row.add(description)
        self.direct = Gtk.Switch(valign=Gtk.Align.CENTER)
        self.direct.get_accessible().set_name('Gõ trực tiếp')
        self.direct.set_active(cfg['DefaultInputMode'] in (2, 3, 4, 5, 6))
        direct_row.pack_end(self.direct, False, False, 0)
        body.add(direct_row)
        extra = Gtk.Expander(label='Chính tả và gõ tắt')
        body.add(extra)
        opts = column(8)
        opts.set_margin_top(10)
        extra.add(opts)
        self.checks = {}
        for bit, text in [(16, 'Kiểm tra chính tả'), (32, 'Tự khôi phục từ sai chính tả'),
                          (2, 'Cho phép gõ tắt')]:
            check = Gtk.CheckButton(label=text)
            check.set_active(bool(cfg['IBflags'] & bit))
            self.checks[bit] = check
            opts.add(check)

        self.test = Gtk.Entry(placeholder_text='Gõ thử tiếng Việt…')
        self.test.set_icon_from_icon_name(Gtk.EntryIconPosition.PRIMARY, 'input-keyboard-symbolic')
        self.test.set_icon_activatable(Gtk.EntryIconPosition.PRIMARY, False)
        self.test.set_icon_from_icon_name(Gtk.EntryIconPosition.SECONDARY, 'edit-clear-symbolic')
        self.test.connect('icon-release', lambda entry, pos, event: entry.set_text(''))
        root.add(self.test)
        self.status = label('', 'caption')
        self.status.set_max_width_chars(50)
        self.status.set_line_wrap(True)
        self.status.set_no_show_all(True)
        self.status.connect('notify::label', lambda w, _: w.set_visible(bool(w.get_text())))
        root.add(self.status)
        actions = Gtk.Box(spacing=8)
        root.add(actions)
        for text, callback in [('Mặc định', self.defaults), ('Nâng cao…', self.advanced),
                               ('Áp dụng', self.apply), ('Đóng', lambda *_: self.destroy())]:
            button = Gtk.Button(label=text)
            button.connect('clicked', callback)
            if text == 'Áp dụng':
                button.get_style_context().add_class('apply')
                button.set_can_default(True)
                self.set_default(button)
            if text in ('Mặc định', 'Nâng cao…'):
                button.set_relief(Gtk.ReliefStyle.NONE)
                actions.add(button)
            else:
                actions.pack_end(button, False, False, 0)
        self.connect('key-press-event', self.on_key)
        self.bus = IBus.Bus()
        self.bus.set_watch_ibus_signal(True)
        for signal in ('connected', 'disconnected', 'global-engine-changed'):
            self.bus.connect(signal, self.update_badge)
        self.update_badge()

    def on_key(self, _, event):
        if event.keyval == Gdk.KEY_Escape:
            self.destroy()
            return True
        return False

    def update_badge(self, *_):
        engine = self.bus.get_global_engine() if self.bus.is_connected() else None
        name = engine.get_name() if engine else ''
        ctx = self.badge.get_style_context()
        if name.split('::')[0] == 'Bamboo':
            self.badge.set_text('●  Tiếng Việt')
            ctx.add_class('active')
        else:
            ctx.remove_class('active')
            self.badge.set_text('Tiếng Anh' if name == US else name or 'Chưa kết nối')

    def defaults(self, *_):
        self.method.set_active_id('Telex')
        self.charset.set_active_id('Unicode')
        self.direct.set_active(True)
        self.radios[0].set_active(True)
        self.reset_shortcut = True
        for mask, box in self.checks.items():
            box.set_active(mask != 2)
        self.status.set_text('Nhấn Áp dụng để lưu thiết lập mặc định.')

    def apply(self, *_):
        try:
            cfg = settings()['config']
            if not self.bus.is_connected():
                raise RuntimeError('Chưa kết nối được IBus.')
            if CONFIG.exists():
                cfg.update(json.loads(CONFIG.read_text()))
            if not self.direct.get_active():
                cfg['DefaultInputMode'] = 1
            elif cfg['DefaultInputMode'] not in (2, 3, 4, 5, 6):
                cfg['DefaultInputMode'] = 3
            cfg.update(InputMethod=self.method.get_active_id(),
                       OutputCharset=self.charset.get_active_id())
            for bit, check in self.checks.items():
                cfg['IBflags'] = (cfg['IBflags'] & ~bit) | (bit if check.get_active() else 0)
            with tempfile.NamedTemporaryFile('w', dir=CONFIG.parent, delete=False) as tmp:
                json.dump(cfg, tmp, ensure_ascii=False, indent=2)
            Path(tmp.name).replace(CONFIG)
            selected = next((i for i, b in enumerate(self.radios) if b.get_active()), None)
            if selected is not None and (selected != self.initial_shortcut or self.reset_shortcut):
                others = [k for k in HOT.get_strv('triggers') if k not in KEYS]
                if not HOT.set_strv('triggers', [KEYS[selected]] + others):
                    raise RuntimeError('Không lưu được phím chuyển IBus.')
                Gio.Settings.sync()
                self.initial_shortcut = selected
                self.reset_shortcut = False
            engine = self.bus.get_global_engine()
            if engine and engine.get_name() == 'Bamboo':
                if not self.bus.set_global_engine(US):
                    raise RuntimeError('Không tải lại được Bamboo.')
            if not self.bus.set_global_engine('Bamboo'):
                raise RuntimeError('Không kích hoạt được Bamboo.')
            self.status.set_text('Đã bật tiếng Việt  •  ' + cfg['InputMethod'] + '  •  ' + cfg['OutputCharset'])
            self.test.grab_focus()
            return True
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
            self.status.set_text('Lỗi khi áp dụng thiết lập. ' + str(exc))
            return False

    def advanced(self, *_):
        if self.apply():
            subprocess.Popen([ENGINE, '-advanced'])
            self.destroy()


if __name__ == '__main__':
    window = Panel()
    window.show_all()
    Gtk.main()
