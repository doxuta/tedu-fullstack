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
    ├── room.py     đồ đạc chung, phòng Noel và mọi khối dựng dùng chung
    ├── phong_ngaythuong.py    màu sơn và vải của phòng ngày thường
    ├── phong_nammoi.py  phong_tet.py  phong_valentine.py    phòng riêng của từng dịp, room.py tự nạp mọi tệp phong_*.py
    ├── bake.py     nướng ánh sáng (Cycles)
    ├── pack.py     đóng gói cho web
    ├── ui.py       vẽ khung bảng xanh, dây cờ, heo đất cho phiếu học phí
    ├── logo.py  logo_goi.py    logo Đèn sách: dựng 3D, rồi đóng gói cho web và app Flutter
    ├── land.png    bờ biển cho quả địa cầu (Natural Earth 1:110m, phạm vi công cộng)
    └── base/       phòng ngày thường đã dựng (base.blend, state.json), chỉ nằm trên máy, không đưa lên git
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
| `node chang.mjs 1440x810,390x844 0,1,2,3,4,5,6 vi` | từng chặng của trang chào mừng ở nhiều cỡ màn hình, ba ngôn ngữ, giả ngày bằng `T=2027-02-06T09:00`, đổi dịp bằng `P=noel`, `P=thuong` là phòng ngày thường |
| `node dien-thoai.mjs 390 vi` | mọi trang và hộp thoại trên điện thoại, báo `!!` nếu trang bị tràn ngang |
| `P=tet node moi-trang.mjs 1440x900 toi` | mọi trang và hộp thoại trên máy tính (bỏ `toi` là chế độ sáng, `390x844` là điện thoại), ảnh ra ở `_ui/tr/` |
| `node mon-do.mjs thuong,tet` | bấm từng món đồ trong phòng, đọc nhãn ở ba ngôn ngữ, báo `!!` nếu còn chữ Việt |
| `node doi-dip.mjs` | đổi qua lại giữa các phòng, và lúc nửa đêm 26 sang 27/12 |
| `node bam-thu.mjs` | bấm nút "thử" ở trang chào mừng, chụp trang demo mở ra |
| `node so-mau.mjs` | sổ mẫu vào nhiều ngày khác nhau |
| `node phong-cham.mjs` | phông chữ về muộn hoặc mất mạng |
| `node mang-cham.mjs` | người dùng thấy gì trong lúc tải trên mạng 6, 12 và 60 Mbps; `CU=1` là người đang dùng |
| `node dich.mjs en` | chữ Việt còn sót ở bản tiếng Anh, tiếng Hàn |
| `node safari.mjs`, `node fps.mjs`, `node readme.mjs vi` | máy Safari, độ mượt, ảnh cho README (nén lại bằng `python3 ghep_anh.py`) |

## Dựng lại căn phòng

Cần Blender 5 trở lên. `B` là thư mục tạm.

```bash
cd web27/room
MARGIN=4 blender -b -P bake.py -- room base $B 3072 192     # phòng ngày thường, đủ năm lớp ánh sáng
blender -b -P bake.py -- fest icons $B 768 288               # món đồ đứng riêng làm biểu tượng
python3 pack.py $B ../../assets27 base icons
```

Màu tường, rèm, thảm, gỗ của phòng ngày thường nằm ở `phong_ngaythuong.py`. Phòng này đi theo giờ thật: nắng, hoàng hôn, trăng, tối thì phòng dịu xuống và đèn ấm lên.

Mỗi dịp lớn có một căn phòng riêng, nướng nguyên căn chứ không dựa vào phòng ngày thường:

| Tên | Căn phòng | Bật khi |
|---|---|---|
| `noel` | đêm Noel: tường đỏ, lò sưởi thay tủ thấp, nến, mèo nằm sưởi | 18/12 đến 26/12 |
| `newyear` | đêm giao thừa: tường sao, vòm bóng bay, quả cầu gương rắc đốm sáng, pháo hoa trên thành phố, bánh kem cắm pháo bông | 27/12 đến 3/1 |
| `tet` | sáng mùng Một: tường vôi vàng, gạch bông, cây mai treo lì xì, câu đối, mâm quả, con vật của năm, đoàn lân qua cửa sổ | 20 tháng Chạp đến rằm tháng Giêng |
| `valentine` | chiều hoa hồng: chùm bóng tim, gấu bông, bình hồng, thư tay, khinh khí cầu trái tim | 13/2 và 14/2 |

```bash
MARGIN=4 blender -b -P bake.py -- room tet $B 3072 192             # khoảng 10 phút mỗi phòng trên M-series
MARGIN=4 blender -b -P bake.py -- re lamp,night $B 3072 192 tet    # chỉ nướng lại vài lớp
python3 pack.py $B ../../assets27 tet
blender -b -P ui.py -- $B frame-tet tet                            # khung menu và dây trang trí đầu trang
```

Mười mấy dịp nhỏ còn lại không có phòng riêng: web sơn lại phòng ngày thường ngay trên lưới (`paint` trong `FESTS27`, bốn màu: hai sọc tường, rèm, nệm), nên muốn đổi tông một dịp chỉ cần sửa bốn mã màu đó và `bg` (màu trang).

Năm sau: bóng số của đêm giao thừa có sẵn bản 2027, 2028, 2029 (`alt` trong `FEST['newyear']`), web tự chọn theo năm. Con dê chỉ hiện trong năm Mùi; muốn có con vật của năm khác thì dựng thêm một món rồi cho `ui27.js` chọn theo `canChiOf`.

Chỉ thêm vài món vào phòng ngày thường thì khỏi nướng lại phòng: chép `room/base/base.blend` và `room/base/state.json` vào `$B` rồi chạy `bake.py -- fest <tên>`. Hai tệp này phải đi cùng bộ `assets27/base-*` đang dùng, nướng lại phòng ngày thường thì nhớ chép bản mới vào `room/base/`.

Mỗi gói gồm một tấm lưới (`.bin`) và các lớp ánh sáng riêng: `amb` ánh sáng phòng, `sun` nắng, `night` đêm, `lamp` đèn bàn cùng nến, đèn lồng, `flash` pháo hoa hắt qua cửa sổ (ở phòng Noel là lửa lò sưởi, web cho bập bùng). Phòng riêng khai báo lớp nào thì chỉ nướng và tải lớp đó (`layers`). Web tự trộn các lớp theo giờ thật. Màu của đồ vật tách khỏi ánh sáng: vật liệu trơn để màu ở đỉnh lưới, vật có hoa văn (mèo, quả địa cầu) để ở tấm `col`.

## Logo

Chữ T là ngọn đèn bàn, thân đèn là cây bút chì chấm vào khe cuốn sổ mở, đặt trong một hốc xanh đêm.

```bash
blender -b -P logo.py -- $B 1024 400 tat,bat,noel,newyear,tet,valentine,hoa
python3 logo_goi.py $B
```

- `ui/logo-tat.webp`, `ui/logo-bat.webp`: cùng góc máy, một ảnh tắt đèn, một ảnh bật đèn. CSS chồng hai ảnh (`.logo-badge`, màn chờ `#sp27`) rồi cho ảnh bật hiện dần, nên đèn sáng thật chứ không phải phủ màu.
- `assets27/mu-*.webp`: mũ lễ, rộng gấp rưỡi khối logo, đặt chồng bằng `::after`. Dịp nào đội gì khai ở `fest27` trong `ui27.js`.
- `ui/logo-nho.svg`: bản nét phẳng, chữ T to hơn, cho biểu tượng tab và mọi chỗ nhỏ hơn 32 điểm ảnh. Đang nhúng trong thẻ `<link rel="icon">` của tệp HTML chính.
- `assets27/logo-180.png` khi ghim lên màn hình chính, `docs/logo.png` cho README, `app/assets/` cho app Flutter.

## Thêm một ngày lễ

Dịp nhỏ thì thêm một dòng `FESTS27` với `bg`, `paint`, `bulbs`, câu chúc là đủ. Dịp lớn thì dựng cả căn phòng, vì màu của phòng mới là thứ người dùng nhìn thấy trước tiên. Viết một tệp `phong_<tên>.py` theo mẫu các phòng đang có: `SKIN_<TÊN>` sơn lại tường, gỗ, rèm, thảm, thay hoặc dời món đồ, thêm nguồn sáng; `fest_<tên>()` đặt đồ trang trí; `FEST['<tên>']` khai báo.

1. Tìm ý và nghĩ chuyển động trước: món nào, đặt ở đâu trong phòng, rê vào thì cử động ra sao.
2. Dùng lại các hàm `box cyl ball lathe tube ext melt paint grp piv decal`, cùng `fir bow star gift glow` cho dây lá, nơ, sao, hộp quà, bóng đèn, `blossom rose leaf` cho hoa, `heart3 balloon_text` cho bóng bay.
3. `FEST['<tên>'] = dict(build=..., skin=..., room=True, layers=(các lớp ánh sáng), flat=[mặt phẳng có hoa văn dán lên], hide=[món tạm cất], follow={món: món mẹ}, dens={món: mật độ điểm ảnh}, gloss={món: độ bóng}, fixed=[món chỉ xoay trong mặt tường, bỏ được lưng], ghost=[món bay lượn, không để lại bóng], alt={bản thay thế: bản chính})`. Xem thử từng góc trước khi nướng: `blender -b -P room.py -- preview OUT amb 900 700 48 set=<tên> cx=-3.1 width=2.3 tz=1.25 el=8`, rồi `python3 mix.py OUT OUT.jpg amb=.24,.27,.43 night=.62,.68,.96 lamp=1.2` để trộn thử như trên web.
4. Nướng bằng lệnh `room`, rồi `python3 pack.py $B ../../assets27 <tên>`.
5. `ui.py`: vẽ dây trang trí ngang đầu trang (hai mép phải nối liền nhau), xuất `bunting-<tên>.webp` vào `ui/` và `assets27/`, khung menu `frame-<tên>.webp` vào `ui/`.
6. `room27.js`: thêm cử động của món mới vào `ACT`, nhịp nghỉ vào `IDLE`.
7. `ui27.js`: điền dòng của dịp đó trong `FESTS27` (`room`, `bunt`, `mood` là giờ và cách nhuộm ánh sáng, màu nhấn, hạt rơi, câu chúc), nhãn món đồ trong `PICK27`. `ui27.css`: một khối màu `html[data-fest=<tên>]` cho nền trang, menu, thẻ, sân khấu chào mừng, cả chế độ tối.
8. Xem thử bằng `?preview=<tên>`, soi gần từng món bằng cách rê và bấm, xem cả điện thoại và chế độ tối.

Quy ước: đồ trang trí ngày lễ nào cũng dựng bằng Blender, không dùng ảnh chụp hay hình vẽ phẳng, để không lạc khỏi căn phòng.
