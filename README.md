IBus Bamboo (bản fork)
======================

Bộ gõ tiếng Việt cho Linux, fork từ [BambooEngine/ibus-bamboo](https://github.com/BambooEngine/ibus-bamboo) (v0.8.5).

[English](README_EN.md)

Bản fork này gửi chữ cho ứng dụng **từng ký tự một**, nhờ vậy sửa được các lỗi:

- **Zed** (X11): rơi chữ khi bỏ dấu, ví dụ `tieengs` ra `tiếg`.
- **Web terminal trên Edge/Chrome**: mất chữ sau khi bỏ dấu, ví dụ `ps ãu` gõ thêm `x` thì ra `ps `.

Ngoài ra, bản fork cho phép **đặt chế độ gõ riêng cho từng trang web** trong Edge/Chrome (cần cài thêm extension). Nhờ vậy sửa được lỗi **PowerPoint Online** mất chữ ở chế độ 3, ví dụ `Giải pháp đề xuất` ra `Giai pháp đe xúâ`: đặt riêng PowerPoint sang chế độ 1, các trang khác vẫn giữ chế độ 3.

## Mục lục

- [Cài đặt](#cài-đặt)
  - [Cài lần đầu](#cài-lần-đầu)
  - [Cài extension cho Edge/Chrome](#cài-extension-cho-edgechrome)
  - [Cập nhật](#cập-nhật)
  - [Quay lại bản cũ](#quay-lại-bản-cũ)
- [Sử dụng](#sử-dụng)
  - [Bật/tắt tiếng Việt](#bậttắt-tiếng-việt)
  - [Chế độ gõ cho từng ứng dụng](#chế-độ-gõ-cho-từng-ứng-dụng)
  - [Chế độ gõ cho từng trang web](#chế-độ-gõ-cho-từng-trang-web)
  - [Lưu ý](#lưu-ý)

## Cài đặt

Đã kiểm tra trên Ubuntu 22.04, GNOME, phiên **Xorg (X11)**.

### Bảng điều khiển trên Linux Mint Cinnamon

Bản cài theo tài khoản có bảng điều khiển GTK và biểu tượng V/E trên khay hệ thống.
Đã thử trên Linux Mint 22.3 Cinnamon với X11. Chọn cách này thay cho bước cài vào
`/usr` bên dưới. Tránh đăng ký đồng thời hai bản Bamboo với IBus.

<img src="docs/bamboo-panel.png" width="490" alt="Bảng điều khiển Bamboo với Telex, Unicode và chế độ gõ trực tiếp">

Từ thư mục mã nguồn, chạy trong phiên đang sử dụng IBus.

```sh
sudo apt install ibus make golang-go gcc libx11-dev libxtst-dev libgtk-3-dev python3-gi gir1.2-gtk-3.0 gir1.2-ibus-1.0 gir1.2-xapp-1.0
make
scripts/install-user
ibus restart --type=direct
```

Trong `ibus-setup`, thêm **Vietnamese → Bamboo** và **English (US)**.
Mở **Bamboo – Bộ gõ tiếng Việt** từ menu ứng dụng. Chọn **Gõ trực tiếp**
để dùng chế độ 3 khi chuyển từ Pre-edit, rồi nhấn **Áp dụng**.
Các chế độ riêng cho từng ứng dụng vẫn được ưu tiên. Thay đổi phím chuyển sẽ áp dụng cho toàn bộ IBus.

Hai mục trong **Ứng dụng khởi động** sẽ bật Bamboo và biểu tượng V/E từ lần đăng nhập tiếp theo.
Để hiện biểu tượng ngay, chạy `~/.local/bin/bamboo-tray &` một lần.
Nhấp trái để chuyển Việt/Anh, nhấp phải để mở bảng điều khiển.

### Cài lần đầu

**1. Cài các gói cần thiết**

```sh
sudo apt install ibus git golang-go gcc libx11-dev libxtst-dev libgtk-3-dev
```

**2. Tải mã nguồn**

```sh
git clone git@github.com:irisvn/ibus-bamboo.git ~/Dev/ibus-bamboo
```

**3. Build và cài đặt**

Chạy lệnh dưới trong một terminal thông thường, vì lệnh sẽ hỏi mật khẩu `sudo`:

```sh
cd ~/Dev/ibus-bamboo && scripts/local-install.sh
```

Script sẽ lần lượt chạy test, build, cài vào `/usr`, rồi khởi động lại IBus. Nếu máy chưa có bamboo, script tự cài đầy đủ engine, icon và file khai báo cho IBus.

**4. Thêm Bamboo vào danh sách bộ gõ** (chỉ cần làm một lần)

Vào **Settings → Keyboard → Input Sources → +**, chọn **Vietnamese → Vietnamese (Bamboo)**.

Hoặc chạy lệnh:

```sh
gsettings set org.gnome.desktop.input-sources sources "[('xkb', 'us'), ('ibus', 'Bamboo')]"
```

**5. Mở lại các ứng dụng đang chạy** (Zed, trình duyệt…) để chúng kết nối lại với IBus.

### Cài extension cho Edge/Chrome

Không bắt buộc. Chỉ cần extension này nếu muốn đặt chế độ gõ riêng cho từng trang web (xem [Chế độ gõ cho từng trang web](#chế-độ-gõ-cho-từng-trang-web)).

**1. Tải extension vào trình duyệt**

1. Mở `edge://extensions` (Chrome: `chrome://extensions`).
2. Bật **Developer mode**.
3. Bấm **Load unpacked**, chọn thư mục `~/Dev/ibus-bamboo/extension/bamboo-tab-tag`.
4. Ghim biểu tượng **Bamboo Tab Tag** lên thanh công cụ để tiện mở bảng xem chế độ gõ.

Trình duyệt sẽ báo extension có quyền "đọc và thay đổi dữ liệu trên mọi trang web". Extension cần quyền này để chạy trên mọi trang, nhưng nó chỉ thêm một tag ẩn vào tiêu đề tab, không đọc hay gửi dữ liệu nào đi.

**2. Đăng ký native host** (để bảng xem chế độ gõ đọc được cấu hình bamboo)

```sh
~/Dev/ibus-bamboo/extension/bamboo-tab-tag/native-host/install.sh
```

Lệnh này không cần `sudo`. Nó tạo file khai báo trong `~/.config/{microsoft-edge,google-chrome,chromium}/NativeMessagingHosts/`. Gỡ bằng `install.sh --remove`.

**3. Tải lại (F5) các tab đang mở** để extension gắn tag cho chúng.

Khi cập nhật mã nguồn (`git pull`), vào `edge://extensions` và bấm nút tải lại ↻ của Bamboo Tab Tag.

### Cập nhật

Sau khi sửa code hoặc kéo bản mới về, chạy lại đúng lệnh cài đặt:

```sh
cd ~/Dev/ibus-bamboo
git pull
scripts/local-install.sh
```

- Trước khi ghi đè, script tự sao lưu bản đang dùng thành `/usr/lib/ibus-bamboo/ibus-engine-bamboo.bak-<thời gian>`.
- Nếu bản build ra giống hệt bản đang cài, script bỏ qua, không làm gì.
- Chỉ muốn chạy test và build, không cài: `scripts/local-install.sh --build`.

Muốn lấy thêm thay đổi mới từ dự án gốc:

```sh
git remote add upstream https://github.com/BambooEngine/ibus-bamboo.git   # chỉ chạy lần đầu
git fetch upstream
git merge upstream/master
scripts/local-install.sh
```

### Quay lại bản cũ

Sau mỗi lần cài, script in ra lệnh rollback tương ứng. Lệnh có dạng:

```sh
sudo install -m755 /usr/lib/ibus-bamboo/ibus-engine-bamboo.bak-<thời gian> /usr/lib/ibus-bamboo/ibus-engine-bamboo
systemctl --user restart org.freedesktop.IBus.session.GNOME.service
```

## Sử dụng

### Bật/tắt tiếng Việt

- Chuyển giữa tiếng Anh và Bamboo: <kbd>Super</kbd>+<kbd>Space</kbd>, theo phím tắt chuyển bộ gõ của GNOME.
- Kiểu gõ mặc định là **Telex**. Có thể đổi sang VNI, VIQR… trong menu Bamboo trên thanh trạng thái của GNOME.

### Chế độ gõ cho từng ứng dụng

Mỗi ứng dụng được lưu một **chế độ gõ** riêng. Đừng nhầm *chế độ gõ* với *kiểu gõ* (Telex, VNI…).

Để đổi chế độ gõ: bấm vào ô nhập chữ của ứng dụng, nhấn <kbd>Shift</kbd>+<kbd>~</kbd>, rồi bấm phím số tương ứng:

| Số | Chế độ | Ghi chú |
|---|---|---|
| 1 | Pre-edit | Có gạch chân khi đang gõ, ổn định nhất |
| 2 | Surrounding Text | Không gạch chân, cần ứng dụng hỗ trợ |
| 3 | ForwardKeyEvent I | Không gạch chân, dùng được với hầu hết ứng dụng |
| 4 | ForwardKeyEvent II | Không gạch chân, sửa bằng Shift+Left |
| 5 | Forward as commit | Không gạch chân, **không dùng cho Edge/Chrome** (ra ký tự sai) |
| 6 | XTestFakeKeyEvent | Không gạch chân, giả lập phím ở mức X11 |
| 7 | Loại trừ | Không gõ tiếng Việt trong ứng dụng này |

Chế độ khuyên dùng:

| Ứng dụng | Chế độ |
|---|---|
| Zed | 3 |
| Edge / Chrome (kể cả web terminal) | 3 |
| PowerPoint, Word, Excel trên web | 1 (cần extension, xem bên dưới) |
| VS Code, JetBrains, terminal | 3 |
| Ứng dụng khác | 3; nếu bị lỗi thì thử 1 |

### Chế độ gõ cho từng trang web

Cần [cài extension](#cài-extension-cho-edgechrome). Extension gắn một tag ẩn vào tiêu đề mỗi tab, ghi tên trang (ví dụ `docs.google.com`). Riêng các trang soạn tài liệu Word, Excel, PowerPoint trên web được gắn tag `office365`. Bamboo đọc tag này và coi mỗi trang như một ứng dụng riêng.

- **Đặt chế độ cho một trang:** mở tab của trang đó, bấm vào ô nhập chữ, nhấn <kbd>Shift</kbd>+<kbd>~</kbd> rồi chọn số. Dòng cuối của menu hiện tên trang, ví dụ `Microsoft-edge@docs.google.com`.
- Trang chưa được đặt chế độ riêng sẽ dùng chế độ của trình duyệt.
- **Xem chế độ của các tab đang mở:** bấm biểu tượng Bamboo Tab Tag. Bảng hiện từng tab kèm chế độ đang dùng, và cho biết chế độ đó là riêng cho trang, theo trình duyệt hay mặc định. Bấm vào một dòng để chuyển sang tab đó.

Với PowerPoint Online, mở một bài trình chiếu, nhấn <kbd>Shift</kbd>+<kbd>~</kbd> trong ô chữ và chọn **1**. Mọi tài liệu Office sau đó đều dùng chế độ 1. Ở chế độ này, PowerPoint luôn vẽ gạch chân dưới từ đang gõ, và bamboo không tắt được gạch chân đó.

Chưa cài extension thì bamboo vẫn nhận ra tab Office khi tiêu đề có tên file `.pptx`, `.docx` hoặc `.xlsx`. Tài liệu mới chưa lưu tên sẽ không được nhận ra.

Lựa chọn được lưu trong `~/.config/ibus-bamboo/ibus-bamboo.config.json`, ví dụ:

```json
"InputModeMapping": {
  "microsoft-edge:Microsoft-edge": 3,
  "microsoft-edge:Microsoft-edge@office365": 1
}
```

Các trang nội bộ của trình duyệt (`edge://`, trình xem PDF, cửa hàng extension) không chạy được extension, nên luôn dùng chế độ của trình duyệt. Cửa sổ ứng dụng cài từ web (PWA) vẫn theo chế độ đã đặt cho ứng dụng đó.

### Lưu ý

- Để gõ ký tự `~`, nhấn <kbd>Shift</kbd>+<kbd>~</kbd> hai lần.
- **Không dùng `ibus restart`**: trên Ubuntu 22.04, lệnh này tắt IBus mà không bật lại. Muốn khởi động lại IBus, dùng:
  ```sh
  systemctl --user restart org.freedesktop.IBus.session.GNOME.service
  ```
- Nên dùng phiên **Xorg**. IBus hỗ trợ Wayland chưa tốt.
- Nếu cài lại `ibus-bamboo` từ PPA hoặc apt, bản sửa sẽ bị ghi đè. Khi đó chạy lại `scripts/local-install.sh`.

## Giấy phép

GNU General Public License v3.0, giống dự án gốc.
