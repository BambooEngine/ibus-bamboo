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

Mọi distro đều cài bằng một lệnh, `./install.sh`. Bản cài gồm engine, **bảng điều khiển GTK** và **biểu tượng V/E trên khay hệ thống**.

| Desktop | Biểu tượng V/E | Đã kiểm tra |
|---|---|---|
| Linux Mint Cinnamon, MATE, Xfce | XApp: nhấp trái chuyển Việt/Anh, nhấp phải mở menu | Linux Mint 22.3 (máy thật) |
| Ubuntu GNOME | AppIndicator (Ubuntu bật sẵn): bấm vào để mở menu | Ubuntu 22.04, 24.04, 26.04 (Docker, chưa có GNOME thật) |

Nên dùng phiên **Xorg (X11)**.

<img src="docs/bamboo-panel.png" width="640" alt="Bảng điều khiển Bamboo, trang Chung: kiểu gõ, bảng mã, phím chuyển và chế độ gõ mặc định">

### Cài lần đầu

**1. Tải mã nguồn**

```sh
sudo apt install git
git clone git@github.com:irisvn/ibus-bamboo.git ~/Dev/ibus-bamboo
```

**2. Cài đặt**

Chạy trong một terminal thông thường của phiên desktop, bằng tài khoản thường (không thêm `sudo`, script sẽ tự hỏi mật khẩu khi cần):

```sh
cd ~/Dev/ibus-bamboo && ./install.sh
```

Script lần lượt:

1. Cài các gói còn thiếu (Go, GTK, IBus, thư viện cho biểu tượng khay…).
2. Chạy test và build engine.
3. Gỡ bản cài theo tài khoản cũ trong `~/.local`, nếu có.
4. Cài engine, bảng điều khiển và biểu tượng V/E vào `/usr`.
5. Khởi động lại IBus.
6. Thêm Bamboo vào danh sách bộ gõ: trên GNOME là **Settings → Keyboard → Input Sources**, trên desktop khác là danh sách của IBus.
7. Bật biểu tượng V/E.

Nếu máy chưa dùng IBus (Linux Mint mặc định), script chọn IBus qua `im-config`. Khi đó cần **đăng xuất rồi đăng nhập lại**.

**3. Thiết lập trong bảng điều khiển**

Mở **Bamboo – Bộ gõ tiếng Việt** từ menu ứng dụng hoặc từ menu của biểu tượng V/E. Ở trang **Chung**, chọn **Chế độ gõ** là **3. ForwardKeyEvent I** (không gạch chân), rồi nhấn **Áp dụng** (hoặc <kbd>Ctrl</kbd>+<kbd>S</kbd>). Các trang khác:

- **Chính tả & dấu**: bỏ dấu tự do, đặt dấu kiểu mới (hoà/hòa), kiểm tra chính tả, gõ đ tự do.
- **Gõ tắt**: bật/tắt và sửa trực tiếp bảng gõ tắt.
- **Ứng dụng**: xem, đổi hoặc xoá chế độ gõ đã đặt riêng cho từng ứng dụng, trang web.
- **Phím tắt**: đổi phím mở menu chế độ gõ (mặc định <kbd>Shift</kbd>+<kbd>~</kbd>), emoji, nhập mã Unicode.
- **Hệ thống**: biểu tượng V/E, tự bật tiếng Việt khi đăng nhập (trừ GNOME), trình chỉnh sửa nâng cao.

Chế độ đặt riêng cho từng ứng dụng vẫn được ưu tiên hơn chế độ mặc định. Phím chuyển Việt/Anh áp dụng cho toàn bộ IBus.

**4. Mở lại các ứng dụng đang chạy** (Zed, trình duyệt…) để chúng kết nối lại với IBus.

Gỡ cài đặt: `./install.sh --uninstall`. Cấu hình trong `~/.config/ibus-bamboo` được giữ lại.

Các bước trên được kiểm tra tự động trên Ubuntu 22.04, 24.04 và 26.04 sạch bằng Docker: cài gói, build, cài đặt, nâng cấp từ bản `~/.local` cũ, bảng điều khiển, biểu tượng khay, gõ thử qua IBus trên X ảo, gỡ cài đặt. Chạy lại bằng `tests/distro/run.sh` (cần Docker). Bộ test không thay được phiên GNOME thật: dịch vụ systemd của IBus, Wayland, cách GNOME hiển thị biểu tượng khay chưa được kiểm tra.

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

Sau khi sửa code hoặc kéo bản mới về, chạy lại lệnh cài đặt:

```sh
cd ~/Dev/ibus-bamboo
git pull
./install.sh
```

- Trước khi ghi đè, script sao lưu engine đang dùng thành `/usr/lib/ibus-bamboo/ibus-engine-bamboo.bak-<thời gian>`.
- Chỉ muốn chạy test và build, không cài: `./install.sh --build`.

Muốn lấy thêm thay đổi mới từ dự án gốc:

```sh
git remote add upstream https://github.com/BambooEngine/ibus-bamboo.git   # chỉ chạy lần đầu
git fetch upstream
git merge upstream/master
./install.sh
```

### Quay lại bản cũ

Sau mỗi lần cài có thay đổi engine, `./install.sh` in ra lệnh rollback tương ứng. Trên GNOME, lệnh có dạng:

```sh
sudo install -m755 /usr/lib/ibus-bamboo/ibus-engine-bamboo.bak-<thời gian> /usr/lib/ibus-bamboo/ibus-engine-bamboo
systemctl --user restart org.freedesktop.IBus.session.GNOME.service
```

Hoặc `git checkout` về commit cũ rồi chạy lại `./install.sh`.

## Sử dụng

### Bật/tắt tiếng Việt

- Chuyển giữa tiếng Anh và Bamboo: <kbd>Super</kbd>+<kbd>Space</kbd>, theo phím tắt chuyển bộ gõ của GNOME. Trên Linux Mint, dùng phím chuyển của IBus (đặt trong bảng điều khiển Bamboo hoặc `ibus-setup`), hoặc nhấp trái vào biểu tượng V/E. Trên mọi desktop đều có thể chuyển từ menu của biểu tượng V/E.
- Kiểu gõ mặc định là **Telex**. Có thể đổi sang VNI, VIQR… trong bảng điều khiển Bamboo, hoặc trong menu Bamboo trên thanh trạng thái của GNOME.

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
  Trên Linux Mint Cinnamon, IBus không chạy qua systemd, nên dùng `ibus restart --type=direct`. `./install.sh` tự chọn đúng cách.
- Nên dùng phiên **Xorg**. IBus hỗ trợ Wayland chưa tốt.
- Không cài kèm gói `ibus-bamboo` từ PPA hoặc apt: gói đó ghi vào cùng chỗ trong `/usr`. `./install.sh` dừng lại nếu thấy gói này và hướng dẫn gỡ (`sudo apt remove ibus-bamboo`).

## Giấy phép

GNU General Public License v3.0, giống dự án gốc.
