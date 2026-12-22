# Mô hình đã huấn luyện

- `ml/decision_tree.pkl` lưu Cây quyết định dùng entropy và điểm chia nhị phân của scikit-learn.
- `ml/random_forest.pkl` lưu Rừng ngẫu nhiên.
- `ml/knn.pkl` lưu bộ phân loại k-NN cùng dữ liệu huấn luyện đã biến đổi để tra các hàng xóm gần nhất.
- `ml/xgboost_baseline.pkl` lưu XGBoost huấn luyện theo tỷ lệ nhãn gốc.
- `ml/exported_top_models.csv` ghi cấu hình được chọn theo accuracy trên validation.
- `clustering/kmeans.pkl` lưu scaler, tâm của ba cụm K-means và PCA hai thành phần để vẽ biểu đồ.

Chạy `python -m research.scripts.export_inference_artifacts` bằng môi trường Python của dự án tại thư mục gốc để tạo lại mô hình và gói chạy demo.
