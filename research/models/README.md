# Mô hình của thí nghiệm

- `ml/` lưu các bộ phân loại XGBoost và Random Forest cùng bảng xếp hạng.
- `dl/` lưu checkpoint FT-Transformer, metadata và bảng so sánh với MLP.
- `clustering/` lưu các bộ scaler, PCA và K-means. Registry `multi_view_clustering_models.csv` xác định bốn bộ đang dùng trong demo.

Chạy `python -m research.scripts.export_inference_artifacts` từ root để tạo gói phục vụ API ở `backend/artifacts/`. Các file joblib là đầu ra của quy trình huấn luyện trong project.
