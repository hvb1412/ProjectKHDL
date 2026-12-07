# Dữ liệu đầu vào

- `Teen_Mental_Health_Dataset.csv` có 1.200 dòng và nhãn `depression_label`.
- `Teen_Mental_Health_Dataset_2.csv` có 2.500 dòng và nhãn `depression_risk`.

Chạy `python research/scripts/prepare_depression_dataset.py` từ thư mục project để ghép hai nguồn. Script ánh xạ rủi ro `low` và `medium` thành lớp 0, `high` thành lớp 1, rồi ghi `research/data/processed/dataset_merged.csv`.
