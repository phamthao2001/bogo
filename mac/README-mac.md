# BoGo cho macOS

Bản macOS dùng chung core `bogo/` với bản Linux, nhưng lớp nhận phím khác
hẳn: macOS không có IBus, nên BoGo chạy theo mô hình **event tap** giống
OpenKey/EVKey — chặn phím toàn cục, ký tự thường nhả thẳng cho ứng dụng,
khi từ bị biến đổi (thêm dấu) thì nuốt phím và gửi backspace + phần chữ mới.

```
Bàn phím ─> CGEventTap (mac/bogo_mac.py, PyObjC)
                 │
                 └── bogo/session.py  TypingSession — máy trạng thái thay-chữ
                          │           (dùng chung, có unit test riêng)
                          └── bogo/ime.py — luật Telex/VNI (dùng chung 100%)
```

## Cài đặt (trên máy Mac)

```bash
cd bogo/mac
./install-mac.sh
```

Rồi cấp quyền **Accessibility** cho `python3` (System Settings → Privacy &
Security → Accessibility) — bắt buộc, không có thì event tap bị từ chối.

- Bật/tắt tiếng Việt: **Ctrl + Option + Space**
- Cấu hình: `~/Library/Application Support/bogo/config.json`
  (`input_method`: telex/vni, `tone_style`: old/new)
- Log: `/tmp/bogo-mac.log`
- Gỡ: `./uninstall-mac.sh`

## Trạng thái & hạn chế

- **Chưa được chạy thử trên máy Mac thật** — phần logic gõ (TypingSession)
  đã có unit test đầy đủ chạy trên mọi nền tảng, nhưng phần Quartz/PyObjC
  cần một máy Mac để kiểm chứng lần đầu. Nếu gặp lỗi API, xem
  `/tmp/bogo-mac.log`.
- Ô nhập mật khẩu (secure input) không nhận event tap — hệ thống chặn,
  đây là hành vi đúng.
- Ứng dụng tự vẽ bàn phím/game có thể không tương thích.
- Nếu dùng Karabiner-Elements, để BoGo chạy sau nó (thứ tự tap).

## Thử logic không cần Mac

```bash
python3 -m unittest tests.test_session   # máy trạng thái thay-chữ
python3 -m bogo tieengs vieetj           # luật gõ
```
