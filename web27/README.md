# TEdu 2027: mã nguồn giao diện

Giao diện 2027 được viết ở đây rồi ghép vào `TEdu-quan-ly-hoc-sinh.html`. Dữ liệu và cách dùng của app không đổi, thư mục này chỉ lo phần nhìn và chuyển động.

```
web27/
├── build.py        ghép mọi thứ vào tệp HTML chính (chạy lại bao nhiêu lần cũng được)
├── dau27.html  cho27.html    màn chờ hiện ngay khi tệp còn đang tải
├── room27.js       máy vẽ WebGL2 cho căn phòng 3D: ánh sáng, đèn rọi có bóng, chuyển động từng món
├── landing27.js    trang chào mừng: đèn rọi theo từng tính năng, nội dung diễn trên vật thật
├── ui27.js         các trang trong app: căn phòng, thẻ, hộp thoại, biểu đồ, tìm nhanh, ngày lễ
├── ui27.css  landing27.html  i18n27.js  slip27.css  ui/
├── test/           các trang thử, mở qua máy chủ 8899
└── room/           mô hình 3D dựng hoàn toàn bằng code trong Blender
    ├── room.py     dựng đồ vật và ánh sáng
    ├── bake.py     nướng ánh sáng (Cycles)
    ├── pack.py     đóng gói cho web
    ├── ui.py       vẽ khung bảng xanh, dây cờ, heo đất cho phiếu học phí
    ├── land.png    bờ biển cho quả địa cầu (Natural Earth 1:110m, phạm vi công cộng)
    └── base/       phòng gốc đã dựng (base.blend, state.json), chỉ nằm trên máy, không đưa lên git
```

Kết quả nướng nằm ở `assets27/`, phải đưa lên cùng chỗ với tệp HTML.

## Chạy thử

```bash
cd web27 && python3 build.py ../TEdu-27.html      # bản thử, không đụng tệp chính
cd .. && python3 -m http.server 8899
```

Mở `http://localhost:8899/TEdu-27.html?preview=newyear`. `preview=<dịp>` xem trước một ngày lễ, thêm `&chao` thì mở thẳng trang chào mừng của dịp đó. Khi ưng thì `python3 build.py` (không tham số) ghép vào tệp chính.

Trong `test/` có ba trang soi nhanh: `chao-mung.html` (từng chặng của trang chào mừng), `trong-app.html` (các trang trong app, hộp thoại, điện thoại), `gia-ngay.html` (giả ngày giờ để thử lịch bật tắt ngày lễ).

`test/chup/` là bộ kịch bản tự mở Chrome, chụp ảnh và báo lỗi. Lần đầu chạy `npm i` trong thư mục đó, ảnh ra ở `_ui/rd/`:

| Lệnh | Kiểm gì |
|---|---|
| `node chang.mjs 1440x810,390x844 0,1,2,3,4,5,6 vi` | từng chặng của trang chào mừng ở nhiều cỡ màn hình, ba ngôn ngữ, giả ngày bằng `T=2027-02-06T09:00`, đổi dịp bằng `P=noel` |
| `node dien-thoai.mjs 390 vi` | mọi trang và hộp thoại trên điện thoại, báo `!!` nếu trang bị tràn ngang |
| `node bam-thu.mjs` | bấm nút "thử" ở trang chào mừng, chụp trang demo mở ra |
| `node so-mau.mjs` | sổ mẫu vào nhiều ngày khác nhau |
| `node phong-cham.mjs` | phông chữ về muộn hoặc mất mạng |
| `node mang-cham.mjs` | người dùng thấy gì trong lúc tải trên mạng 6, 12 và 60 Mbps; `CU=1` là người đang dùng |
| `node dich.mjs en` | chữ Việt còn sót ở bản tiếng Anh, tiếng Hàn |
| `node safari.mjs`, `node fps.mjs`, `node readme.mjs vi` | máy Safari, độ mượt, ảnh cho README |

## Dựng lại căn phòng

Cần Blender 5 trở lên. `B` là thư mục tạm.

```bash
cd web27/room
blender -b -P bake.py -- base $B 2560 352       # phòng gốc, chạy trước
blender -b -P bake.py -- bare $B
blender -b -P bake.py -- fest icons $B 768 288
blender -b -P bake.py -- fest newyear $B 1024 288
python3 pack.py $B ../../assets27 base icons newyear
```

Căn phòng Noel là một căn riêng (tường đỏ, lò sưởi thay tủ thấp, mèo dời chỗ, luôn ở buổi tối), nướng nguyên căn chứ không dựa vào phòng gốc:

```bash
MARGIN=4 blender -b -P bake.py -- room noel $B 3072 192      # khoảng 12 phút
MARGIN=4 blender -b -P bake.py -- re lamp,flash $B 3072 192 noel   # chỉ nướng lại vài lớp
python3 pack.py $B ../../assets27 noel
blender -b -P ui.py -- $B frame-noel noel                    # khung menu và dây thông đầu trang
```

Chỉ thêm một ngày lễ vào phòng gốc thì khỏi nướng lại phòng: chép `room/base/base.blend` và `room/base/state.json` vào `$B` rồi chạy thẳng bước `fest`. Hai tệp này phải đi cùng bộ `assets27/base-*` đang dùng, nướng lại phòng gốc thì nhớ chép bản mới vào `room/base/`.

Mỗi gói gồm một tấm lưới (`.bin`) và các lớp ánh sáng riêng: `amb` ánh sáng phòng, `sun` nắng, `night` đêm, `lamp` đèn bàn (ở phòng Noel có cả nến và đèn cây), `flash` pháo hoa (ở phòng Noel là lửa lò sưởi, web cho bập bùng). Web tự trộn các lớp theo giờ thật. Màu của đồ vật tách khỏi ánh sáng: vật liệu trơn để màu ở đỉnh lưới, vật có hoa văn (mèo, quả địa cầu) để ở tấm `col`.

## Thêm một ngày lễ

Có hai mức. **Thêm đồ**: giữ phòng gốc, nướng thêm một gói đồ trang trí (như `newyear`), làm theo các bước dưới. **Đổi cả phòng**: khai báo thêm `room=True` và `skin=dict(...)` trong `FEST` để sơn lại tường, đổi gỗ, rèm, thảm, thay hoặc dời món đồ, thêm nguồn sáng (xem `SKIN_NOEL`), rồi nướng bằng lệnh `room`; trong `FESTS27` dùng `room:'<tên>'` thay cho `pack`, thêm `mood` nếu phòng có giờ riêng, và một khối màu `html[data-fest=<tên>]` trong `ui27.css` để nền trang, menu, thẻ, sân khấu chào mừng đổi theo.

1. Tìm ý và nghĩ chuyển động trước: món nào, đặt ở đâu trong phòng, rê vào thì cử động ra sao.
2. `room.py`: viết `fest_<tên>()` rồi khai báo trong `FEST`. Xem `fest_noel` làm mẫu, dùng lại các hàm `box cyl ball lathe tube ext melt paint grp piv decal`, cùng `fir bow star gift glow` cho dây lá, nơ, sao, hộp quà, bóng đèn.
3. Trong `FEST['<tên>'] = dict(build=..., hide=[món tạm cất], follow={món: món mẹ}, dens={món: mật độ điểm ảnh}, gloss={món: độ bóng}, fixed=[món chỉ xoay trong mặt tường, bỏ được lưng], ghost=[món bay lượn, không để lại bóng])`. Xem thử từng góc trước khi nướng: `blender -b -P room.py -- preview OUT amb 900 700 48 set=<tên> cx=-3.1 width=2.3 tz=1.25 el=8`, rồi `python3 mix.py OUT OUT.jpg amb=1.05`.
4. Nướng: `blender -b -P bake.py -- fest <tên> $B 1536 208`, rồi `python3 pack.py $B ../../assets27 <tên>`.
5. `ui.py`: vẽ dây trang trí ngang đầu trang (hai mép phải nối liền nhau), xuất `bunting-<tên>.webp` vào `ui/` và `assets27/`.
6. `room27.js`: thêm cử động của món mới vào `ACT`, nhịp nghỉ vào `IDLE`.
7. `ui27.js`: điền dòng của dịp đó trong `FESTS27` (`pack`, `bunt`, màu nhấn, hạt rơi, câu chúc).
8. Xem thử bằng `?preview=<tên>`, soi gần từng món bằng cách rê và bấm, xem cả điện thoại và chế độ tối.

Quy ước: đồ trang trí ngày lễ nào cũng dựng bằng Blender, không dùng ảnh chụp hay hình vẽ phẳng, để không lạc khỏi căn phòng.
