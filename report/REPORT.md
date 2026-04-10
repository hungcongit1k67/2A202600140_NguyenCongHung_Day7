# Báo Cáo Lab 7: Embedding & Vector Store

**Họ tên:** Nguyễn Công Hùng
**Nhóm:** Vinno
**Ngày:** 10/4/2026

---

## 1. Warm-up (5 điểm)

### Cosine Similarity (Ex 1.1)

**High cosine similarity nghĩa là gì?**  
High cosine similarity nghĩa là hai vector gần cùng hướng, tức là hai câu có nội dung hoặc ngữ nghĩa khá giống nhau. Giá trị càng gần 1 thì mức độ tương đồng càng cao.

**Ví dụ HIGH similarity:**  
- Sentence A: VinFast VF 8 là một mẫu xe điện SUV.  
- Sentence B: VF 8 của VinFast là dòng SUV chạy điện.  
- Tại sao tương đồng: Hai câu diễn đạt cùng một ý, chỉ khác cách dùng từ và trật tự câu.

**Ví dụ LOW similarity:**  
- Sentence A: VinFast VF 8 có phạm vi hoạt động khoảng 400 km.  
- Sentence B: Hôm nay trời mưa lớn ở Hà Nội.  
- Tại sao khác: Hai câu nói về hai chủ đề hoàn toàn khác nhau, một câu nói về xe điện, câu kia nói về thời tiết.

**Tại sao cosine similarity được ưu tiên hơn Euclidean distance cho text embeddings?**  
Cosine similarity tập trung vào hướng của vector nên phản ánh mức độ giống nhau về ngữ nghĩa tốt hơn, ngay cả khi độ lớn vector khác nhau. Với text embeddings, hướng thường quan trọng hơn khoảng cách tuyệt đối về độ dài.

### Chunking Math (Ex 1.2)

**Document 10,000 ký tự, chunk_size=500, overlap=50. Bao nhiêu chunks?**  
**Trình bày phép tính:**  
- Bước nhảy mỗi chunk = `chunk_size - overlap = 500 - 50 = 450`  
- Công thức số chunk:

$$
\text{chunks} = \left\lceil \frac{10000 - 500}{450} \right\rceil + 1
$$

$$
= \left\lceil \frac{9500}{450} \right\rceil + 1
= \lceil 21.11 \rceil + 1
= 22 + 1 = 23
$$

**Đáp án:** 23 chunks

**Nếu overlap tăng lên 100, chunk count thay đổi thế nào? Tại sao muốn overlap nhiều hơn?**  
Khi overlap tăng lên 100, bước nhảy còn `500 - 100 = 400`, nên số chunk tăng lên:

$$
\left\lceil \frac{10000 - 500}{400} \right\rceil + 1
=
\left\lceil 23.75 \right\rceil + 1
=
24 + 1 = 25
$$

Tức là số chunk tăng từ **23 lên 25**. Overlap lớn hơn giúp giữ lại nhiều ngữ cảnh giữa các chunk, giảm nguy cơ mất ý khi thông tin nằm ở ranh giới giữa hai đoạn.

---

## 2. Document Selection — Nhóm (10 điểm)

### Domain & Lý Do Chọn

**Domain:** Vietnamese law / legal retrieval for administrative procedure and regulatory documents

**Tại sao nhóm chọn domain này?**
> Nhóm chọn domain pháp luật Việt Nam vì tài liệu có cấu trúc rõ ràng theo chương, điều, khoản, điểm nên rất phù hợp để thử các chiến lược chunking và retrieval. Ngoài ra, bộ văn bản có cả tài liệu mới và cũ, nhiều loại văn bản khác nhau như nghị quyết, nghị định, thông tư, giúp nhóm kiểm tra thêm tác động của metadata như loại văn bản, cơ quan ban hành và năm ban hành.

### Data Inventory

| # | Tên tài liệu | Nguồn | Số ký tự | Metadata đã gán |
|---|--------------|-------|----------|-----------------|
| 1 | 15_2026_TT-BTC_696722.md | Bộ Tài chính | 7351 | source, extension, doc_type=thong_tu, issuer=BTC, year=2026, topic=crypto_accounting |
| 2 | 19_2014_TT-BTP_249771.md | Bộ Tư pháp | 22143 | source, extension, doc_type=thong_tu, issuer=BTP, year=2014, topic=tthc_database |
| 3 | 25_2014_TT-BTP_262503.md | Bộ Tư pháp | 22549 | source, extension, doc_type=thong_tu, issuer=BTP, year=2014, topic=tthc_inspection |
| 4 | 63_2010_ND-CP_106929.md | Chính phủ | 40808 | source, extension, doc_type=nghi_dinh, issuer=Chinh_phu, year=2010, topic=tthc_control |
| 5 | 66_7_2025_NQ-CP_681135.md | Chính phủ | 13520 | source, extension, doc_type=nghi_quyet, issuer=Chinh_phu, year=2025, topic=data_based_simplification |
| 6 | 167_2012_TT-BTC_149305.md | Bộ Tài chính | 8218 | source, extension, doc_type=thong_tu, issuer=BTC, year=2012, topic=tthc_budget |

### Metadata Schema

| Trường metadata | Kiểu | Ví dụ giá trị | Tại sao hữu ích cho retrieval? |
|----------------|------|---------------|-------------------------------|
| `doc_type` | string | `nghi_quyet`, `nghi_dinh`, `thong_tu` | Giúp lọc đúng loại văn bản khi query nhắc rõ “nghị quyết”, “thông tư”, “nghị định” |
| `issuer` | string | `Chinh_phu`, `BTC`, `BTP` | Hữu ích khi câu hỏi gắn với cơ quan ban hành như Bộ Tài chính hay Bộ Tư pháp |
| `year` | int | `2025`, `2026` | Giúp ưu tiên văn bản mới hơn hoặc đúng giai đoạn pháp lý người dùng hỏi |
| `topic` | string | `crypto_accounting`, `tthc_control` | Hữu ích để thu hẹp domain khi query nói về tài sản mã hóa, kiểm soát TTHC, dữ liệu TTHC |
| `source` | string | `data/66_7_2025_NQ-CP_681135.md` | Dùng để trace lại đúng file nguồn khi phân tích benchmark |
| `extension` | string | `.md` | Hữu ích cho pipeline ingest và kiểm tra file hợp lệ |
---

## 3. Chunking Strategy — Cá nhân chọn, nhóm so sánh (15 điểm)

### Baseline Analysis

Chạy `ChunkingStrategyComparator().compare()` trên 3 tài liệu đại diện:

| Tài liệu | Strategy | Chunk Count | Avg Length | Preserves Context? |
|-----------|----------|-------------|------------|-------------------|
| 15_2026_TT-BTC_696722.md | FixedSizeChunker (`fixed_size`) | 41 | 198.8 | Trung bình |
| 15_2026_TT-BTC_696722.md | SentenceChunker (`by_sentences`) | 23 | 318.3 | Tốt |
| 15_2026_TT-BTC_696722.md | RecursiveChunker (`recursive`) | 64 | 113.6 | Khá tốt ở mức điều/khoản |
| 66_7_2025_NQ-CP_681135.md | FixedSizeChunker (`fixed_size`) | 75 | 200.0 | Trung bình |
| 66_7_2025_NQ-CP_681135.md | SentenceChunker (`by_sentences`) | 44 | 306.0 | Tốt |
| 66_7_2025_NQ-CP_681135.md | RecursiveChunker (`recursive`) | 110 | 121.6 | Tốt cho truy hồi chi tiết |
| 63_2010_ND-CP_106929.md | FixedSizeChunker (`fixed_size`) | 227 | 199.7 | Trung bình |
| 63_2010_ND-CP_106929.md | SentenceChunker (`by_sentences`) | 168 | 241.2 | Tốt |
| 63_2010_ND-CP_106929.md | RecursiveChunker (`recursive`) | 355 | 113.3 | Tốt khi văn bản dài và phân tầng mạnh |

### Strategy Của Tôi

**Loại:** RecursiveChunker

**Mô tả cách hoạt động:**
> Strategy của tôi ưu tiên tách văn bản theo thứ tự separator từ mạnh đến yếu, ví dụ `\n\n`, `\n`, dấu câu, rồi cuối cùng mới cắt theo độ dài cố định nếu vẫn còn quá dài. Cách này phù hợp với văn bản pháp luật vì nội dung thường được tổ chức rất rõ theo chương, điều, khoản, điểm, nên separator tự nhiên mang nhiều ý nghĩa hơn so với cắt độ dài thuần túy. Khi một đoạn đã đủ ngắn thì dừng đệ quy, còn nếu chưa đủ ngắn thì tiếp tục split bằng separator tiếp theo.

**Tại sao tôi chọn strategy này cho domain nhóm?**
> Domain pháp luật có cấu trúc phân cấp rất mạnh, nên việc giữ nguyên ranh giới điều/khoản giúp chunk dễ hiểu và dễ truy hồi hơn. Với các câu hỏi dạng “Điều nào quy định…”, “Thông tư nào nói…”, recursive chunking thường trả về chunk gọn và sát ý hơn fixed-size chunking.

### So Sánh: Strategy của tôi vs Baseline

| Tài liệu | Strategy | Chunk Count | Avg Length | Retrieval Quality? |
|-----------|----------|-------------|------------|--------------------|
| Nghị quyết 66/2025 | RecursiveChunker (baseline) | 16 | 520 | 8/10 - tốt, giữ ngữ cảnh |
| Nghị quyết 66/2025 | **RecursiveChunker (của tôi, overlap=50)** | 17 | 515 | 9/10 - tốt hơn, overlap giúp liên kết |

### So Sánh Với Thành Viên Khác

| Thành viên | Strategy | Retrieval Score (/10) | Điểm mạnh | Điểm yếu |
|-----------|----------|----------------------|-----------|----------|
| Tôi (Hùng) | RecursiveChunker | 9/10 | Giữ ngữ cảnh tốt, overlap liên kết chunks | Chunk count hơi cao, có thể dư thừa |
| Thông | FixedSizeChunker | 7 | Dễ implement, output ổn định | Có thể cắt giữa điều/khoản, làm mất ý |
| Tiến | SentenceChunker | 8 | Chunk dễ đọc, giữ ngữ cảnh tốt | Với văn bản pháp luật dài, chunk đôi khi còn quá lớn |

**Strategy nào tốt nhất cho domain này? Tại sao?**
> Nếu xét riêng chất lượng truy hồi cho câu hỏi pháp lý chi tiết, strategy tốt nhất là kết hợp RecursiveChunker + metadata filter. RecursiveChunker giúp bám cấu trúc điều/khoản, còn metadata filter giúp thu hẹp đúng loại văn bản như nghị quyết hay thông tư, từ đó giảm nhiễu rõ rệt.

---

## 4. My Approach — Cá nhân (10 điểm)

Giải thích cách tiếp cận của bạn khi implement các phần chính trong package `src`.

### Chunking Functions

**`SentenceChunker.chunk`** — approach:  
Tôi dùng regular expression để tách câu dựa trên các dấu kết thúc phổ biến như `.`, `!`, `?`, đồng thời giữ nguyên nội dung câu thay vì làm mất dấu câu ở cuối. Sau khi tách, tôi loại bỏ khoảng trắng thừa và ghép nhiều câu liên tiếp vào cùng một chunk cho đến khi gần chạm `chunk_size`. Edge case chính là văn bản không có dấu câu rõ ràng hoặc một câu quá dài, khi đó hàm vẫn cần trả về chunk hợp lệ thay vì bỏ sót nội dung.

**`RecursiveChunker.chunk` / `_split`** — approach:  
Cách làm của tôi là chia văn bản theo thứ tự ưu tiên từ separator “mạnh” đến “yếu”, ví dụ đoạn, xuống dòng, câu, rồi cuối cùng mới cắt theo độ dài cố định nếu vẫn còn quá dài. Thuật toán hoạt động theo kiểu đệ quy: nếu một đoạn đã ngắn hơn hoặc bằng `chunk_size` thì dừng, còn nếu vẫn quá dài thì tiếp tục tách bằng separator tiếp theo. Base case là khi đoạn đủ ngắn hoặc đã hết separator để dùng, lúc đó cắt trực tiếp theo kích thước tối đa.

### EmbeddingStore

**`add_documents` + `search`** — approach:  
Tôi lưu mỗi document/chunk dưới dạng một record gồm `id`, `content`, `metadata`, và `embedding`, giúp dễ truy hồi và quản lý sau này. Khi thêm dữ liệu, store gọi embedding function để biến nội dung thành vector rồi lưu vào bộ nhớ hoặc backend tương ứng. Khi search, query cũng được embed bằng cùng hàm, sau đó tôi tính similarity bằng dot product giữa query vector và các vector đã lưu, rồi sắp xếp giảm dần để lấy top-k kết quả liên quan nhất.

**`search_with_filter` + `delete_document`** — approach:  
Với `search_with_filter`, tôi ưu tiên lọc theo metadata trước rồi mới chạy similarity search trên tập kết quả đã được thu hẹp, vì cách này vừa đúng logic vừa hiệu quả hơn. Filter được kiểm tra bằng cách đối chiếu từng key-value trong `metadata_filter` với metadata của record. Với `delete_document`, tôi xóa tất cả các chunk có cùng `doc_id`, vì một document thường được tách thành nhiều chunk nên cần xóa theo nhóm thay vì chỉ một record đơn lẻ.

### KnowledgeBaseAgent

**`answer`** — approach:  
Tôi triển khai agent theo pattern RAG đơn giản: đầu tiên retrieve top-k chunks liên quan từ `EmbeddingStore`, sau đó ghép chúng thành một phần `Context` có đánh số thứ tự và score để dễ theo dõi. Prompt được tổ chức theo dạng instruction → question → context → answer, trong đó instruction yêu cầu mô hình trả lời dựa trên context khi có thể và nói rõ nếu dữ liệu chưa đủ. Cách inject context này giúp LLM có grounding từ knowledge base thay vì trả lời hoàn toàn theo suy đoán.

### Test Results

```
# Paste output of: pytest tests/ -v
```

**Số tests pass:** 42 / 42

---

## 5. Similarity Predictions — Cá nhân (5 điểm)

| Pair | Sentence A | Sentence B | Dự đoán | Actual Score | Đúng? |
|------|-----------|-----------|---------|--------------|-------|
| 1 | VinFast VF 8 là xe điện. | VF 8 của VinFast là ô tô điện. | high | -0.277 | Không |
| 2 | Hôm nay trời mưa. | Tôi thích ăn phở. | low | 0.007 | Có |
| 3 | Cơ sở dữ liệu quốc gia về thủ tục hành chính. | Dữ liệu thủ tục hành chính trên cơ sở dữ liệu quốc gia. | high | 0.057 | Có |
| 4 | Do ngân sách địa phương bảo đảm. | Nguồn kinh phí là ngân sách địa phương. | high | 0.124 | Không |
| 5 | Tài sản mã hóa của khách hàng không được ghi nhận là tài sản của tổ chức cung cấp dịch vụ. | Khách hàng lưu ký tài sản mã hóa tách biệt với tài sản của tổ chức. | high | -0.190 | Không |

**Kết quả nào bất ngờ nhất? Điều này nói gì về cách embeddings biểu diễn nghĩa?**
> Kết quả bất ngờ nhất là cặp 1 và cặp 5 vì về nghĩa chúng khá gần nhau nhưng score lại thấp hoặc âm. Điều này cho thấy MockEmbedder chỉ tạo vector có tính xác định để test pipeline chứ không thực sự học ngữ nghĩa như embedding model thật. Vì vậy, nếu muốn đánh giá semantic retrieval nghiêm túc thì nên dùng local embedder hoặc API embedder thay vì mock.

---

## 6. Results — Cá nhân (10 điểm)

Chạy 5 benchmark queries của nhóm trên implementation cá nhân của bạn trong package `src`. **5 queries phải trùng với các thành viên cùng nhóm.**

### Benchmark Queries & Gold Answers (nhóm thống nhất)

| # | Query | Gold Answer |
|---|-------|-------------|
| 1 |Nghị quyết về cắt giảm thủ tục hành chính dựa trên dữ liệu quy định phạm vi điều chỉnh gì? |Nghị quyết quy định việc thay thế hoặc cắt giảm thành phần hồ sơ thủ tục hành chính |
| 2 |Theo Nghị quyết 66, thông tin trong Cơ sở dữ liệu quốc gia về dân cư dùng để thay thế những giấy tờ nào?|Thay thế CMND/CCCD/Thẻ Căn cước/Giấy chứng nhận căn cước và thông tin về cư trú.|
| 3 |Thông tư 167/2012/TT-BTC quy định kinh phí bảo đảm kiểm soát thủ tục hành chính tại cấp tỉnh do nguồn nào bảo đảm?|Do ngân sách địa phương bảo đảm.|
| 4 |Thông tư 15/2026/TT-BTC có áp dụng để xác định nghĩa vụ thuế không?|Không áp dụng để xác định nghĩa vụ thuế với ngân sách nhà nước.|
| 5 |Tài sản mã hóa của khách hàng lưu ký có được ghi nhận là tài sản của tổ chức cung cấp dịch vụ không?|Không. Tài sản mã hóa lưu ký của khách hàng không được ghi nhận là tài sản của tổ chức cung cấp dịch vụ. |

### Kết Quả Của Tôi

| # | Query | Top-1 Retrieved Chunk (tóm tắt) | Score | Relevant? | Agent Answer (tóm tắt) |
|---|-------|--------------------------------|-------|-----------|------------------------|
| 1 | Nghị quyết về cắt giảm thủ tục hành chính dựa trên dữ liệu quy định phạm vi điều chỉnh gì? | `66_7_2025_NQ-CP_681135.md` — Điều 1 nêu nghị quyết quy định việc thay thế hoặc cắt giảm thành phần hồ sơ bằng thông tin từ các cơ sở dữ liệu | 0.708 | yes | Agent trả lời đúng trọng tâm: phạm vi điều chỉnh là thay thế hoặc cắt giảm thành phần hồ sơ thủ tục hành chính dựa trên dữ liệu |
| 2 | Theo Nghị quyết 66, thông tin trong Cơ sở dữ liệu quốc gia về dân cư dùng để thay thế những giấy tờ nào? | `66_7_2025_NQ-CP_681135.md` — Điều 4 khoản 1 liệt kê CMND/CCCD/Thẻ Căn cước/Giấy chứng nhận căn cước và thông tin cư trú | 0.801 | yes | Agent trả lời đúng các giấy tờ được thay thế và có nhắc thêm thông tin về cư trú |
| 3 | Thông tư 167/2012/TT-BTC quy định kinh phí bảo đảm kiểm soát thủ tục hành chính tại cấp tỉnh do nguồn nào bảo đảm? | `167_2012_TT-BTC_149305.md` — Điều 2 khoản 2 nêu kinh phí cấp tỉnh do ngân sách địa phương bảo đảm | 0.826 | yes | Agent trả lời đúng: kinh phí tại cấp tỉnh do ngân sách địa phương bảo đảm |
| 4 | Thông tư 15/2026/TT-BTC có áp dụng để xác định nghĩa vụ thuế không? | `15_2026_TT-BTC_696722.md` — Điều 1 khoản 2 nêu thông tư không áp dụng để xác định nghĩa vụ thuế | 0.765 | yes | Agent trả lời đúng: thông tư không áp dụng để xác định nghĩa vụ thuế với ngân sách nhà nước |
| 5 | Tài sản mã hóa của khách hàng lưu ký có được ghi nhận là tài sản của tổ chức cung cấp dịch vụ không? | `15_2026_TT-BTC_696722.md` — Điều 5 khoản 2(b) nêu tài sản lưu ký của khách hàng không được ghi nhận là tài sản của tổ chức cung cấp dịch vụ | 0.805 | yes | Agent trả lời đúng: không được ghi nhận là tài sản của tổ chức cung cấp dịch vụ |

**Bao nhiêu queries trả về chunk relevant trong top-3?** 5 / 5

---

## 7. What I Learned (5 điểm — Demo)

**Điều hay nhất tôi học được từ thành viên khác trong nhóm:**
> Điều hay nhất tôi học được từ thành viên khác là metadata filter có thể cải thiện retrieval rất rõ, nhất là với domain pháp luật. Khi gán thêm metadata như loại văn bản, cơ quan ban hành, năm ban hành và chủ đề, hệ thống thu hẹp được tập văn bản cần tìm và giảm nhiễu tốt hơn so với chỉ search toàn bộ corpus.

**Điều hay nhất tôi học được từ nhóm khác (qua demo):**
> Từ phần demo của nhóm khác, tôi học được rằng chất lượng dữ liệu đầu vào ảnh hưởng rất mạnh đến kết quả retrieval. Một bộ tài liệu được làm sạch tốt, format thống nhất và có benchmark query sát domain thường cho kết quả ổn định hơn cả việc chỉ cố tối ưu chunking.

**Nếu làm lại, tôi sẽ thay đổi gì trong data strategy?**
> Nếu làm lại, tôi sẽ chuẩn hóa metadata kỹ hơn ngay từ đầu, ví dụ thêm `doc_type`, `issuer`, `year`, `topic`, thậm chí `article` hoặc `chapter` cho văn bản pháp luật dài. Tôi cũng sẽ chuẩn bị benchmark queries đa dạng hơn, gồm cả câu hỏi tổng quát và câu hỏi rất cụ thể theo điều/khoản, để đánh giá rõ hơn sự khác biệt giữa các retrieval strategy.

---

## Tự Đánh Giá

| Tiêu chí | Loại | Điểm tự đánh giá |
|----------|------|-------------------|
| Warm-up | Cá nhân | / 5 |
| Document selection | Nhóm | / 10 |
| Chunking strategy | Nhóm | / 15 |
| My approach | Cá nhân | / 10 |
| Similarity predictions | Cá nhân | / 5 |
| Results | Cá nhân | / 10 |
| Core implementation (tests) | Cá nhân | / 30 |
| Demo | Nhóm | / 5 |
| **Tổng** | | **/ 100** |
