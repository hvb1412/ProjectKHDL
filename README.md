# ProjectKHDL

Đồ án **Nhập môn Khoa học Dữ liệu** phân tích thói quen sử dụng mạng xã hội của thanh thiếu niên từ 3.700 hồ sơ. Demo web dùng cùng một hồ sơ đầu vào cho hai chức năng.

- **Phân loại nhãn trầm cảm trong bộ dữ liệu** bằng Cây quyết định, Rừng ngẫu nhiên, k-NN hoặc XGBoost Baseline. Giao diện hiển thị xác suất của hai nhãn và nhãn dự đoán. Kết quả phục vụ học tập, không dùng để chẩn đoán.
- **Phân cụm hành vi** bằng K-means trên bốn biến gồm giờ dùng mạng xã hội, giờ nhìn màn hình trước khi ngủ, giờ ngủ và hoạt động thể chất. K-means gán hồ sơ vào một trong ba cụm. PCA đưa dữ liệu xuống hai chiều để vẽ biểu đồ.

## Chạy demo trên Windows

Backend đã được kiểm tra với **Python 3.14**. Frontend yêu cầu **Node.js 22.12 trở lên**. Mở hai cửa sổ PowerShell ở thư mục gốc chứa file README này.

### Backend

Cài đặt lần đầu.

```powershell
python -m venv backend/.venv
.\backend\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
```

Khởi động backend và giữ terminal mở.

```powershell
.\backend\.venv\Scripts\python.exe -m uvicorn backend.src.main:app --host 127.0.0.1 --port 8000
```

FastAPI nạp gói mô hình đã huấn luyện từ `backend/artifacts/`. Kiểm tra API ở [Swagger UI](http://127.0.0.1:8000/docs). Nếu nhận `WinError 10048`, cổng 8000 đang được sử dụng. Kiểm tra Swagger để biết backend của project đã chạy hay chưa.

Nếu terminal đang ở trong `backend/`, dùng đường dẫn môi trường và thư mục ứng dụng tương ứng.

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.src.main:app --app-dir .. --host 127.0.0.1 --port 8000
```

### Frontend

Dùng terminal thứ hai. `npm.cmd ci` cài các phiên bản thư viện đã chốt trong lockfile.

```powershell
Set-Location frontend
npm.cmd ci
npm.cmd run dev
```

Mở [trang demo](http://localhost:5173/). Nhập hồ sơ rồi chọn một mô hình và bấm **Dự đoán**, hoặc mở tab **Phân cụm hành vi** để gán cụm. Nút **Chạy cả hai phân tích** dùng hồ sơ hiện tại cho cả hai chức năng.

Nếu cần đổi địa chỉ API, sao chép [frontend/.env.example](frontend/.env.example) thành `frontend/.env` rồi chỉnh `VITE_API_BASE_URL`. Nếu chạy frontend ở một origin khác, đặt `CORS_ORIGINS` trong `backend/.env` theo [mẫu backend](backend/.env.example). Origin gồm giao thức, tên máy và cổng.

## Dữ liệu và phương pháp

Hai CSV gốc dùng chung 11 trường đầu vào. Nguồn thứ nhất đã có nhãn 0/1. Nguồn thứ hai có mức rủi ro `low`, `medium`, `high`. Khi ghép, project quy đổi `low` và `medium` thành 0, `high` thành 1. [Mô tả dữ liệu gốc](research/data/raw/README.md)

- **Chuẩn bị dữ liệu.** Chia train, validation và test theo tỷ lệ 70/15/15, giữ tỷ lệ nhãn gần nhau giữa các tập. Mã hóa các cột phân loại, tạo đặc trưng và chuẩn hóa Z-score để thu được 18 đầu vào cho phần phân loại. Các tham số tiền xử lý được tính từ train.
- **Khám phá dữ liệu.** Dùng thống kê mô tả, histogram, boxplot, scatter plot và tương quan Pearson để quan sát phân phối và mối liên hệ giữa các biến.
- **Phân loại.** Dùng train để huấn luyện, validation để chọn cấu hình theo accuracy và test để đánh giá cấu hình đã chọn. Cây quyết định dùng entropy, Rừng ngẫu nhiên tổng hợp nhiều cây. k-NN và XGBoost là hai mô hình so sánh bổ sung.
- **Phân cụm.** Fit K-means và PCA trên bốn biến hành vi đã chuẩn hóa của train. K-means tìm tâm cụm trong không gian bốn chiều. PCA cung cấp hai tọa độ cho biểu đồ.

### Kết quả phân loại

Tập test có 555 hồ sơ, gồm 92 hồ sơ mang nhãn 1. Accuracy là số hồ sơ dự đoán đúng chia cho tổng số hồ sơ test.

| Mô hình | Accuracy trên test | Hồ sơ nhãn 1 nhận đúng |
| --- | ---: | ---: |
| Mốc luôn dự đoán lớp đa số | 83,42% | 0/92 |
| Cây quyết định | **90,99%** | **84/92** |
| Rừng ngẫu nhiên | 89,19% | 63/92 |
| k-NN | 89,55% | 66/92 |
| XGBoost Baseline | 90,09% | 75/92 |

Xem [kết quả theo nhãn, theo nguồn và mô tả cụm](research/results/README.md) cùng [các biểu đồ](research/figures/README.md).

## Tái lập thí nghiệm

Từ thư mục gốc, dùng môi trường Python đã tạo ở bước cài đặt backend. Các script lần lượt ghép CSV gốc, khám phá và chia dữ liệu, huấn luyện bộ phân loại rồi chạy K-means và PCA. Kết quả được ghi vào `research/data/processed/`, `research/results/` và `research/figures/`.

```powershell
.\backend\.venv\Scripts\python.exe -m pip install -r research/requirements.txt
.\backend\.venv\Scripts\python.exe -X utf8 research/scripts/prepare_depression_dataset.py
.\backend\.venv\Scripts\python.exe -X utf8 -m research.scripts.eda_preprocessing
.\backend\.venv\Scripts\python.exe -X utf8 -m research.scripts.ml_models
.\backend\.venv\Scripts\python.exe -X utf8 -m research.scripts.clustering
```

Để cập nhật gói mô hình cho web, hãy ghép dữ liệu trước, dừng backend rồi chạy lệnh bên dưới. Script huấn luyện lại và xuất các file mô hình, cấu hình tiền xử lý và điểm nền PCA sang `backend/artifacts/`. Khởi động lại backend để nạp gói vừa xuất.

```powershell
.\backend\.venv\Scripts\python.exe -X utf8 -m research.scripts.export_inference_artifacts
```

## Cấu trúc thư mục

| Thư mục | Nội dung |
| --- | --- |
| `backend/src/` | API FastAPI, kiểm tra đầu vào, tiền xử lý và suy luận. |
| `backend/artifacts/` | Gói mô hình và cấu hình mà backend nạp khi khởi động. |
| `backend/tests/` | Kiểm thử API, tiền xử lý và đối chiếu kết quả đã lưu. |
| `frontend/` | Giao diện React, Vite và biểu đồ Plotly. |
| `research/scripts/` | Các script Python ghép dữ liệu, phân tích, huấn luyện và xuất gói mô hình. |
| `research/data/` | Hai CSV nguồn và dữ liệu đã xử lý. |
| `research/results/`, `research/figures/` | Bảng kết quả và hình dùng cho báo cáo. |
| `research/models/` | Bảng cấu hình đã chọn và các bản mô hình được tạo cục bộ khi chạy thí nghiệm. |

## Kiểm thử và build

Chạy kiểm thử backend từ thư mục gốc. Các test dùng gói mô hình, dữ liệu đã xử lý và các bảng kết quả trong project.

```powershell
.\backend\.venv\Scripts\python.exe -m pip install -r backend/requirements-dev.txt
.\backend\.venv\Scripts\python.exe -m unittest discover -s backend/tests -v
```

Chạy kiểm tra và build frontend từ thư mục `frontend/` sau khi cài các gói Node.js.

```powershell
npm.cmd run lint
npm.cmd run build
```
