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
  - [Cài lần đầu (Ubuntu GNOME)](#cài-lần-đầu-ubuntu-gnome)
  - [Cài lần đầu (Linux Mint Cinnamon)](#cài-lần-đầu-linux-mint-cinnamon)
  - [Cài extension cho Edge/Chrome](#cài-extension-cho-edgechrome)
  - [Cập nhật](#cập-nhật)
  - [Quay lại bản cũ](#quay-lại-bản-cũ)
- [Sử dụng](#sử-dụng)
  - [Bật/tắt tiếng Việt](#bậttắt-tiếng-việt)
  - [Chế độ gõ cho từng ứng dụng](#chế-độ-gõ-cho-từng-ứng-dụng)
  - [Chế độ gõ cho từng trang web](#chế-độ-gõ-cho-từng-trang-web)
  - [Lưu ý](#lưu-ý)

## Cài đặt

Có hai cách cài. **Chỉ chọn một**: cả hai đều đăng ký bộ gõ tên `Bamboo` với IBus, cài cả hai thì IBus chỉ dùng bản trong `/usr`. Các script cài đặt sẽ báo lỗi nếu phát hiện bản kia đã có.

| | Cài vào `/usr` | Cài theo tài khoản |
|---|---|---|
| Dành cho | Ubuntu GNOME | Linux Mint Cinnamon |
| Đã kiểm tra | Ubuntu 22.04, Xorg (X11) | Linux Mint 22.3, X11 |
| Cần `sudo` khi cài | Có | Không |
| Bảng điều khiển GTK, biểu tượng V/E trên khay | Không | Có |

Cả hai cách đều nên dùng phiên **Xorg (X11)**.

Các bước cài trong README được kiểm tra tự động trên Ubuntu 22.04, 24.04 và 26.04 sạch bằng Docker: cài gói, build, hai script cài đặt, bảng điều khiển và gõ thử qua IBus trên X ảo. Chạy lại bằng `tests/distro/run.sh` (cần Docker). Bộ test này không thay được phiên GNOME thật: dịch vụ systemd của IBus, Wayland và Settings → Input Sources chưa được kiểm tra.

### Cài lần đầu (Ubuntu GNOME)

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

### Cài lần đầu (Linux Mint Cinnamon)

Bản này cài vào `~/.local`, kèm bảng điều khiển GTK và biểu tượng V/E trên khay hệ thống.

<img src="docs/bamboo-panel.png" width="640" alt="Bảng điều khiển Bamboo, trang Chung: kiểu gõ, bảng mã, phím chuyển và chế độ gõ mặc định">

**1. Cài các gói cần thiết**

```sh
sudo apt install ibus git make golang-go gcc libx11-dev libxtst-dev libgtk-3-dev python3-gi gir1.2-gtk-3.0 gir1.2-ibus-1.0 gir1.2-xapp-1.0
```

Nếu máy chưa dùng IBus, vào **Menu → Input Method** (`im-config`), chọn **IBus**, rồi đăng xuất và đăng nhập lại.

**2. Tải mã nguồn**

```sh
git clone git@github.com:irisvn/ibus-bamboo.git ~/Dev/ibus-bamboo
```

**3. Build và cài đặt** (không cần `sudo`)

```sh
cd ~/Dev/ibus-bamboo
make
scripts/install-user
ibus restart --type=direct
```

**4. Thêm Bamboo vào danh sách bộ gõ** (chỉ cần làm một lần)

Chạy `ibus-setup`, vào tab **Input Method**, thêm **Vietnamese → Bamboo** và **English (US)**.

**5. Thiết lập trong bảng điều khiển**

Mở **Bamboo – Bộ gõ tiếng Việt** từ menu ứng dụng. Ở trang **Chung**, chọn **Chế độ gõ** là **3. ForwardKeyEvent I** (không gạch chân), rồi nhấn **Áp dụng** (hoặc <kbd>Ctrl</kbd>+<kbd>S</kbd>). Các trang khác:

- **Chính tả & dấu**: bỏ dấu tự do, đặt dấu kiểu mới (hoà/hòa), kiểm tra chính tả, gõ đ tự do.
- **Gõ tắt**: bật/tắt và sửa trực tiếp bảng gõ tắt.
- **Ứng dụng**: xem, đổi hoặc xoá chế độ gõ đã đặt riêng cho từng ứng dụng, trang web.
- **Phím tắt**: đổi phím mở menu chế độ gõ (mặc định <kbd>Shift</kbd>+<kbd>~</kbd>), emoji, nhập mã Unicode.
- **Hệ thống**: tự bật khi đăng nhập, biểu tượng V/E, trình chỉnh sửa nâng cao.

Chế độ đặt riêng cho từng ứng dụng vẫn được ưu tiên hơn chế độ mặc định. Phím chuyển Việt/Anh áp dụng cho toàn bộ IBus.

**6. Biểu tượng V/E**

Script đã thêm hai mục vào **Ứng dụng khởi động** để bật Bamboo và biểu tượng V/E từ lần đăng nhập tiếp theo. Để hiện biểu tượng ngay, chạy `~/.local/bin/bamboo-tray &` một lần. Nhấp trái để chuyển Việt/Anh, nhấp phải để mở bảng điều khiển.

**7. Mở lại các ứng dụng đang chạy** để chúng kết nối lại với IBus.

#### Lỡ cài cả hai cách

`scripts/install-user` báo `Bamboo đã được cài vào /usr`, hoặc bảng điều khiển không có tác dụng: gỡ bản trong `/usr` rồi cài lại bản theo tài khoản.

```sh
cd ~/Dev/ibus-bamboo
sudo make uninstall PREFIX=/usr
make
scripts/install-user
ibus restart --type=direct
```

Kiểm tra lại, lệnh dưới phải in ra đường dẫn trong `~/.local`:

```sh
ibus read-cache | grep -o '<exec>[^<]*bamboo[^<]*</exec>'
```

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

Sau khi sửa code hoặc kéo bản mới về, chạy lại đúng lệnh cài đặt.

Ubuntu GNOME (cài vào `/usr`):

```sh
cd ~/Dev/ibus-bamboo
git pull
scripts/local-install.sh
```

Linux Mint Cinnamon (cài theo tài khoản):

```sh
cd ~/Dev/ibus-bamboo
git pull
make
scripts/install-user
ibus restart --type=direct
```

Với `scripts/local-install.sh`:

- Trước khi ghi đè, script tự sao lưu bản đang dùng thành `/usr/lib/ibus-bamboo/ibus-engine-bamboo.bak-<thời gian>`.
- Nếu bản build ra giống hệt bản đang cài, script bỏ qua, không làm gì.
- Chỉ muốn chạy test và build, không cài: `scripts/local-install.sh --build`.

Muốn lấy thêm thay đổi mới từ dự án gốc:

```sh
git remote add upstream https://github.com/BambooEngine/ibus-bamboo.git   # chỉ chạy lần đầu
git fetch upstream
git merge upstream/master
scripts/local-install.sh   # hoặc: make && scripts/install-user && ibus restart --type=direct
```

### Quay lại bản cũ

Với bản cài vào `/usr`: sau mỗi lần cài, `scripts/local-install.sh` in ra lệnh rollback tương ứng. Trên GNOME, lệnh có dạng:

```sh
sudo install -m755 /usr/lib/ibus-bamboo/ibus-engine-bamboo.bak-<thời gian> /usr/lib/ibus-bamboo/ibus-engine-bamboo
systemctl --user restart org.freedesktop.IBus.session.GNOME.service
```

Với bản cài theo tài khoản: `git checkout` về commit cũ, rồi chạy lại `make && scripts/install-user && ibus restart --type=direct`.

## Sử dụng

### Bật/tắt tiếng Việt

- Chuyển giữa tiếng Anh và Bamboo: <kbd>Super</kbd>+<kbd>Space</kbd>, theo phím tắt chuyển bộ gõ của GNOME. Trên Linux Mint, dùng phím chuyển của IBus (đặt trong bảng điều khiển Bamboo hoặc `ibus-setup`), hoặc nhấp trái vào biểu tượng V/E.
- Kiểu gõ mặc định là **Telex**. Có thể đổi sang VNI, VIQR… trong menu Bamboo trên thanh trạng thái của GNOME, hoặc trong bảng điều khiển Bamboo trên Linux Mint.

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
- **Trên Ubuntu GNOME, không dùng `ibus restart`**: trên Ubuntu 22.04, lệnh này tắt IBus mà không bật lại. Muốn khởi động lại IBus, dùng:
  ```sh
  systemctl --user restart org.freedesktop.IBus.session.GNOME.service
  ```
  Trên Linux Mint Cinnamon, IBus không chạy qua systemd, nên dùng `ibus restart --type=direct`.
- Nên dùng phiên **Xorg**. IBus hỗ trợ Wayland chưa tốt.
- Nếu cài lại `ibus-bamboo` từ PPA hoặc apt, bản sửa sẽ bị ghi đè. Khi đó chạy lại `scripts/local-install.sh`. Với bản cài theo tài khoản, phải gỡ gói apt (`sudo apt remove ibus-bamboo`), nếu không IBus sẽ dùng bản của gói.

## Giấy phép

GNU General Public License v3.0, giống dự án gốc.
