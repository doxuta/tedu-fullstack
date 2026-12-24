<p align="center"><img src="docs/logo.png" width="128" alt="Logo TEdu: chữ T là ngọn đèn bàn, thân đèn là cây bút chì chấm vào cuốn sổ mở"></p>

# TEDU: sổ tay quản lý cho người dạy thêm

> **Monorepo full-stack** cho TEdu. Điểm danh, lịch dạy, học phí, điểm số và tin nhắn phụ huynh, gọn trong một cuốn sổ.
> Trang chính là một góc dạy học 3D: mỗi món đồ trong phòng là một mục, và hiện đúng số liệu trong sổ.

<p align="center">
  <a href="https://tedu-app.netlify.app"><b>Bản chạy thật (Netlify)</b></a> ·
  <a href="https://tedu-app.netlify.app/?preview=newyear"><b>Xem trước Năm mới 2027</b></a> ·
  <a href="https://tedu-app.netlify.app/?preview=tet"><b>Xem trước Tết Đinh Mùi</b></a> ·
  <a href="https://github.com/doxuta/tedu"><b>Repo web một tệp</b></a>
</p>

![Trang chào mừng: phòng tối, đèn rọi vào bảng xanh, phấn viết tiêu đề](docs/screenshots/2027-landing.jpg)

---

## Ba phần trong một repo

| Thư mục | Là gì | Công nghệ |
|---|---|---|
| **`TEdu-quan-ly-hoc-sinh.html`** + `assets27/` | Toàn bộ web app trong **một tệp HTML**, kèm một thư mục mô hình 3D và hình thiệp | Vanilla JS · WebGL2 tự viết · localStorage · IndexedDB · Firebase (tuỳ chọn) |
| **`web27/`** | Mã nguồn giao diện 2027 và căn phòng 3D dựng bằng code trong Blender | Blender Python · Cycles · WebGL2 · CSS |
| **`server/`** | API backend tự chủ (thay thế Firebase khi muốn tự host) | TypeScript · Hono · Drizzle ORM · PostgreSQL · WebSocket |
| **`app/`** | Ứng dụng di động / desktop đa nền tảng — **có chế độ demo chạy ngay, không cần server** | Flutter (iOS · Android · macOS · Windows · Linux) |

Các phần **độc lập**, dùng riêng từng phần đều được. Web một tệp là sản phẩm chính,
server + app Flutter là phiên bản tự chủ hạ tầng.

---

## Giao diện 2027

**Trang chào mừng là một sân khấu.** Phòng tối, đèn rọi. Cuộn tới tính năng nào thì chùm đèn quét sang đúng món đồ đó, và món đồ tự diễn việc của nó: bút chì tích tên trong sổ, lịch lật tới hôm nay, phiếu học phí đóng dấu, đường điểm tự vẽ, máy tính trả lời. Mọi thứ trên sân khấu lấy từ đúng cuốn sổ mẫu của bản demo, nên bấm thử là gặp lại đúng lớp, đúng em, đúng số tiền vừa xem.

| ![Đèn rọi vào sổ điểm danh](docs/screenshots/2027-spotlight-attendance.jpg) | ![Đèn rọi vào heo đất và phiếu học phí](docs/screenshots/2027-spotlight-fees.jpg) |
|---|---|

**Trang chính là một căn phòng sống.** Bảng ghi ca dạy hôm nay, lịch có ngày âm, gáy sổ đúng tên và màu từng lớp, ảnh học sinh ghim trên bảng, giá kẹp phiếu ghi số tiền chưa thu. Nắng, trăng và ánh đèn đi theo giờ thật. Rê vào món nào món đó cử động, bấm vào là mở đúng mục.

![Trang chính](docs/screenshots/2027-dashboard.jpg)

**Mỗi khung mang màu của món đồ nó nói tới**, và gói gọn trong một màn hình.

| ![Hồ sơ học sinh](docs/screenshots/2027-profile.jpg) | ![Chế độ tối](docs/screenshots/2027-dark.jpg) |
|---|---|

![Trên điện thoại](docs/screenshots/2027-mobile.jpg)

**Logo Đèn sách.** Chữ T là ngọn đèn bàn, thân đèn là cây bút chì chấm vào cuốn sổ mở: đèn, bút, sổ, ba thứ của người ngồi soạn bài buổi tối. Mở trang thì đèn nháy một nhịp rồi sáng, trên trang chào mừng nó sáng cùng lúc với ngọn đèn bàn trong phòng, tới lễ thì đội mũ. Logo cũng dựng trong Blender ([logo.py](web27/room/logo.py)), kèm bản nét phẳng cho cỡ nhỏ.

Căn phòng dựng hoàn toàn bằng code trong Blender, nướng ánh sáng thành từng lớp rồi trộn lại bằng một máy vẽ WebGL2 tự viết, không dùng thư viện. Đèn rọi có bóng đổ thật. Máy yếu thì tự hạ độ nét, máy không có WebGL2 thì app vẫn chạy đủ, chỉ không có phòng 3D. Cách dựng lại và cách thêm một ngày lễ nằm ở [web27/README.md](web27/README.md).

**Căn phòng thay áo theo mùa.** Bốn dịp lớn có hẳn một căn phòng riêng dựng lại từ đầu, và cả app đổi màu theo.

| ![Đêm Noel: tường đỏ, rèm kẻ ô, lò sưởi cháy, nến quanh phòng, cây thông bên cửa sổ tuyết](docs/screenshots/2027-noel.jpg) | ![Đêm giao thừa: tường sao, vòm bóng bay, bóng số 2027, quả cầu gương, pháo hoa trên thành phố](docs/screenshots/2027-newyear.jpg) |
|:---:|:---:|
| **Noel**, 18/12 đến 26/12 | **Đêm giao thừa**, 27/12 đến 3/1 |
| ![Sáng mùng Một: tường vôi vàng, gạch bông, cây mai treo lì xì, câu đối, đèn lồng, mâm quả](docs/screenshots/2027-tet.jpg) | ![Chiều Valentine: chùm bóng tim, gấu bông, bình hồng, khinh khí cầu trái tim ngoài cửa sổ](docs/screenshots/2027-valentine.jpg) |
| **Tết**, 20 tháng Chạp đến rằm tháng Giêng | **Valentine**, 13/2 và 14/2 |

- **Noel:** rê qua thì ngọn nến ngả theo, bấm là tắt rồi tự cháy lại; thêm củi thì lò sưởi bùng lên.
- **Đêm giao thừa:** quả cầu gương rắc đốm sáng khắp phòng, đồng hồ đếm ngược, một nút bấm là pháo hoa nở trên thành phố.
- **Tết:** hái lộc trên cây mai, mở bao lì xì ra một lời chúc, đoàn lân múa ngang cửa sổ. Con vật của năm và năm can chi tự đổi theo lịch âm.
- **Valentine:** bấm vào chùm bóng để thả tim, mở lá thư trên bàn, thổi nến.

Mười mấy dịp còn lại (8/3, 30/4, Trung thu, 20/11...) dùng phòng ngày thường, tường và rèm tự sơn lại theo màu của dịp. Xem trước dịp nào cũng được bằng `?preview=`: [`noel`](https://tedu-app.netlify.app/?preview=noel), [`newyear`](https://tedu-app.netlify.app/?preview=newyear), [`tet`](https://tedu-app.netlify.app/?preview=tet), [`valentine`](https://tedu-app.netlify.app/?preview=valentine); thêm `&chao` để đứng ở trang chào mừng.

---

## Tính năng chính

**📒 Lớp học** — hồ sơ học sinh (thêm một-một hoặc dán cả bảng từ Excel), ca học theo kỳ,
sổ lớp, thời khoá biểu dạng lịch thật, điểm danh có mặt / vắng / trễ.

**💰 Tài chính** — học phí tự cộng theo buổi thực học × đơn giá; lưới buổi 3 màu kiểu Excel
(chưa lập phiếu → chờ thu → đã thu); **phiếu học phí** có số phiếu, tiền bằng chữ,
mã VietQR điền sẵn số tiền và con dấu đỏ "ĐÃ THU ĐỦ";
link phiếu gửi phụ huynh xem không cần tài khoản; báo cáo thu nhập + xuất CSV.

**📚 Học tập** — điểm kiểm tra + biểu đồ tiến bộ, giáo án, thư viện tài liệu mọi định dạng
(lưu ngay trong trình duyệt), cẩm nang A-Z có minh hoạ tương tác.

**🤖 Trợ lý AI** — ra lệnh tiếng Việt tự nhiên: *"thêm học sinh Lan lớp 8A môn Văn 160k"*,
*"điểm danh Toán 9 hôm nay"*, *"ai chưa đóng tiền?"* — luôn hiện thẻ xác nhận trước khi ghi sổ.
Chạy offline sẵn, dán key Gemini (miễn phí) là trò chuyện thoải mái. Có mic tiếng Việt 🎤.

**🎉 20 ngày lễ tự động** — thuật toán âm lịch (UTC+7) tính đúng Tết, Trung thu, Giỗ Tổ...
cho **mọi năm về sau**, ghi đúng năm can chi (Đinh Mùi 2027 → Mậu Thân 2028 → ...).
Noel, Năm mới, Tết và Valentine có phòng 3D riêng; các dịp khác thì tường, rèm, màu trang và câu chúc đổi theo.
Tất cả tự bật đúng ngày và tự trả lại phòng thường khi hết lễ.

**☁️ Tài khoản & vận hành** — đăng nhập Google, mỗi giáo viên một sổ riêng tự đồng bộ,
chế độ demo đầy dữ liệu mẫu, trang quản trị (khoá tài khoản, bảo trì, thông báo),
chat giáo viên ↔ admin có báo email. Ba ngôn ngữ VI / EN / 한국어. Chế độ tối
(mặc định luôn sáng).

---

## Chạy thử trong 30 giây

**Web (không cần cài gì):**
```bash
# mở thẳng tệp trong trình duyệt
open TEdu-quan-ly-hoc-sinh.html
# hoặc chạy qua một máy chủ tĩnh để dùng mô hình 3D trong assets27/
python3 -m http.server 8899
```
hoặc vào https://tedu-app.netlify.app → bấm **"Xem thử bản demo"**.

**Server (tự host, cần Docker + Node 20+):**
```bash
docker compose up -d          # Postgres 16
cd server
cp .env.example .env          # điền secret của bạn
npm install
npm run db:migrate
npm run dev                   # http://localhost:8787
npm test                      # vitest — bộ test API
```

**App Flutter (chỉ cần Flutter SDK — không cần server):**
```bash
cd app
flutter create .              # sinh lại platform scaffolding (đã gitignore)
flutter pub get
dart run flutter_launcher_icons   # biểu tượng TEdu cho mọi nền tảng (tuỳ chọn)
flutter run                   # chọn thiết bị: iOS / Android / macOS...
```
Mở app → bấm **「 XEM THỬ BẢN DEMO 」**: sổ mẫu đầy đủ 12 học sinh, 6 ca học, 8 tuần
điểm danh, học phí, biểu đồ điểm, giáo án, phiếu thu PDF — mọi thao tác chạy thật, offline 100%.
Muốn dùng server thật: `./scripts/dev.sh` rồi trỏ máy chủ `http://localhost:8787` ở màn đăng nhập.
Chi tiết + test + kiến trúc: **[app/README.md](app/README.md)**.

![App Flutter — dashboard bản demo](docs/screenshots/app-flutter-dashboard.png)

---

## Cấu trúc

```
TEDU/
├── TEdu-quan-ly-hoc-sinh.html   ← web app trọn vẹn trong 1 tệp
├── assets27/                    ← mô hình 3D đã nướng ánh sáng và hình thiệp, đặt cạnh tệp HTML
├── web27/                       ← mã nguồn giao diện 2027 (build.py ghép vào tệp HTML)
│   └── room/                    ← căn phòng 3D dựng bằng Blender Python
├── docker-compose.yml           ← Postgres 16 cho server
├── docs/
│   ├── API.md                   ← tài liệu REST API
│   ├── ARCHITECTURE.md          ← kiến trúc tổng thể
│   └── screenshots/             ← ảnh trong README này
├── scripts/dev.sh               ← chạy cả server + app một lệnh
├── server/
│   ├── src/
│   │   ├── index.ts             ← khởi động Hono + WebSocket
│   │   ├── auth/                ← JWT, mật khẩu, routes đăng nhập
│   │   ├── db/                  ← schema Drizzle, migrate, DDL
│   │   └── modules/             ← students, classes, attendance, fees,
│   │                              files, stats, sync, admin
│   └── test/api.test.ts         ← kiểm thử tích hợp
└── app/
    └── lib/
        ├── core/                ← api client, app state, i18n, theme vintage
        ├── data/models.dart
        ├── features/            ← 12 màn hình: dashboard, students, classes,
        │                          attendance, fees + receipt, scores, lessons,
        │                          timetable, ai, admin, settings, auth
        └── widgets/vintage.dart ← bộ widget giấy ngà / triện / letterpress
```

## Kiến trúc & quyết định thiết kế

- **Web một-file là cố ý**: giáo viên không rành kỹ thuật chỉ cần *mở file* hoặc *mở link*.
  Không build step — sửa file, lưu, tải lại là xong. Dữ liệu localStorage (mỗi tài khoản một khoá),
  tài liệu nằm trong IndexedDB ngay trên máy, đồng bộ mây qua Firebase là **tuỳ chọn**.
- **Server tự chủ** dành cho ai muốn thoát Firebase: Hono (nhẹ, chuẩn Web API), Drizzle
  (schema là code TypeScript), realtime qua WebSocket, kiểm thử bằng Vitest.
- **Flutter một codebase** ra iOS/Android/desktop; bộ widget `vintage.dart` tái tạo đúng
  ngôn ngữ giấy-mực-triện của web. Chế độ demo là một `DemoApi` kế thừa `ApiClient` —
  máy chủ giả trong bộ nhớ trả lời đúng các route REST của server thật, nên không màn hình
  nào phải sửa để chạy offline.
- **Bảo mật**: `.env` và thư mục dữ liệu Postgres không bao giờ vào git (xem `.gitignore`);
  apiKey Firebase trong file HTML là public identifier theo thiết kế của Firebase —
  quyền truy cập thật nằm ở Firestore Security Rules.

## Giấy phép

MIT — dùng, sửa, chia sẻ thoải mái, giữ dòng bản quyền.

<p align="center">Kept with care ❦ TEdu · EST. 2026<br>
By <b>Matthew Doan</b> — TEducation · cùng Claude ☕</p>
