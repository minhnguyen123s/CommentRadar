# Báo cáo độ đồng thuận (Cohen's kappa)

- Tổng số bình luận được gán: **700** (lô chính A/B: 700/700; lô bổ sung A/B: 0/0)
- Số bình luận cả hai đều gán 3 lớp (cơ sở kappa 3 lớp): **672**

## Chỉ số chính (nghiệm thu)

- **Kappa 3 lớp: 0.629** (khoảng tin cậy bootstrap 95%: 0.579 – 0.678); độ đồng thuận thô: 75.1%
- Ngưỡng nghiệm thu 0.6 (áp dụng cho kappa 3 lớp): **ĐẠT**

## Chỉ số bổ sung

- **Kappa 4 lớp** (unclear là lớp thứ 4): **0.595** (khoảng tin cậy 95%: 0.547 – 0.642); độ đồng thuận thô: 72.3%
- Tỷ lệ unclear: A 0.1% | B 4.0% | ít nhất một người 4.0% | cả hai 0.1%
- Số bình luận bất đồng (4 nhãn): 194 (27.7%). 194 bất đồng ghi vào disagreements_for_adjudicator.csv.

## Ma trận nhầm lẫn 3 lớp (A theo hàng, B theo cột)

|       |   B:pos |   B:neg |   B:neu |
|:------|--------:|--------:|--------:|
| A:pos |     169 |       4 |       5 |
| A:neg |      13 |     178 |      32 |
| A:neu |      45 |      68 |     158 |

## Ma trận nhầm lẫn 4 lớp

|           |   B:pos |   B:neg |   B:neu |   B:unclear |
|:----------|--------:|--------:|--------:|------------:|
| A:pos     |     169 |       4 |       5 |           1 |
| A:neg     |      13 |     178 |      32 |           0 |
| A:neu     |      45 |      68 |     158 |          26 |
| A:unclear |       0 |       0 |       0 |           1 |

> Ghi kết quả này + quy trình vào Chương 3. Không đổi định nghĩa nhãn/ngưỡng sau khi đã xem kết quả.
