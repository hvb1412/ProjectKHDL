# Dữ liệu đầu vào

- `Teen_Mental_Health_Dataset.csv` có 1.200 dòng và nhãn `depression_label`.
- `Teen_Mental_Health_Dataset_2.csv` có 2.500 dòng và nhãn `depression_risk`.

Chạy `python research/scripts/prepare_depression_dataset.py` từ thư mục project để ghép hai nguồn. Script ánh xạ rủi ro `low` và `medium` thành lớp 0, `high` thành lớp 1, rồi ghi `research/data/processed/dataset_merged.csv`.

Repo hiện ghi nhận tên file và cách quy đổi nhãn. Khi hoàn thiện báo cáo, nhóm cần ghi nguồn phát hành của từng file, thời điểm lấy dữ liệu và điều kiện sử dụng theo tài liệu gốc. Nếu tài liệu gốc có mô tả cách thu thập, tạo dữ liệu hoặc xác định nhãn thì trích dẫn cùng với nguồn.
