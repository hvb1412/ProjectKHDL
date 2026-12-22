# Dữ liệu đã xử lý

- `dataset_merged.csv` chứa 3.700 dòng từ hai nguồn sau khi thống nhất các trường và nhãn.
- `preprocessing.json` lưu tham số mã hóa và chuẩn hóa. Giá trị điền thiếu, phân vị giờ sử dụng mạng xã hội, trung bình và độ lệch chuẩn đều được tính từ train.
- `preprocessed_data.csv` lưu 18 đặc trưng và nhãn theo thứ tự của dữ liệu ghép.
- `train_data.csv`, `validation_data.csv` và `test_data.csv` lưu lần lượt 2.590, 555 và 555 dòng. Cột `row_id` tham chiếu chỉ số dòng của CSV ghép để kiểm tra phân chia và khôi phục nguồn.

[eda_preprocessing.py](../../scripts/eda_preprocessing.py) tạo các tập dữ liệu cho [ml_models.py](../../scripts/ml_models.py) và [clustering.py](../../scripts/clustering.py). Tập validation dùng để chọn cấu hình phân loại. Tập test dùng để đánh giá cuối cùng.
