# Bảng kết quả

Cấu hình 4 mô hình: `underthesea-tc-word`. Tất cả mô hình học máy chỉ huấn luyện trên UIT-VSFC train; bộ YouTube nhãn người chỉ dùng để đánh giá.

## Bảng 1. UIT-VSFC (test)

| Mô hình                          | Accuracy      | F1-macro      |   F1 pos |   F1 neg |   F1 neu |   Số seed |
|:---------------------------------|:--------------|:--------------|---------:|---------:|---------:|----------:|
| Dummy: luôn đoán lớp đa số       | 0.502 ± 0.000 | 0.223 ± 0.000 |    0.669 |    0     |    0     |         3 |
| Dummy: ngẫu nhiên theo tỷ lệ lớp | 0.462 ± 0.006 | 0.343 ± 0.008 |    0.508 |    0.453 |    0.067 |         3 |
| Baseline: từ điển (tự xây)       | 0.496 ± 0.000 | 0.414 ± 0.000 |    0.784 |    0.295 |    0.164 |         1 |
| Baseline: ViSoBERT có sẵn *      | 0.937 ± 0.000 | 0.833 ± 0.000 |    0.953 |    0.953 |    0.592 |         1 |
| Naive Bayes                      | 0.874 ± 0.000 | 0.655 ± 0.000 |    0.903 |    0.891 |    0.17  |         3 |
| SVM tuyến tính                   | 0.887 ± 0.000 | 0.731 ± 0.000 |    0.917 |    0.906 |    0.37  |         3 |
| Logistic Regression              | 0.888 ± 0.000 | 0.738 ± 0.000 |    0.919 |    0.912 |    0.382 |         3 |
| Random Forest                    | 0.845 ± 0.002 | 0.712 ± 0.002 |    0.881 |    0.874 |    0.381 |         3 |

## Bảng 2. YouTube nhãn người (huấn luyện trên UIT-VSFC)

| Mô hình                          | Accuracy      | F1-macro      |   F1 pos |   F1 neg |   F1 neu |   Số seed |
|:---------------------------------|:--------------|:--------------|---------:|---------:|---------:|----------:|
| Dummy: luôn đoán lớp đa số       | 0.287 ± 0.000 | 0.149 ± 0.000 |    0.446 |    0     |    0     |         3 |
| Dummy: ngẫu nhiên theo tỷ lệ lớp | 0.310 ± 0.012 | 0.270 ± 0.012 |    0.344 |    0.394 |    0.073 |         3 |
| Baseline: từ điển (tự xây)       | 0.518 ± 0.000 | 0.490 ± 0.000 |    0.572 |    0.308 |    0.589 |         1 |
| Baseline: ViSoBERT có sẵn *      | 0.515 ± 0.000 | 0.481 ± 0.000 |    0.561 |    0.627 |    0.254 |         1 |
| Naive Bayes                      | 0.400 ± 0.000 | 0.297 ± 0.000 |    0.338 |    0.536 |    0.016 |         3 |
| SVM tuyến tính                   | 0.402 ± 0.000 | 0.312 ± 0.000 |    0.264 |    0.54  |    0.131 |         3 |
| Logistic Regression              | 0.424 ± 0.000 | 0.382 ± 0.000 |    0.351 |    0.523 |    0.272 |         3 |
| Random Forest                    | 0.438 ± 0.011 | 0.398 ± 0.011 |    0.258 |    0.518 |    0.419 |         3 |

## Bảng 3. Độ sụt khi chuyển từ UIT-VSFC sang YouTube (câu hỏi nghiên cứu lệch phân bố)

| Mô hình                          |   F1-macro UIT-VSFC |   F1-macro YouTube |   Δ F1-macro | Δ tương đối   |   Δ accuracy | CI 95% F1-macro YouTube (seed nhỏ nhất)   |
|:---------------------------------|--------------------:|-------------------:|-------------:|:--------------|-------------:|:------------------------------------------|
| Dummy: luôn đoán lớp đa số       |               0.223 |              0.149 |       -0.074 | -33.3%        |       -0.215 | [0.135; 0.162]                            |
| Dummy: ngẫu nhiên theo tỷ lệ lớp |               0.343 |              0.27  |       -0.072 | -21.1%        |       -0.152 | [0.241; 0.301]                            |
| Baseline: từ điển (tự xây)       |               0.414 |              0.49  |        0.076 | +18.3%        |        0.022 | [0.452; 0.525]                            |
| Baseline: ViSoBERT có sẵn *      |               0.833 |              0.481 |       -0.352 | -42.3%        |       -0.421 | [0.445; 0.517]                            |
| Naive Bayes                      |               0.655 |              0.297 |       -0.358 | -54.7%        |       -0.474 | [0.266; 0.324]                            |
| SVM tuyến tính                   |               0.731 |              0.312 |       -0.419 | -57.4%        |       -0.485 | [0.276; 0.348]                            |
| Logistic Regression              |               0.738 |              0.382 |       -0.355 | -48.2%        |       -0.465 | [0.345; 0.420]                            |
| Random Forest                    |               0.712 |              0.398 |       -0.314 | -44.1%        |       -0.407 | [0.348; 0.424]                            |

## Bảng 4. F1 theo lớp trên YouTube nhãn người

Số mẫu theo lớp: pos 197, neg 247, neu 243 (tổng 687).

| Mô hình                          |   F1 pos |   F1 neg |   F1 neu |
|:---------------------------------|---------:|---------:|---------:|
| Dummy: luôn đoán lớp đa số       |    0.446 |    0     |    0     |
| Dummy: ngẫu nhiên theo tỷ lệ lớp |    0.344 |    0.394 |    0.073 |
| Baseline: từ điển (tự xây)       |    0.572 |    0.308 |    0.589 |
| Baseline: ViSoBERT có sẵn *      |    0.561 |    0.627 |    0.254 |
| Naive Bayes                      |    0.338 |    0.536 |    0.016 |
| SVM tuyến tính                   |    0.264 |    0.54  |    0.131 |
| Logistic Regression              |    0.351 |    0.523 |    0.272 |
| Random Forest                    |    0.258 |    0.518 |    0.419 |

## Phụ lục. Ma trận nhầm lẫn trên YouTube nhãn người (hàng: nhãn người, cột: dự đoán; seed nhỏ nhất)

**Dummy: luôn đoán lớp đa số**

|          |   dự đoán:pos |   dự đoán:neg |   dự đoán:neu |
|:---------|--------------:|--------------:|--------------:|
| nhãn:pos |           197 |             0 |             0 |
| nhãn:neg |           247 |             0 |             0 |
| nhãn:neu |           243 |             0 |             0 |

**Dummy: ngẫu nhiên theo tỷ lệ lớp**

|          |   dự đoán:pos |   dự đoán:neg |   dự đoán:neu |
|:---------|--------------:|--------------:|--------------:|
| nhãn:pos |            90 |            95 |            12 |
| nhãn:neg |           127 |           110 |            10 |
| nhãn:neu |           133 |            98 |            12 |

**Baseline: từ điển (tự xây)**

|          |   dự đoán:pos |   dự đoán:neg |   dự đoán:neu |
|:---------|--------------:|--------------:|--------------:|
| nhãn:pos |           131 |             8 |            58 |
| nhãn:neg |            77 |            49 |           121 |
| nhãn:neu |            53 |            14 |           176 |

**Baseline: ViSoBERT có sẵn ***

|          |   dự đoán:pos |   dự đoán:neg |   dự đoán:neu |
|:---------|--------------:|--------------:|--------------:|
| nhãn:pos |           167 |            15 |            15 |
| nhãn:neg |            89 |           148 |            10 |
| nhãn:neu |           142 |            62 |            39 |

**Naive Bayes**

|          |   dự đoán:pos |   dự đoán:neg |   dự đoán:neu |
|:---------|--------------:|--------------:|--------------:|
| nhãn:pos |            47 |           145 |             5 |
| nhãn:neg |            18 |           226 |             3 |
| nhãn:neu |            16 |           225 |             2 |

**SVM tuyến tính**

|          |   dự đoán:pos |   dự đoán:neg |   dự đoán:neu |
|:---------|--------------:|--------------:|--------------:|
| nhãn:pos |            31 |           144 |            22 |
| nhãn:neg |             2 |           225 |            20 |
| nhãn:neu |             5 |           218 |            20 |

**Logistic Regression**

|          |   dự đoán:pos |   dự đoán:neg |   dự đoán:neu |
|:---------|--------------:|--------------:|--------------:|
| nhãn:pos |            46 |           118 |            33 |
| nhãn:neg |            11 |           195 |            41 |
| nhãn:neu |             8 |           185 |            50 |

**Random Forest**

|          |   dự đoán:pos |   dự đoán:neg |   dự đoán:neu |
|:---------|--------------:|--------------:|--------------:|
| nhãn:pos |            31 |           105 |            61 |
| nhãn:neg |            11 |           170 |            66 |
| nhãn:neu |             4 |           148 |            91 |

---
\* ViSoBERT có sẵn (`visobert_offtheshelf`): theo thẻ mô hình, mô hình đã được fine-tune trên nhiều bộ dữ liệu, trong đó có UIT-VSFC. Vì vậy trên Bảng 1 (UIT-VSFC) nó **không phải zero-shot**, và điểm cao phản ánh việc đã học bộ này. Trên Bảng 2 (YouTube nhãn người) mô hình được đánh giá trực tiếp, không fine-tune thêm trên nhãn của đồ án: có thể mô tả là đánh giá zero-shot theo miền đích (không dùng nhãn YouTube) hay cross-domain transfer; không có nghĩa là mô hình chưa từng thấy dữ liệu mạng xã hội khác khi được fine-tune.
Dummy: bộ phân loại không học từ nội dung văn bản; dùng làm đáy so sánh (đặc biệt khi lớp mất cân bằng).
