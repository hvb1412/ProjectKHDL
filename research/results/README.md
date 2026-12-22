# Kết quả thí nghiệm

## Phân loại theo nhãn dữ liệu

Cấu hình được chọn bằng accuracy trên validation. Tập test có 555 hồ sơ gồm 463 hồ sơ nhãn 0 và 92 hồ sơ nhãn 1.

| Mô hình | Cấu hình | Đúng trên test | Accuracy | Đúng ở nhãn 1 |
| --- | --- | ---: | ---: | ---: |
| Mốc dự đoán lớp đa số | Luôn dự đoán nhãn 0 | 463/555 | 83,42% | 0/92 |
| Cây quyết định | Entropy, độ sâu tối đa 8 | 505/555 | 90,99% | 84/92 |
| Rừng ngẫu nhiên | 25 cây | 495/555 | 89,19% | 63/92 |
| k-NN | 9 hàng xóm, khoảng cách Euclid | 497/555 | 89,55% | 66/92 |
| XGBoost Baseline | 50 cây, độ sâu tối đa 3, tốc độ học 0,05 | 500/555 | 90,09% | 75/92 |

Xem [bảng thử cấu hình trên validation](metrics/ml_validation_metrics.csv), [accuracy trên test](metrics/final_test_metrics.csv), [số dự đoán đúng theo lớp](metrics/test_results_by_class.csv), [kết quả theo từng nguồn dữ liệu](metrics/test_results_by_source.csv) và [biểu đồ so sánh](../figures/models/model_comparison_accuracy.png).

Slide Bài 7 minh họa ID3 và điểm chia cho biến liên tục. Đồ án dùng cây nhị phân của scikit-learn với tiêu chí entropy. Với Rừng ngẫu nhiên, mỗi cây học từ mẫu bootstrap và xét một tập con thuộc tính ở mỗi nút.

k-NN dùng khoảng cách Euclid trên cùng các đặc trưng đã biến đổi, với số hàng xóm thử lần lượt là 3, 5 và 9. XGBoost Baseline xây cây theo từng bước và giữ nguyên tỷ lệ lớp gốc. Hai cấu hình 50 và 150 cây cùng đạt 92,25% trên validation, nên nhóm chọn cấu hình 50 cây.

Trên tập test này, Cây quyết định có accuracy cao nhất và dự đoán đúng nhiều hồ sơ nhãn 1 nhất trong bốn mô hình. Bảng theo lớp giúp đọc kết quả cùng với accuracy tổng thể.

## Phân cụm hành vi

Chọn trước ba cụm để thực hành K-means trên bốn biến gồm giờ dùng mạng xã hội, giờ nhìn màn hình trước ngủ, giờ ngủ và hoạt động thể chất. Scaler, tâm cụm và phép chiếu PCA được học trên train. K-means gán cụm trong không gian bốn biến chuẩn hóa. PCA tạo tọa độ để vẽ biểu đồ.

- Cụm 1 có 1.135 hồ sơ, trung bình dùng mạng xã hội khoảng 5,90 giờ/ngày và ngủ 5,93 giờ.
- Cụm 2 có 1.431 hồ sơ, trung bình dùng mạng xã hội khoảng 2,73 giờ/ngày và ngủ 7,28 giờ.
- Cụm 3 có 1.134 hồ sơ, trung bình nhìn màn hình trước khi ngủ khoảng 2,43 giờ, cao nhất trong ba cụm của bộ dữ liệu.

Xem [bảng trung bình từng cụm](clustering/cluster_profiles.csv), [bảng gán cụm](clustering/cluster_assignments.csv) và [biểu đồ PCA](../figures/clustering/clusters_pca_scatter.png).

## Diễn giải dữ liệu

Hai nguồn dùng hai trường nhãn khác nhau. Nguồn đầu chứa 31/1.200 hồ sơ nhãn 1. Nguồn thứ hai có 584/2.500 hồ sơ nhãn 1 sau khi quy đổi mức `high`. Tập test lấy các hồ sơ từ cả hai nguồn sau khi ghép.

Với nguồn đầu, Cây quyết định và mốc dự đoán lớp đa số đều đúng 175/180 mẫu test. Cây quyết định nhận đúng cả 5 mẫu nhãn 1 của nguồn này, còn mốc lớp đa số nhận đúng 0/5 mẫu nhãn 1. Với nguồn thứ hai, Cây quyết định đúng 330/375 mẫu, so với 288/375 của mốc lớp đa số. Vì tập test của nguồn đầu chỉ có 5 mẫu nhãn 1, cần nêu cả số mẫu khi đọc kết quả theo lớp.

Mô hình phân loại dùng 11 trường đầu vào, trong đó có điểm stress và lo âu. Accuracy mô tả kết quả trên tập test của dữ liệu ghép. Khi trình bày các biểu đồ tương quan, diễn giải chúng là mối liên hệ quan sát trong dữ liệu.

Các bảng khám phá gồm [tương quan Pearson với stress](analysis/sm_stress_correlations.csv), [stress theo nền tảng](analysis/stress_by_platform.csv) và [stress theo nhóm giờ dùng mạng xã hội](analysis/stress_by_sm_usage_band.csv).
