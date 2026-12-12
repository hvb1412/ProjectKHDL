# Dữ liệu đã xử lý

- `dataset_merged.csv` chứa 3.700 dòng từ hai nguồn sau khi thống nhất trường và mã hóa nhãn.
- `preprocessed_data.csv` lưu 18 đặc trưng đã mã hóa, chuẩn hóa và nhãn phân loại.
- `train_data.csv`, `validation_data.csv`, `test_data.csv` lưu các tập theo tỉ lệ 70/15/15.
- `smote_data.csv` lưu tập train sau khi tái cân bằng bằng SMOTE.
- `class_weights.json` lưu trọng số lớp tính từ tập train.

Notebook `01_eda_preprocessing.ipynb` tạo các đầu ra sau tiền xử lý. Các notebook mô hình đọc lại những file này khi chạy thí nghiệm.
