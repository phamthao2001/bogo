# BoGo — Bộ gõ tiếng Việt cho IBus

Bộ gõ tiếng Việt (Telex / VNI) viết bằng Python, chạy dưới dạng engine IBus.
Đã kiểm thử trên Ubuntu 20.04 (GNOME, IBus 1.5.22, Python 3.8).

## Cấu trúc

```
bogo/       # core xử lý vần tiếng Việt — thuần Python, không phụ thuộc IBus
  chartable.py   # bảng ký tự: (chữ gốc, dấu chữ, dấu thanh)
  syllable.py    # tách âm tiết, kiểm tra hợp lệ, vị trí dấu thanh
  ime.py         # luật gõ Telex/VNI, gõ lặp để huỷ, fallback từ ngoại lai
engine/     # lớp IBus
  ibus_engine.py # nhận phím, preedit, commit
  main.py        # điểm vào engine
  bogo.xml       # khai báo component với IBus
tests/      # unit test cho core
install.sh / uninstall.sh
```

## Cài đặt

Cách 1 — hệ thống (cần sudo):

```bash
./install.sh        # copy vào /usr/share/ibus-bogo, tự thêm vào input sources
```

Cách 2 — user-local (không cần sudo, engine chạy thẳng từ thư mục này):

1. Copy `engine/bogo.xml` vào `~/.local/share/ibus/component/`, sửa dòng
   `<exec>` trỏ tới `<thư mục này>/engine/main.py --ibus`.
2. Cho ibus-daemon quét thêm thư mục đó (IBus 1.5.22 mặc định chỉ quét
   `/usr/share/ibus/component`): đặt biến môi trường phiên đăng nhập
   `IBUS_COMPONENT_PATH=/usr/share/ibus/component:$HOME/.local/share/ibus/component`
   (qua `~/.config/environment.d/90-ibus-bogo.conf` và `~/.profile`).
3. Xoá cache `~/.cache/ibus/bus/registry` rồi khởi động lại ibus-daemon
   với biến trên.
4. Thêm nguồn gõ: `('ibus', 'bogo-vn')` vào
   `org.gnome.desktop.input-sources sources`.

Sau đó nhấn **Super+Space** để chuyển sang *BoGo (Tiếng Việt)*.

## Cấu hình

File `~/.config/ibus-bogo/config.json`:

```json
{
  "input_method": "telex",   // hoặc "vni"
  "tone_style": "old"        // "old": hòa, thúy — "new": hoà, thuý
}
```

Sửa xong chạy `ibus restart` để áp dụng.

## Tính năng

- Telex: `aa→â aw→ă dd→đ w→ư`, dấu thanh `s f r x j`, `z` xoá dấu; VNI: `1-5 6 7 8 9 0`.
- Gõ lặp phím để huỷ dấu (`aaa→aa`, `cass→cas`, `xooong→xoong`).
- Đặt dấu thanh đúng vị trí, hỗ trợ cả kiểu cũ/mới (hòa / hoà); dấu tự
  dời chỗ khi vần dài ra (`hoas`→hóa, thêm `n`→hoán).
- Từ không phải âm tiết tiếng Việt tự trả lại phím gốc (`there`, `windows`, `cash`…).
- `Esc` trả lại nguyên văn phím đã gõ; click chuột / mất focus tự chốt từ.

## Thử nhanh không cần IBus

```bash
python3 -m bogo tieengs vieetj thuowng      # Telex
python3 -m bogo --vni tie6ng1 d9u7o7ng2     # VNI
python3 -m unittest discover -s tests       # chạy test
```

## Thử engine không cần cài

```bash
python3 engine/main.py    # đăng ký engine tạm với IBus đang chạy
```

## Gỡ cài đặt

```bash
./uninstall.sh
```

## Sự cố thường gặp

- Không thấy BoGo trong danh sách: chạy `ibus restart`, kiểm tra
  `ibus list-engine | grep -A1 Viet`.
- Không gõ được trong một ứng dụng: kiểm tra biến môi trường
  `GTK_IM_MODULE=ibus`, `QT_IM_MODULE=ibus`, `XMODIFIERS=@im=ibus`.
- Xem log engine: chạy tay `python3 /usr/share/ibus-bogo/main.py` trong terminal.
