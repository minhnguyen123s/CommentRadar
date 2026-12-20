# Phân tích bất đồng giữa A và B

- Tổng bình luận: 700 | bất đồng: 194 (27.7%)

## Phân bố nhãn từng người

| label   |   A |   B |
|:--------|----:|----:|
| neg     | 223 | 250 |
| neu     | 297 | 195 |
| pos     | 179 | 227 |
| unclear |   1 |  28 |

## Các cặp bất đồng (A → B)

| pair          |   count |
|:--------------|--------:|
| neu → neg     |      68 |
| neu → pos     |      45 |
| neg → neu     |      32 |
| neu → unclear |      26 |
| neg → pos     |      13 |
| pos → neu     |       5 |
| pos → neg     |       4 |
| pos → unclear |       1 |

## Thẻ ghi chú (so sánh trong bất đồng và toàn bộ; tính trên số lần gắn thẻ của cả hai người)

|          |   trong bất đồng |   trên toàn bộ |   tỷ lệ thẻ nằm trong bất đồng |
|:---------|-----------------:|---------------:|-------------------------------:|
| chu_de   |               18 |             75 |                           0.24 |
| emoji    |               65 |            248 |                           0.26 |
| mixed    |                6 |             22 |                           0.27 |
| sarcasm  |               19 |             61 |                           0.31 |
| spam     |                0 |              3 |                           0    |
| teencode |               45 |            191 |                           0.24 |
| toxic    |                1 |             60 |                           0.02 |

## Ví dụ cho các cặp lớn nhất (tối đa 8 câu mỗi cặp)

### neu → neg (68 câu)

- "Luật đời!!!"  (A: - | B: chu_de)
- "40tr thì may ra 😂"  (A: emoji | B: emoji)
- "Coc coc khôn lõi"  (A: - | B: -)
- "ôg trời có mắt thôi"  (A: - | B: chu_de)
- "Tiền nhân có câu: Ếch chết tại miệng là đâu có sai."  (A: - | B: -)
- "tóm lại vẫn phải lên chrome tải cốc cốc về, sau đó install cốc cốc, dùng đc 1 thời gian thì install cốc cốc =))"  (A: - | B: emoji teencode)
- "Chèo cao phải té đau"  (A: - | B: chu_de)
- "Tải source ở coccoc dễ dính av01, flv không dùng trong pr được"  (A: - | B: -)

### neu → pos (45 câu)

- "tới khi cầm con Duo thì Duyluan sẽ thấy nó nặng và rất nặng nhưng dầm tay."  (A: - | B: mixed)
- "Bn ra video làm chậm thôi ạ mình ko theo kịp"  (A: - | B: teencode)
- "tôi đang xem video này bằng cốc cốc đây"  (A: - | B: -)
- "Xét 1 khía cạnh nào đó thì cũng hợp lý , kiểu như hàng thải của nc khác thì mình sẽ ko dùng .😂"  (A: - | B: emoji teencode)
- "Họ mở cửa hàng chỉ để tạo hình ảnh, xây dựng thương hiệu, chứ họ bán là sản phẩm đóng gói, rang xay. Đó mới là chiến lược của Trung Nguyên."  (A: - | B: -)
- "theo mình thấy đặc biệt còn có tên là "trung nguyên" khiến trung quốc dễ có thiện cảm hơn nữa.(ý kiến cá nhân)"  (A: - | B: -)
- "❤😂🎉hiii"  (A: emoji | B: emoji)
- "anh dậy lúc 3h sáng luôn à anh :v sao mà sớm quá vậy ạ"  (A: - | B: emoji)

### neg → neu (32 câu)

- "đi cướp các nc khác giờ hack cơ nó lấy tiền như kiểu lấy tiền của ng giàu chia cho người nghèo😅"  (A: sarcasm | B: emoji teencode)
- "HDPE là đi luônn😂"  (A: - | B: emoji)
- "VÀ kingdom mãi không có phần mới :v"  (A: emoji | B: emoji)
- "thuyết âm mưu chín fủ đang đánh lạc hướng"  (A: teencode | B: -)
- "Qua Mỹ đi TN ơi. Bên đây uống cafe như nước đường :))"  (A: - | B: emoji)
- "ơ Pixel :(("  (A: emoji | B: emoji)
- "Kingdom ko có phần mới. Chờ 6-7 năm rôig"  (A: - | B: teencode)
- "đầu cơ iPhone cũng rủi ro lắm, vón bỏ ra thì nhiều mà lãi thì ít!"  (A: - | B: -)

> Dùng để: (1) mô tả giới hạn gán nhãn ở Chương 3; (2) kiểm tra xem bất đồng tập trung ở quy tắc nào của rubric (ví dụ ngưỡng của lớp neu); (3) phân tích lỗi mô hình theo nhóm ở Chương 4.
