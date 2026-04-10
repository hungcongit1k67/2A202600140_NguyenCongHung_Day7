BENCHMARK_CASES = [
    {
        "query": "Nghị quyết về cắt giảm thủ tục hành chính dựa trên dữ liệu quy định phạm vi điều chỉnh gì?",
        "gold_answer": (
            "Nghị quyết quy định việc thay thế hoặc cắt giảm thành phần hồ sơ thủ tục hành chính "
            "bằng khai thác/sử dụng thông tin từ cơ sở dữ liệu quốc gia và cơ sở dữ liệu chuyên ngành."
        ),
        "expected_source_doc_id": "66_7_2025_NQ-CP_681135",
        "metadata_filter": None,
    },
    {
        "query": "Theo Nghị quyết 66, thông tin trong Cơ sở dữ liệu quốc gia về dân cư dùng để thay thế những giấy tờ nào?",
        "gold_answer": (
            "Thay thế CMND/CCCD/Thẻ Căn cước/Giấy chứng nhận căn cước và thông tin về cư trú."
        ),
        "expected_source_doc_id": "66_7_2025_NQ-CP_681135",
        "metadata_filter": {"source_doc_id": "66_7_2025_NQ-CP_681135"},
    },
    {
        "query": "Thông tư 167/2012/TT-BTC quy định kinh phí bảo đảm kiểm soát thủ tục hành chính tại cấp tỉnh do nguồn nào bảo đảm?",
        "gold_answer": "Do ngân sách địa phương bảo đảm.",
        "expected_source_doc_id": "167_2012_TT-BTC_149305",
        "metadata_filter": {"source_doc_id": "167_2012_TT-BTC_149305"},
    },
    {
        "query": "Thông tư 15/2026/TT-BTC có áp dụng để xác định nghĩa vụ thuế không?",
        "gold_answer": "Không áp dụng để xác định nghĩa vụ thuế với ngân sách nhà nước.",
        "expected_source_doc_id": "15_2026_TT-BTC_696722",
        "metadata_filter": {"source_doc_id": "15_2026_TT-BTC_696722"},
    },
    {
        "query": "Tài sản mã hóa của khách hàng lưu ký có được ghi nhận là tài sản của tổ chức cung cấp dịch vụ không?",
        "gold_answer": (
            "Không. Tài sản mã hóa lưu ký của khách hàng không được ghi nhận là tài sản của tổ chức cung cấp dịch vụ."
        ),
        "expected_source_doc_id": "15_2026_TT-BTC_696722",
        "metadata_filter": {"source_doc_id": "15_2026_TT-BTC_696722"},
    },
]