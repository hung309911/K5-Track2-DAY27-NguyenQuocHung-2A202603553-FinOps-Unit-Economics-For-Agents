# Bài làm Ngày 27 · FinOps cho AI agent

**Họ tên** Nguyễn Quốc Hưng

**Mã sinh viên** 2A202603553

**Kết luận.** Trong bốn phương án của bài 7, chỉ cascade Haiku → Sonnet ở ngưỡng 0,6 vượt qua cả năm kiểm tra. Nếu mỗi lần chuyển cho nhân viên tốn 1,50 USD như ở bài 3, gọi thẳng Sonnet lại có chi phí thấp nhất trên mỗi ticket được giải quyết.

## Bài 1 · Unit economics

1. Một lần gọi Haiku (B) tốn 0,0005 USD, bằng **1/20** Sonnet (A). Nhưng mỗi ticket do agent giải quyết ở B đắt gấp **3,93 lần** A. Riêng 30 lần chuyển cho nhân viên đã tốn 45 USD, chiếm 99,1% tổng chi phí của B.

   | Cấu hình · 100 ticket | Model (USD) | Công cụ (USD) | Nhân viên (USD) | Tổng (USD) | Agent giải quyết | USD/ticket giải quyết |
   |---|---:|---:|---:|---:|---:|---:|
   | A · Sonnet, 3 lần gọi/ticket | 3,00 | 0,20 | 12,00 | 15,20 | 92 | 0,1652 |
   | B · Haiku, 4 lần gọi/ticket | 0,20 | 0,20 | 45,00 | 45,40 | 70 | 0,6486 |

2. Gọi `h` là phí chuyển một ticket cho nhân viên, tính bằng USD. Giải `(3,20 + 8h) / 92 = (0,40 + 30h) / 70` được **h ≈ 0,08509 USD**. Dưới mức này B rẻ hơn, trên mức này A rẻ hơn.
3. Một lần thử lại làm tăng số request nhưng chưa chắc giải quyết thêm ticket. B gọi 400 lần mà chỉ giải quyết 70 ticket, A gọi 300 lần và giải quyết 92. Vì thế cần tính cả phí gọi lại, công cụ và xử lý thủ công của mọi ticket rồi chia cho số ticket agent giải quyết được.

[Kết quả chạy bài 1](cost_ledger.txt)

## Bài 2 · Visibility & attribution

1. Trong 10 log prod ngày 01/12/2026, **acme** đứng đầu với 0,1320 USD (40,8%). Chưa đủ dữ liệu để kết luận cho cả tháng. Khoản thiếu tenant 0,0270 USD (8,3%) lớn hơn cách biệt 0,0160 USD giữa hai vị trí đầu. Nếu toàn bộ khoản này thuộc lawfirm, lawfirm sẽ dẫn đầu với 0,1430 USD.
2. Gateway lấy `user_id` từ phiên xác thực hoặc danh tính dịch vụ đã đăng ký, `feature` từ tuyến API và `model` từ quyết định định tuyến cuối cùng. Tự bổ sung trước khi kiểm tra và chỉ từ chối cuộc gọi còn thiếu thông tin sau bước này. Hai log req-007 và req-008 thiếu tag bắt buộc, tương ứng 0,01875/0,32375 = **5,8%** chi phí prod. Riêng req-012 thiếu tenant nhưng đủ ba tag bắt buộc.
3. Bắt đầu bằng **showback** để các nhóm đối soát chi phí chưa phân bổ. Rủi ro là các nhóm ít động lực giảm chi khi chưa bị tính tiền. Có thể đặt ngân sách theo tenant và gửi cảnh báo cho người phụ trách trước khi áp dụng chargeback.

[Báo cáo theo tenant và tính năng](showback.md)

## Bài 3 · Routing và Pareto

1. Với 1.000 ticket, seed 42 và yêu cầu giải quyết ít nhất 90%, ngưỡng **0,6** chuyển 174 ticket lên Sonnet và giải quyết 905 ticket. Chi phí là 0,0019943 USD/ticket, tiết kiệm **75,64%** so với 0,0081862 USD khi gọi thẳng Sonnet. Ngưỡng 0,5 chỉ đạt 87,4%.
2. Khi phí nhân viên là 1,50 USD, ngưỡng tốt nhất trong 11 ngưỡng chuyển từ **0,6 lên 1,0**. Số ticket cần nhân viên giảm từ 95 xuống 17, tiết kiệm 117 USD tiền xử lý thủ công. Chi phí mỗi ticket giải quyết giảm từ 0,15945 xuống 0,03454 USD. Nếu được bỏ qua Haiku, gọi thẳng Sonnet còn rẻ hơn, ở mức 0,03413 USD.
3. Khi chưa tính phí nhân viên, chỉ ngưỡng **1,0** đắt hơn Sonnet trực tiếp trên lưới đã quét. Mọi ticket đều gọi cả hai model, cùng giải quyết 983 ticket nhưng tốn thêm 0,40235 USD cho Haiku (tăng 5%). Với phí 1,50 USD, cả 11 ngưỡng đều đắt hơn baseline có tính cùng mức phí.
4. Trước khi triển khai, cần dùng tập ticket thật có nhãn, tách theo thời gian và kiểm tra riêng từng nhóm nghiệp vụ. Đo độ tin cậy của điểm confidence, chi phí xử lý thủ công, tỷ lệ mở lại ticket và p95 độ trễ. Chỉ nên thử trên ít lưu lượng khi kết quả ổn định, có ngưỡng quay lại cấu hình cũ.

![Chi phí và tỷ lệ giải quyết theo ngưỡng cascade](pareto.png)

[Bảng quét ngưỡng](pareto.csv) · [Kịch bản phí nhân viên 1,50 USD](pareto_human_1_50.csv) · [Kết quả chạy](cascade.txt)

## Bài 4 · Prompt caching

1. Với Sonnet, điểm hòa vốn là `(hệ số ghi − 1) / (hệ số ghi − hệ số đọc)`, bằng **20,83%** cho TTL 5 phút và **51,28%** cho TTL 1 giờ. Chọn 1 giờ khi nhiều lần dùng lại diễn ra sau 5 phút và phần đọc thêm bù được phí ghi cao hơn. Ví dụ, nếu TTL 5 phút đạt 80% hit, TTL 1 giờ phải vượt **87,69%** để rẻ hơn.
2. Khóa cache chứa toàn bộ phần trước điểm ngắt. Đưa mã đơn lên đầu khiến mỗi mã mới tạo khóa mới và phải ghi lại cả chính sách với giá 1,25 lần ở TTL 5 phút. Trong mô phỏng, chỉ A1 và B2 lặp lại nên có 2/10 hit, so với 9/10 khi đặt 8.000 token cố định trước.
3. Với hit rate 80%, chi phí giảm từ 0,02140 xuống 0,01004 USD/request, tương ứng 64.200 xuống 30.120 USD/tháng ở 100.000 request/ngày trong 30 ngày. Riêng 500 token đầu ra tốn 0,005 USD, chiếm **49,8%**. Có thể rút gọn câu trả lời, giới hạn độ dài theo loại yêu cầu rồi kiểm tra lại tỷ lệ giải quyết.
4. **Đo trên llama.cpp** bản 12977, Qwen3-0.6B Q4_K_M, CPU, một slot, cùng 10 mã đơn, không tính lượt khởi động. Một hit cần tái sử dụng ít nhất 368 token của phần cố định. TTFT đo từ khi gửi request tới phần nội dung đầu tiên trả về.

   | Vị trí phần cố định | Hit | Token dùng lại trung vị | TTFT trung vị |
   |---|---:|---:|---:|
   | Trước mã đơn | 9/10 | 371 | 72,39 ms |
   | Sau mã đơn | 0/10 | 3 | 1.191,82 ms |

   Với một slot và bộ nhớ đệm bổ sung đã tắt, lượt sau chỉ tận dụng được prefix của lượt ngay trước. A1 và B2 lặp lại cách quãng nên không tạo hit như mô phỏng lưu mọi khóa. Đây là phép đo cục bộ với prompt ngắn hơn ví dụ tính giá.

[Mô phỏng](prompt_cache.txt) · [Số đo từng lượt](llama_prefix.csv) · [Mã thí nghiệm](ex04_prompt_caching/benchmark_llama.py)

## Bài 5 · Semantic-cache trap

1. Ở ngưỡng 0,85, có 8 hit trên 16 cặp, trong đó 7 hit sai. **Tỷ lệ sai trong số hit là 87,5%**. Ví dụ, câu hỏi về đơn #48291 có thể nhận trạng thái của đơn #48213 và làm lộ thông tin khách khác. Kiểm tra thực thể giữ lại 1 hit đúng và chặn cả 7 hit sai.
2. Ở 0,95, cả 16 cặp đều trượt, kể cả 8 cặp cùng đáp án. Tỷ lệ sai hiển thị 0% vì số hit bằng 0. Khi đó cache cũng không tiết kiệm được lần gọi nào.
3. So sánh tập từ chứa chữ số bỏ qua phủ định, ngày viết bằng chữ, vai trò của từng mã và thay đổi trạng thái theo thời gian. Hai câu “đã hoàn tiền” và “chưa hoàn tiền” có thể cùng mã đơn. Cần tách cache theo quyền truy cập và truy vấn lại nguồn dữ liệu khi trạng thái có thể thay đổi.
4. Embedding ngữ nghĩa có thể đưa thêm câu cùng nghĩa qua ngưỡng, làm giảm tỷ lệ hit sai dù số lần trả nhầm vẫn cao. Nếu mô hình ít phân biệt mã đơn, số hit sai còn có thể tăng. Cần so cả số hit sai và số hit đúng trên cùng tập nhãn trước và sau khi kiểm tra thực thể. Các số trên dùng trigram offline, chưa đo Gemini vì không có API key.

[Điểm từng cặp và kết quả quét ngưỡng](semantic_cache.txt)

## Bài 6 · Log sampling

1. Từ 50.000 log còn 8.538, **giảm 5,86 lần** (82,92%), giữ đủ 98/98 ERROR. Có 567/5.000 trace phải giữ trọn vẹn, riêng nhóm này đã có 5.670 log, vượt mức 5.000 để đạt giảm 10 lần. Các trace thường đóng góp thêm 2.688 INFO và 180 DEBUG. Với 1 triệu log/ngày, 4 KB/log, chi phí giảm từ 2,10 xuống khoảng 0,36 USD/ngày.
2. Cùng `bucket(trace_id)` giữ các bước liên quan với nhau. Dưới 1% giữ cả INFO và DEBUG, từ 1% đến dưới 10% giữ toàn bộ INFO. Lấy mẫu độc lập từng dòng dễ giữ được kết quả nhưng mất bước gọi công cụ dẫn đến kết quả đó.
3. Lúc bắt đầu request chưa biết tổng thời gian và chi phí sau các lần thử lại. Head sampling có thể bỏ hẳn trace cuối cùng chạy quá 10 giây hoặc tốn hơn 1 USD dù không có lỗi. Tail sampling quyết định sau khi biết hai đại lượng này.
4. Giữ nguyên nhóm bắt buộc. Với trace thường có 6 INFO và 4 DEBUG, có thể tăng tỷ lệ DEBUG từ 1% lên 4% và giảm INFO từ 10% xuống 8% trong thời gian điều tra. Kỳ vọng vẫn là `6 × 0,08 + 4 × 0,04 = 0,64` log/trace nhưng số trace có đủ cả hai mức tăng gấp 4. Theo dõi cả dung lượng thực tế và số event để giới hạn ngân sách.

[Kết quả lấy mẫu](sampling.txt)

## Bài 7 · Cut-validation gate

Bài 7 dùng baseline riêng trong JSON với eval 0,920 và chi phí 0,00819 USD/ticket. Điều kiện gồm eval tối thiểu 0,900, mức giảm tối đa 0,020, p95 latency ≤ 4.000 ms, p95 TTFT ≤ 800 ms và chi phí phải giảm.

| Phương án | USD/ticket | So với gốc | Eval | p95 latency (ms) | p95 TTFT (ms) | Kết quả |
|---|---:|---:|---:|---:|---:|---|
| Cascade 0,6 | 0,00199 | −75,70% | 0,905 | 3.900 | 700 | **PASS** |
| Chỉ Haiku | 0,00049 | −94,02% | 0,818 | 1.900 | 300 | FAIL · chất lượng |
| Scale-to-zero | 0,00680 | −16,97% | 0,920 | 9.400 | 8.900 | FAIL · cả hai chỉ số độ trễ |
| Mã đơn đứng đầu | 0,00910 | +11,11% | 0,920 | 3.350 | 560 | FAIL · chi phí tăng |

1. **Chỉ Haiku** rẻ nhất. Eval 0,818 thấp hơn 0,900 và giảm 0,102 so với baseline, vượt giới hạn 0,020. Vì vậy cả `eval_below_min` và `eval_regression` đều xuất hiện.
2. Ban đêm có thể tắt máy chủ khi không có tải, chuyển yêu cầu đầu tiên sang API dự phòng đã đạt SLO trong lúc khởi động máy chủ. Chỉ chuyển lại khi model đã sẵn sàng. Đo lại cả hai p95 và cộng phí API dự phòng để xác nhận còn tiết kiệm.
3. Đặt mã đơn lên đầu làm chi phí tăng 11,11% dù chất lượng giữ nguyên. Nếu cho phép chi phí bằng hoặc cao hơn mức gốc, nhóm phải chịu thêm rủi ro triển khai mà không đạt mục tiêu tiết kiệm. Vì thế `no_savings` cũng chặn trường hợp bằng giá.
4. Chạy gate trong CI trước khi hợp nhất thay đổi router, cache hoặc hạ tầng, rồi chạy lại trên dữ liệu canary trước khi tăng lưu lượng. Mã thoát 1 chặn triển khai. Ngoại lệ khẩn cấp cần người phụ trách dịch vụ và SRE cùng duyệt, ghi rõ lý do, thời hạn và cách quay lui.

[Kết quả CLI và mã thoát của cả bốn phương án](gate_results.txt)
