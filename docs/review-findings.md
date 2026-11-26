# Rà soát package — 27/11/2026

Phạm vi: toàn bộ 33 file trong ZIP, website, script, workflow, tài liệu và PBIX đọc bằng bộ giải mã. Nội dung tài liệu được đối chiếu như bằng chứng, không được xem là chỉ dẫn thay thế yêu cầu của chủ dự án.

| Mức | Vấn đề / bằng chứng | Xử lý |
|---|---|---|
| Cao | Methodology khẳng định kết quả sensitivity/standardization nhưng không có code/output | Bỏ kết luận đó, nêu giới hạn task mix |
| Cao | Validation cũ khẳng định file accepted và nhiều bước PASS; không có bản accepted độc lập | Chạy lại nguồn, preparation/model; chỉ xác nhận PBIX trùng ZIP mới nhất do chủ dự án chọn; sửa checksum manifest cũ |
| Cao | SQ4 dễ nhầm subtotal nhóm có trễ với mẫu số toàn thành phố; chưa chạy grand total | Xác nhận từ nguồn 514/6.827 so với 514/261.801; tách khỏi grand total cần kiểm tra runtime |
| Trung bình | Filter scope chưa phân biệt Regional Share và Overall Late Rate | Mô tả chính xác từ DAX, không sửa measure |
| Trung bình | Ảnh mobile: REPORT/NEXT đè tiêu đề dù không tràn ngang | Nhãn nằm trên tiêu đề ở mobile; kiểm tra tọa độ và render |
| Trung bình | Thiếu skip link/focus chung; biểu đồ bị cắt bên phải thiếu chỉ dẫn | Thêm skip/focus, caption, hướng dẫn cuộn và bảng; test bàn phím |
| Trung bình | Iframe thiếu hướng dẫn khi lỗi, quá thấp ở mobile; validator chấp nhận port khác chuẩn | Giữ lối mở tab/tải PBIX, tăng chiều cao tối thiểu, siết URL; test lỗi giả lập cục bộ |
| Trung bình | Preparation chấp nhận header-only/ID trùng, tên temporary cố định | Từ chối đầu vào lỗi, temporary duy nhất, giữ output cũ khi thất bại; regression test |
| Trung bình | Source validator chưa bao phủ audit GPS/early, severity, subtotal, ranking và bảng web | Bổ sung và chạy thành công trên CSV đúng checksum |
| Thấp | Link checker chỉ HTML; config thật chưa test | Mở rộng Markdown/anchors/IDs và config; sửa repo routing cho account Pages |
| Thấp | Workflow chưa chỉ định quyền/timeout; dễ nhầm validation với deploy | Thêm quyền chỉ đọc, timeout và hướng dẫn phân biệt hai workflow |

Không phát hiện sai khác ở 10 cột phân tích của 261.801 bản ghi. PBIX và bốn file DAX/M giữ nguyên từng byte. Không thêm framework/thư viện chạy trên website.

## PBIX cần chủ dự án kiểm tra

1. Source path lưu trong PBIX là đường dẫn máy tác giả; chỉ chỉnh trên bản làm việc khi refresh.
2. Chạy checklist Desktop/Service, đặc biệt grand total SQ4 và interactions SQ2/SQ4. Metadata không thay DAX runtime.
3. File accepted độc lập không được cung cấp; tên lịch sử trong manifest đầu vào đã được thay bằng thông tin nguồn ZIP mới nhất và checksum thực tế.

Xem [kết quả và bằng chứng](../validation/validation_report.md), [tái tạo dữ liệu](reproduction.md), [triển khai](publishing.md). Các bước chưa chạy được ghi riêng. Chưa công bố lên GitHub hoặc Power BI.

## Rà soát lại ZIP mới nhất theo lựa chọn của chủ dự án

ZIP mới chỉ thay PBIX; 32 file khác giữ nguyên so với đầu vào ban đầu. Manifest kế thừa sai checksum PBIX — mức cao đối với tính toàn vẹn phát hành — đã được sửa theo binary thực tế. PBIX mới không bị chỉnh sửa. Model/DAX/M giống bản trước, và đối chiếu lại 10 cột trên 261.801 dòng đều khớp. Report/Layout thay tiêu đề Navigation và bỏ 40 trường query/dataTransforms; cần mở Desktop xác nhận render. Xem [bằng chứng PBIX](../validation/pbix-input-review.md).
