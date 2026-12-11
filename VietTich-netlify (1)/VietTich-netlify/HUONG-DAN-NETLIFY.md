# Việt Tích – Hướng dẫn đưa lên Netlify

Gói này gồm: giao diện (`public/`), dữ liệu gốc (`public/data/`), và **Netlify Function** (`netlify/functions/api.mjs`) lo đăng nhập quản trị, chỉnh sửa nội dung và tải ảnh. Dữ liệu quản trị chỉnh sửa được lưu trong **Netlify Blobs** (lưu bền, **không mất khi deploy lại**).

## Cách 1 (khuyên dùng): deploy qua GitHub
1. Tạo kho (repository) mới trên GitHub, tải **toàn bộ nội dung thư mục này** lên (giữ nguyên cấu trúc: `netlify.toml`, `package.json`, `public/`, `netlify/`).
2. Vào https://app.netlify.com → **Add new site → Import an existing project** → chọn GitHub và kho vừa tạo.
3. Netlify tự đọc `netlify.toml` (không cần nhập lệnh build). Bấm **Deploy**.
4. **Đặt mật khẩu quản trị:** *Site configuration → Environment variables → Add a variable*: tên `ADMIN_PASSWORD`, giá trị là mật khẩu mạnh của bạn. Rồi vào *Deploys → Trigger deploy → Deploy site* để áp dụng.
5. Mở địa chỉ `https://tên-site.netlify.app`. Chân trang ghi **"Phiên bản 4.0"**. Vào menu **Quản trị** để đăng nhập.

## Bước bắt buộc sau lần deploy đầu: lưu vị trí đường cho bản đồ
Vị trí các tên đường lấy từ OpenStreetMap, truy vấn khá nặng (có thể mất 1–2 phút). Để khách không phải chờ:
1. Đăng nhập **Quản trị** (mật khẩu `ADMIN_PASSWORD`).
2. Mở **Khám phá bản đồ** và đợi đến khi thanh trạng thái ghi **"✅ … đã lưu lên máy chủ — mọi người sẽ thấy ngay"**.
3. Từ đó mọi khách mở bản đồ đều thấy đường ngay, không gọi OpenStreetMap. Khi cần cập nhật: ở trang bản đồ (đang đăng nhập) bấm **"↻ Tải lại vị trí đường…"**.

Nếu bỏ qua bước này, mỗi khách phải tự tải từ OpenStreetMap trong trình duyệt của họ (chậm, dễ lỗi khi mạng yếu).

## Cách 2: deploy bằng Netlify CLI (không cần GitHub)
```
npm install -g netlify-cli
netlify login
cd thư-mục-này
npm install
netlify deploy --prod
```
(Lần đầu CLI hỏi tạo site mới; thư mục xuất bản là `public`, thư mục functions là `netlify/functions`.)

## Không dùng kéo-thả thư mục (Netlify Drop) nếu cần quản trị
Kéo-thả chỉ đưa lên phần tĩnh. Khi đó website vẫn xem được (chế độ **chỉ xem**, đọc dữ liệu từ `public/data/`), nhưng **không đăng nhập/chỉnh sửa được** vì Function không chạy.

## Mật khẩu & bảo mật (QUAN TRỌNG khi lên mạng)
- Nếu không đặt `ADMIN_PASSWORD`, hệ thống sẽ sử dụng mật khẩu mặc định được cấu hình trong mã nguồn. Ai biết mật khẩu này đều có thể đăng nhập.
- Hãy đặt biến `ADMIN_PASSWORD` riêng trong Netlify ngay sau khi deploy.
- Tùy chọn: đặt thêm `SESSION_SECRET` (chuỗi ngẫu nhiên dài) để ký phiên đăng nhập. Đổi mật khẩu sẽ tự đăng xuất các phiên cũ.
- Nhập sai mật khẩu 5 lần sẽ bị khóa 10 phút (theo địa chỉ IP).
- Khóa Google Maps (nếu dùng) hiển thị công khai trên trình duyệt: hãy **giới hạn theo HTTP referrer** là tên miền Netlify của bạn trong Google Cloud.

## Ngân hàng câu hỏi (chỉ quản trị viên xem được)
Câu hỏi gốc được nhúng trong Function (không nằm ở thư mục công khai). Khách chỉ nhận từng câu hỏi **không kèm đáp án** khi chơi và gửi đáp án lên để chấm. Quản trị viên xem/sửa/thêm/ẩn/xóa ở **Quản trị → Ngân hàng câu hỏi**. (Nếu Function chưa chạy — chế độ chỉ xem — trò chơi tự sinh câu hỏi từ hồ sơ nhân vật.)

## Thay đổi dữ liệu gốc
Dữ liệu gốc nằm ở `public/data/*.json` (nhân vật, lịch); câu hỏi gốc nằm trong `netlify/functions/api.mjs` (biến `Q_BASE`, sinh từ `scripts/build_questions.py`). Các chỉnh sửa của quản trị viên được lưu riêng trong Blobs và chồng lên dữ liệu gốc; nút "Khôi phục … gốc" trong Quản trị sẽ xóa các chỉnh sửa đó. Có thể tạo lại dữ liệu gốc bằng các file trong `scripts/` (cần Python), rồi deploy lại.

## Giao diện
Giao diện tự thích ứng: laptop/máy tính (menu ngang, bản đồ bên phải), máy tính bảng và điện thoại (menu ☰, bản đồ ở trên, công cụ ở dưới, nút nổi chuyển nhanh giữa bản đồ và công cụ).

## Giới hạn cần biết
- Ảnh tải lên tối đa khoảng 3,5 MB (giới hạn 6 MB mỗi yêu cầu của Netlify Functions); ảnh lớn được tự thu nhỏ trên trình duyệt.
- Gói miễn phí của Netlify có hạn mức số lần gọi Function mỗi tháng; trang này gọi khoảng 4 lần mỗi lượt tải trang. Với website lớp học/dự án nhỏ thường đủ dùng.
- Bản đồ cần Internet (OpenStreetMap/Esri/Overpass; Google nếu có khóa).
- Nếu trang báo "chế độ chỉ xem" dù đã deploy qua Git: vào *Netlify → Functions* kiểm tra hàm `api` có xuất hiện; xem *Deploys → Deploy log* để biết lỗi (thường là chưa cài được `@netlify/blobs`).

## Chạy thử trên máy (tùy chọn)
`npm install -g netlify-cli`, rồi trong thư mục này chạy `netlify dev` (mở http://localhost:8888).
