/**
 * DMT Legal GraphRAG - Frontend Application Logic
 * Ho tro da ngon ngu (Tieng Viet / Tieng Anh) qua Google Translate API
 * Luu tru ban dich song ngu trong LocalStorage de chuyen doi tuc thi
 */

const I18N = {
    vi: {
        app_title: "Legal GraphRAG",
        app_subtitle: "Hệ thống Tra cứu & Quản trị Tri thức Pháp luật Việt Nam",
        tab_chat: "Hỏi đáp Pháp luật",
        tab_upload: "Nạp Văn bản",
        welcome_title: "Hỏi đáp Pháp luật Việt Nam",
        welcome_desc: "Hệ thống ứng dụng mô hình định tuyến Jev System One, tìm kiếm kết hợp Elasticsearch BGE-M3 và kiểm tra đồ thị tri thức pháp lý NebulaGraph.",
        suggested_label: "Gợi ý câu hỏi:",
        suggest_1: "Tôi bị tông xe có quyền yêu cầu bồi thường không?",
        suggest_2: "Thời hiệu khởi kiện yêu cầu bồi thường thiệt hại là bao lâu?",
        suggest_3: "Hợp đồng đặt cọc mua bán nhà đất cần tuân thủ điều kiện gì?",
        send_btn: "Gửi câu hỏi",
        disclaimer: "Lưu ý: Kết quả do AI tổng hợp dựa trên văn bản pháp luật hiện hành và chỉ mang tính chất tham khảo.",
        inspector_title: "Tiến trình & Căn cứ",
        status_ready: "Sẵn sàng",
        status_queued: "Đang tiếp nhận",
        status_processing: "Đang xử lý",
        status_completed: "Hoàn tất",
        status_failed: "Thất bại",
        inspector_empty: "Chưa có truy vấn nào được thực hiện. Khi bạn đặt câu hỏi, toàn bộ nhật ký xử lý thời gian thực và căn cứ pháp lý sẽ hiển thị tại đây.",
        progress_label: "Tiến trình xử lý thời gian thực:",
        logs_label: "Nhật ký xử lý (Query Worker Logs):",
        turn_label: "Lượt hỏi",
        router_label: "Ý định & Độ phức tạp (Jev Router):",
        search_query_label: "Truy vấn tìm kiếm chuẩn hóa:",
        refs_label: "Căn cứ Điều khoản Pháp luật:",
        refs_count_suffix: "điều khoản",
        refs_none: "Không yêu cầu trích dẫn điều khoản (Trả lời trực tiếp).",
        level_label: "Cấp độ:",
        score_label: "Điểm:",
        steps_suffix: "bước",
        lines_suffix: "dòng",
        doc_default_name: "Văn bản",
        turn_processing: "[Đang xử lý]",
        turn_error: "[Lỗi]",
        translating_to_vi: "Đang dịch câu hỏi sang tiếng Việt để truy xuất văn bản luật...",
        translating_to_en: "Đang dịch phản hồi sang tiếng Anh...",
        upload_title: "Nạp Văn bản Quy phạm Pháp luật",
        upload_desc: "Tải lên tài liệu pháp luật (PDF, DOCX, TXT, JSON). Hệ thống sẽ tự động phân loại LegalRank, cắt khối Điều/Khoản, nhúng BGE-M3 và liên kết NebulaGraph.",
        drag_drop: "Chọn file hoặc kéo thả file vào đây",
        upload_formats: "Hỗ trợ file: PDF, DOCX, TXT, JSON (Tối đa 50MB)",
        upload_btn: "Bắt đầu Nạp Tài liệu",
        upload_result_title: "Kết quả Xử lý Tài liệu",
        upload_status_processing: "Đang xử lý",
        upload_waiting_worker: "Đang chờ tiến trình worker...",
        see_details_link: "Xem lại đầy đủ tiến trình & cây đồ thị của câu hỏi này ở bảng bên phải",
        tab_data: "Dữ liệu Hệ thống (ES & Nebula)",
        data_title: "Trực quan Cơ sở Dữ liệu & Đồ thị Tri thức",
        data_desc: "Kiểm tra trực tiếp các bản ghi đã lưu trong Elasticsearch và mạng lưới đỉnh/cạnh trong NebulaGraph",
        data_not_loaded: "Chưa tải dữ liệu",
        refresh_btn: "Làm mới dữ liệu",
        stat_es: "Elasticsearch Chunks",
        stat_nebula_docs: "Nút Văn bản (NebulaGraph)",
        stat_nebula_articles: "Nút Điều luật (LegalArticle)",
        stat_nebula_article_desc: "Thực thể phân cấp Điều",
        stat_nebula_edges: "Tổng Cạnh Quan hệ (Edges)",
        stat_nebula_edge_desc: "7 loại liên kết pháp lý",
        edge_dist_title: "Phân bố Các Loại Cạnh Quan hệ Pháp lý trên NebulaGraph",
        badge_part_of: "PART_OF (Thuộc VB)",
        badge_based_on: "BASED_ON (Căn cứ)",
        badge_guides: "GUIDES (Hướng dẫn)",
        badge_amends: "AMENDS (Sửa đổi)",
        badge_replaces: "REPLACES (Thay thế)",
        badge_repeals: "REPEALS (Bãi bỏ)",
        badge_references: "REFERENCES (Viện dẫn)",
        es_sec_title: "1. Danh sách Văn bản trong Elasticsearch",
        es_sample_title: "Mẫu 10 Chunks mới nhất đã lập chỉ mục:",
        nebula_sec_title: "2. Nút & Quan hệ trong NebulaGraph",
        nebula_nodes_title: "Các Nút Văn bản (LegalDocument):",
        nebula_edges_title: "Mẫu các Cạnh quan hệ pháp lý:",
        status_checking: "Đang kiểm tra...",
        loading_data: "Đang tải dữ liệu...",
        no_data: "Chưa có dữ liệu",
        th_doc_name: "Tên Văn bản",
        th_rank: "Cấp (Rank)",
        th_chunks: "Số Chunks",
        th_hash: "Mã Băm (Hash)",
        th_vid: "ID Văn bản (VID)",
        th_rank_short: "Cấp",
        th_issuer: "Cơ quan ban hành",
        tab_eval: "Kiểm thử & Đánh giá (Benchmark)",
        eval_title: "Kiểm thử & Đánh giá Chất lượng RAG (Benchmark Legal QA)",
        eval_desc: "Kiểm thử hàng loạt bộ câu hỏi thực tế (Hugging Face Legal QA), phân loại theo từng bộ luật và đánh giá độ chính xác truy xuất (Hit Rate) & thời gian phản hồi.",
        eval_law_select_title: "1. Chọn Bộ luật để Kiểm thử hàng loạt"
    },
    en: {
        app_title: "Legal GraphRAG",
        app_subtitle: "Vietnamese Legal Knowledge Management & Intelligent QA",
        tab_chat: "Legal Consultation",
        tab_upload: "Ingest Document",
        welcome_title: "Vietnamese Legal Consultation",
        welcome_desc: "Powered by Jev System One routing, hybrid Elasticsearch BGE-M3 retrieval, and NebulaGraph legal knowledge graph verification.",
        suggested_label: "Sample Queries:",
        suggest_1: "Do traffic accident victims have the right to claim compensation?",
        suggest_2: "What is the statute of limitations for filing damage compensation claims?",
        suggest_3: "What legal conditions must real estate deposit contracts satisfy?",
        send_btn: "Send Question",
        disclaimer: "Disclaimer: AI-generated responses are based on official Vietnamese legislation and for informational reference only.",
        inspector_title: "Pipeline & Citations",
        status_ready: "Ready",
        status_queued: "Queued",
        status_processing: "Processing",
        status_completed: "Completed",
        status_failed: "Failed",
        inspector_empty: "No queries executed yet. When you ask a question, real-time worker logs and cited legal articles will appear here.",
        progress_label: "Real-time Pipeline Progress:",
        logs_label: "Query Worker Logs:",
        turn_label: "Turn",
        router_label: "Intent & Complexity (Jev Router):",
        search_query_label: "Standardized Search Query:",
        refs_label: "Cited Legal Articles:",
        refs_count_suffix: "articles",
        refs_none: "No statutory citation required (Direct response).",
        level_label: "Level:",
        score_label: "Score:",
        steps_suffix: "steps",
        lines_suffix: "lines",
        doc_default_name: "Legal Document",
        turn_processing: "[Processing]",
        turn_error: "[Error]",
        translating_to_vi: "Translating query to Vietnamese for legal retrieval...",
        translating_to_en: "Translating response to English...",
        upload_title: "Ingest Legal Document",
        upload_desc: "Upload legal documents (PDF, DOCX, TXT, JSON). The system automatically classifies legal rank, splits articles, embeds vectors, and constructs graph links.",
        drag_drop: "Choose file or drag and drop file here",
        upload_formats: "Supported formats: PDF, DOCX, TXT, JSON (Max 50MB)",
        upload_btn: "Start Document Ingestion",
        upload_result_title: "Document Processing Result",
        upload_status_processing: "Processing",
        upload_waiting_worker: "Waiting for background worker...",
        see_details_link: "Inspect full pipeline logs & graph nodes for this turn in the right panel",
        tab_data: "System Data (ES & Nebula)",
        data_title: "Database & Knowledge Graph Inspection",
        data_desc: "Inspect live indexed records in Elasticsearch and graph nodes/edges in NebulaGraph",
        data_not_loaded: "Data not loaded yet",
        refresh_btn: "Refresh Data",
        stat_es: "Elasticsearch Chunks",
        stat_nebula_docs: "Document Nodes (NebulaGraph)",
        stat_nebula_articles: "Article Nodes (LegalArticle)",
        stat_nebula_article_desc: "Hierarchical Article Entities",
        stat_nebula_edges: "Total Graph Edges",
        stat_nebula_edge_desc: "7 types of legal relationships",
        edge_dist_title: "Distribution of Legal Edge Types on NebulaGraph",
        badge_part_of: "PART_OF (Part of Doc)",
        badge_based_on: "BASED_ON (Legal Basis)",
        badge_guides: "GUIDES (Guidance)",
        badge_amends: "AMENDS (Amendment)",
        badge_replaces: "REPLACES (Replacement)",
        badge_repeals: "REPEALS (Repeal)",
        badge_references: "REFERENCES (Reference)",
        es_sec_title: "1. Legal Documents in Elasticsearch",
        es_sample_title: "Sample 10 Most Recent Indexed Chunks:",
        nebula_sec_title: "2. Nodes & Relations in NebulaGraph",
        nebula_nodes_title: "Document Nodes (LegalDocument):",
        nebula_edges_title: "Sample Legal Edges:",
        status_checking: "Checking...",
        loading_data: "Loading data...",
        no_data: "No data available",
        th_doc_name: "Document Name",
        th_rank: "Rank",
        th_chunks: "Chunks",
        th_hash: "Content Hash",
        th_vid: "Document ID (VID)",
        th_rank_short: "Rank",
        th_issuer: "Issuer",
        tab_eval: "Evaluation & Benchmark",
        eval_title: "RAG Evaluation & Benchmark (Legal QA)",
        eval_desc: "Batch evaluate real-world legal question datasets (Hugging Face Legal QA), grouped by statutory domains to measure retrieval hit rate and response latency.",
        eval_law_select_title: "1. Select Statutory Domain to Benchmark"
    }
};

let currentLang = localStorage.getItem('app_lang') || 'vi';

function t(key) {
    const dict = I18N[currentLang] || I18N.vi;
    return dict[key] || key;
}

function setLanguage(lang) {
    currentLang = lang;
    localStorage.setItem('app_lang', lang);

    // Cập nhật nút chọn ngôn ngữ
    const viBtn = document.getElementById('lang-vi-btn');
    const enBtn = document.getElementById('lang-en-btn');
    if (viBtn && enBtn) {
        if (lang === 'vi') {
            viBtn.className = 'px-2 py-0.5 text-[11px] font-bold rounded bg-indigo-600 text-white transition';
            enBtn.className = 'px-2 py-0.5 text-[11px] font-medium rounded text-slate-600 hover:text-slate-900 transition';
        } else {
            enBtn.className = 'px-2 py-0.5 text-[11px] font-bold rounded bg-indigo-600 text-white transition';
            viBtn.className = 'px-2 py-0.5 text-[11px] font-medium rounded text-slate-600 hover:text-slate-900 transition';
        }
    }

    // Cập nhật các văn bản tĩnh trên giao diện
    document.querySelectorAll('[data-i18n]').forEach(el => {
        const key = el.getAttribute('data-i18n');
        if (I18N[lang] && I18N[lang][key]) {
            el.innerText = I18N[lang][key];
        }
    });

    // Kích hoạt dịch tất cả lượt hỏi sang tiếng Anh nếu chuyển sang EN
    if (lang === 'en') {
        turnHistory.forEach(turn => {
            if (!turn.translations?.en?.answer || !turn.translations?.en?.references) {
                preTranslateTurnToEnglish(turn);
            }
        });
    }

    // Cập nhật lại thanh điều hướng lượt hỏi
    updateTurnHistoryNav();

    // Cập nhật lại nội dung kiểm tra bên phải theo ngôn ngữ hiện tại
    if (activeTurnId) {
        selectTurn(activeTurnId);
    }

    // Cập nhật lại các tin nhắn trò chuyện đã hiển thị trong khung chat
    reRenderChatMessages();

    // Làm mới lại bảng và trạng thái nếu đang ở Tab 3 (Dữ liệu Hệ thống)
    const dataTab = document.getElementById('tab-data');
    if (dataTab && !dataTab.classList.contains('hidden')) {
        fetchDatabaseInspection();
    }
}

// DỊCH  QUA BACKEND GOOGLE TRANSLATE 
async function callTranslateAPI(text, sourceLang, targetLang) {
    if (!text || !text.trim() || sourceLang === targetLang) {
        return text;
    }
    try {
        const res = await fetch('/api/v1/translate', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                text: text,
                source_lang: sourceLang,
                target_lang: targetLang
            })
        });
        if (!res.ok) throw new Error('HTTP ' + res.status);
        const data = await res.json();
        return data.translated || text;
    } catch (e) {
        console.warn('Lỗi gọi API dịch thuật:', e);
        return text;
    }
}

function formatDocName(rawName, lang = 'vi') {
    if (!rawName) return lang === 'en' ? 'Legal Document' : 'Văn bản';
    let cleaned = rawName.replace(/^[0-9a-fA-F]{32}_/, '').replace(/\.(pdf|docx|txt|json)$/i, '');
    if (/BO_LUAT_DAN_SU/i.test(cleaned)) {
        return lang === 'en' ? 'Civil Code of Vietnam 2015' : 'Bộ luật Dân sự 2015';
    }
    if (/LUAT_SUA_DOI_BO_SUNG/i.test(cleaned)) {
        return lang === 'en' ? 'Law on Amendments & Supplements' : 'Luật Sửa đổi, bổ sung';
    }
    if (/LUAT_DAT_DAI/i.test(cleaned)) {
        return lang === 'en' ? 'Land Law of Vietnam' : 'Luật Đất đai';
    }
    if (/BO_LUAT_HINH_SU/i.test(cleaned)) {
        return lang === 'en' ? 'Penal Code of Vietnam' : 'Bộ luật Hình sự';
    }
    return cleaned.replace(/_/g, ' ');
}

function formatArticleHeader(articleId, articleTitle, lang = 'vi') {
    let id = (articleId || '').trim();
    let title = (articleTitle || '').trim();

    if (lang === 'en') {
        id = id.replace(/Điều\s*(\d+)/gi, 'Article $1').replace(/Khoản\s*(\d+)/gi, 'Clause $1');
        title = title.replace(/^(Điều|Article)\s*\d+[\.\s\:\-]*/gi, '').trim();
    } else {
        title = title.replace(/^(Điều\s*\d+[\.\s\:\-]*)/gi, '').trim();
    }

    if (id && title) {
        return `${id} - ${title}`;
    }
    return id || title;
}

function formatLogForLang(line, lang, translatedSearchQuery = null) {
    if (!line || lang === 'vi') return line;

    let res = line
        .replace(/Đang phân tích ý định và đánh giá độ phức tạp với Jev \/ Router\.\.\./g, 'Analyzing intent and complexity via Jev / Router...')
        .replace(/Phân loại ý định:\s*([A-Z_]+)\s*\|\s*Mức độ phức tạp:\s*([A-Z_]+)/g, 'Classified Intent: $1 | Complexity: $2')
        .replace(/Đang chuẩn hóa thuật ngữ và mở rộng từ khóa tìm kiếm\.\.\./g, 'Normalizing terminology and expanding search query...')
        .replace(/Đang tìm kiếm ứng viên điều luật từ Elasticsearch \(BGE-M3 1024-dim\)\.\.\./g, 'Retrieving statutory candidates from Elasticsearch (BGE-M3 1024-dim)...')
        .replace(/Elasticsearch: Đã tìm thấy (\d+) ứng viên điều luật sơ bộ\./g, 'Elasticsearch: Found $1 preliminary candidate articles.')
        .replace(/Đang chấm điểm và xếp hạng lại \(Cross-Encoder\) (\d+) ứng viên\.\.\./g, 'Scoring and reranking $1 candidates with Cross-Encoder...')
        .replace(/Reranker: Chọn lọc (\d+) điều khoản có điểm phù hợp cao nhất\./g, 'Reranker: Selected top $1 articles with highest relevance scores.')
        .replace(/Đang truy vấn Đồ thị NebulaGraph để kiểm tra hiệu lực và quan hệ viện dẫn\.\.\./g, 'Querying NebulaGraph to verify validity and citation graph...')
        .replace(/NebulaGraph: Kiểm tra đồ thị hoàn tất \((\d+) cảnh báo hiệu lực\)\./g, 'NebulaGraph: Graph verification completed ($1 validity warnings).')
        .replace(/Đang tổng hợp câu trả lời tư vấn pháp lý hoàn chỉnh \(([^)]+)\)\.\.\./g, 'Synthesizing comprehensive legal advice ($1)...')
        .replace(/Hoàn tất truy vấn và tổng hợp phản hồi\./g, 'Query processing and advice synthesis completed.')
        .replace(/\[Hệ thống\] Tiếp nhận yêu cầu người dùng\.\.\./g, '[System] User request received...')
        .replace(/\[Hệ thống\] Tác vụ được phân phối tới Query Worker \(Mã:\s*([^)]+)\)/g, '[System] Task dispatched to Query Worker (ID: $1)')
        .replace(/\[Google Translate\] Đã chuyển đổi câu hỏi EN -> VI:\s*"([^"]+)"/g, '[Google Translate] Translated query EN -> VI: "$1"')
        .replace(/Câu hỏi thuộc diện chào hỏi hoặc ngoài phạm vi, đang tạo phản hồi trực tiếp\.\.\./g, 'Question is greeting or out-of-scope, generating direct response...')
        .replace(/Đã tạo câu trả lời hoàn tất\./g, 'Direct response generated successfully.')
        .replace(/\[Lỗi\]/g, '[Error]')
        .replace(/\[Cảnh báo\]/g, '[Warning]');

    if (translatedSearchQuery && res.includes('Truy vấn chuẩn hóa:')) {
        res = res.replace(/Truy vấn chuẩn hóa:\s*"[^"]+"/g, `Standardized search query: "${translatedSearchQuery}"`);
    } else {
        res = res.replace(/Truy vấn chuẩn hóa:\s*"([^"]+)"/g, 'Standardized search query: "$1"');
    }

    return res;
}

// Dịch trước sang tiếng Anh ngầm trong nền và lưu vào LocalStorage
async function preTranslateTurnToEnglish(turn) {
    if (!turn) return;

    if (!turn.translations) turn.translations = {};
    if (!turn.translations.en) turn.translations.en = {};

    try {
        const queryPromise = callTranslateAPI(turn.query, 'vi', 'en');
        const answerPromise = turn.result?.answer ? callTranslateAPI(turn.result.answer, 'vi', 'en') : Promise.resolve('');
        const searchQueryPromise = turn.result?.search_query ? callTranslateAPI(turn.result.search_query, 'vi', 'en') : Promise.resolve('');

        const [queryEn, answerEn, searchQueryEn] = await Promise.all([queryPromise, answerPromise, searchQueryPromise]);
        
        turn.translations.en.query = queryEn;
        turn.translations.en.answer = answerEn;
        turn.translations.en.search_query = searchQueryEn;

        // Dịch toàn bộ danh sách căn cứ điều luật
        if (Array.isArray(turn.result?.references) && turn.result.references.length > 0) {
            const translatedRefs = await Promise.all(turn.result.references.map(async (r) => {
                const docNameEn = formatDocName(r.doc_name, 'en');

                // Dọn sạch lặp lại trong tiêu đề trước khi dịch để câu văn tiếng Anh tự nhiên
                let rawTitle = (r.article_title || '').replace(/^(Điều\s*\d+[\.\s\:\-]*)/gi, '').trim();
                const titlePromise = rawTitle ? callTranslateAPI(rawTitle, 'vi', 'en') : Promise.resolve('');
                const contentPromise = r.content ? callTranslateAPI(r.content, 'vi', 'en') : Promise.resolve('');
                const [titleEn, contentEn] = await Promise.all([titlePromise, contentPromise]);

                const articleIdEn = (r.article_id || '')
                    .replace(/Điều\s*(\d+)/gi, 'Article $1')
                    .replace(/Khoản\s*(\d+)/gi, 'Clause $1');

                return {
                    ...r,
                    doc_name: docNameEn,
                    article_id: articleIdEn,
                    article_title: titleEn,
                    content: contentEn
                };
            }));
            turn.translations.en.references = translatedRefs;
        }

        // Lưu vào LocalStorage
        try {
            localStorage.setItem(`lgr_turn_${turn.id}_en`, JSON.stringify(turn.translations.en));
        } catch (e) {}

        // Nếu người dùng đã bấm chuyển sang tiếng Anh trước khi dịch xong thì cập nhật lại giao diện
        if (currentLang === 'en') {
            reRenderChatMessages();
            if (activeTurnId === turn.id) selectTurn(turn.id);
        }
    } catch (err) {
        console.warn('Lỗi dịch ngầm:', err);
    }
}

// ================= AUTO RESIZE TEXTAREA CHO KHUNG NHẬP =================
function initAutoResizeTextarea() {
    const input = document.getElementById('query-input');
    if (!input) return;

    input.value = '';
    input.style.height = '38px';

    input.addEventListener('input', () => {
        input.style.height = 'auto';
        input.style.height = Math.max(38, Math.min(input.scrollHeight, 120)) + 'px';
    });

    input.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            document.getElementById('chat-form').dispatchEvent(new Event('submit', {cancelable: true, bubbles: true}));
        }
    });
}

// ================= QUẢN LÝ TAB GIAO DIỆN CHÍNH =================
function switchTab(tab) {
    const chatTab = document.getElementById('tab-chat');
    const uploadTab = document.getElementById('tab-upload');
    const dataTab = document.getElementById('tab-data');
    const evalTab = document.getElementById('tab-eval');

    const chatBtn = document.getElementById('tab-chat-btn');
    const uploadBtn = document.getElementById('tab-upload-btn');
    const dataBtn = document.getElementById('tab-data-btn');
    const evalBtn = document.getElementById('tab-eval-btn');

    const activeClass = 'px-4 py-1.5 text-xs font-semibold rounded-md bg-white text-indigo-700 shadow-sm transition';
    const inactiveClass = 'px-4 py-1.5 text-xs font-semibold rounded-md text-slate-600 hover:text-slate-900 transition';

    // Reset all tabs
    if (chatTab) chatTab.classList.add('hidden');
    if (uploadTab) uploadTab.classList.add('hidden');
    if (dataTab) dataTab.classList.add('hidden');
    if (evalTab) evalTab.classList.add('hidden');

    if (chatBtn) chatBtn.className = inactiveClass;
    if (uploadBtn) uploadBtn.className = inactiveClass;
    if (dataBtn) dataBtn.className = inactiveClass;
    if (evalBtn) evalBtn.className = inactiveClass;

    if (tab === 'chat') {
        if (chatTab) chatTab.classList.remove('hidden');
        if (chatBtn) chatBtn.className = activeClass;
        if (activeTurnId) selectTurn(activeTurnId);
    } else if (tab === 'upload') {
        if (uploadTab) uploadTab.classList.remove('hidden');
        if (uploadBtn) uploadBtn.className = activeClass;
    } else if (tab === 'data') {
        if (dataTab) dataTab.classList.remove('hidden');
        if (dataBtn) dataBtn.className = activeClass;
        fetchDatabaseInspection();
    } else if (tab === 'eval') {
        if (evalTab) evalTab.classList.remove('hidden');
        if (evalBtn) evalBtn.className = activeClass;
        fetchEvaluationSummary();
    }
}

function fillQuery(text) {
    const input = document.getElementById('query-input');
    input.value = text;
    input.style.height = 'auto';
    input.style.height = Math.max(38, Math.min(input.scrollHeight, 120)) + 'px';
    input.focus();
}

// ================= QUẢN LÝ LỊCH SỬ LƯỢT HỎI (MULTI-TURN) =================
const turnHistory = [];
let activeTurnId = null;
const chatHistory = [];
let pollTimer = null;

function updateTurnHistoryNav() {
    const nav = document.getElementById('turn-history-nav');
    if (!nav) return;
    if (turnHistory.length === 0) {
        nav.classList.add('hidden');
        return;
    }
    nav.classList.remove('hidden');

    nav.innerHTML = turnHistory.map(tData => {
        const isActive = (tData.id === activeTurnId);
        let pillStyle = '';
        let statusBadge = '';

        if (tData.status === 'processing') {
            if (isActive) {
                pillStyle = 'bg-indigo-600 text-white font-bold shadow-xs';
            } else {
                pillStyle = 'bg-indigo-50 text-indigo-700 border border-indigo-300 font-semibold hover:bg-indigo-100';
            }
            statusBadge = `<span class="inline-block w-1.5 h-1.5 rounded-full bg-amber-400 mr-1 animate-ping"></span>${t('turn_processing')} `;
        } else if (tData.status === 'failed') {
            if (isActive) {
                pillStyle = 'bg-rose-600 text-white font-bold shadow-xs';
            } else {
                pillStyle = 'bg-rose-50 text-rose-700 border border-rose-200 hover:bg-rose-100';
            }
            statusBadge = `${t('turn_error')} `;
        } else {
            if (isActive) {
                pillStyle = 'bg-indigo-600 text-white font-bold shadow-xs';
            } else {
                pillStyle = 'bg-white text-slate-700 hover:bg-slate-200 border border-slate-200';
            }
        }

        const displayQuery = (currentLang === 'en' && tData.translations?.en?.query) 
            ? tData.translations.en.query 
            : tData.query;
        const shortQuery = displayQuery.length > 20 ? displayQuery.substring(0, 20) + '...' : displayQuery;

        return `
            <button onclick="selectTurn(${tData.id})" class="px-2.5 py-1 rounded-md text-[11px] shrink-0 transition flex items-center ${pillStyle}">
                ${statusBadge}#${tData.id}: ${escapeHtml(shortQuery)}
            </button>
        `;
    }).join('');
}

function renderRunningTurn(turn) {
    const indicator = document.getElementById('turn-indicator');
    if (indicator) {
        indicator.innerText = `${t('turn_label')} #${turn.id} (${turn.timestamp.toLocaleTimeString('vi-VN')} - ${t('status_processing')}...)`;
    }
    const statusBadge = document.getElementById('pipeline-status');
    if (statusBadge) {
        statusBadge.className = 'text-xs font-semibold px-2 py-0.5 rounded bg-indigo-100 text-indigo-700';
        statusBadge.innerText = t('status_processing');
    }

    const pct = Math.min(turn.percent || 10, 95);
    const logs = turn.logs || [];
    const displayQuery = (currentLang === 'en' && turn.translations?.en?.query) 
        ? turn.translations.en.query 
        : turn.query;

    document.getElementById('inspector-content').innerHTML = `
        <div class="p-3 bg-indigo-50 border border-indigo-200 rounded-lg text-indigo-800 space-y-1">
            <p class="text-xs font-medium text-slate-800 break-words">${escapeHtml(displayQuery)}</p>
        </div>

        <div class="space-y-1">
            <div class="flex items-center justify-between text-[11px] text-slate-500">
                <span class="font-semibold uppercase tracking-wider">${t('progress_label')}</span>
                <span id="chat-progress-pct" class="font-mono text-indigo-600 font-bold">${pct}%</span>
            </div>
            <div class="w-full bg-slate-100 rounded-full h-2 overflow-hidden">
                <div id="chat-progress-bar" class="bg-indigo-600 h-2 rounded-full transition-all duration-300" style="width: ${pct}%"></div>
            </div>
        </div>

        <div class="space-y-1.5">
            <div class="flex items-center justify-between text-[11px] text-slate-500">
                <span class="font-semibold uppercase tracking-wider">${t('logs_label')}</span>
                <span id="chat-log-count" class="font-mono text-[10px]">${logs.length} ${t('lines_suffix')}</span>
            </div>
            <div id="chat-terminal" class="bg-slate-900 text-emerald-400 p-3.5 rounded-lg font-mono text-[11px] max-h-60 overflow-y-auto chat-scroll space-y-1 shadow-inner border border-slate-800 leading-relaxed break-words">
                ${logs.map(line => {
                    let colorClass = 'text-emerald-400';
                    if (line.includes('Cảnh báo') || line.includes('WARNING')) colorClass = 'text-amber-400';
                    if (line.includes('Lỗi') || line.includes('ERROR')) colorClass = 'text-rose-400';
                    return `<p class="${colorClass}">${escapeHtml(formatLogForLang(line, currentLang))}</p>`;
                }).join('')}
            </div>
        </div>
    `;
    const terminal = document.getElementById('chat-terminal');
    if (terminal) terminal.scrollTop = terminal.scrollHeight;
}

function selectTurn(turnId) {
    const turn = turnHistory.find(tData => tData.id === turnId);
    if (!turn) return;
    activeTurnId = turnId;
    updateTurnHistoryNav();

    if (turn.status === 'processing') {
        renderRunningTurn(turn);
    } else {
        const statusBadge = document.getElementById('pipeline-status');
        if (statusBadge) {
            if (turn.status === 'failed') {
                statusBadge.className = 'text-xs font-semibold px-2 py-0.5 rounded bg-rose-100 text-rose-800';
                statusBadge.innerText = t('status_failed');
            } else {
                statusBadge.className = 'text-xs font-semibold px-2 py-0.5 rounded bg-emerald-100 text-emerald-800';
                statusBadge.innerText = t('status_completed');
            }
        }
        document.getElementById('turn-indicator').innerText = `${t('turn_label')} #${turn.id} (${turn.timestamp.toLocaleTimeString('vi-VN')})`;
        renderInspectionDetails(turn);

        // Kích hoạt dịch ngay nếu người dùng xem lượt này bằng tiếng Anh mà chưa hoàn tất dịch
        if (currentLang === 'en' && (!turn.translations?.en?.search_query || !turn.translations?.en?.references)) {
            preTranslateTurnToEnglish(turn);
        }
    }
}

function renderInspectionDetails(turnData) {
    const inspector = document.getElementById('inspector-content');
    const data = turnData.result || {};
    const query = (currentLang === 'en' && turnData.translations?.en?.query) 
        ? turnData.translations.en.query 
        : (turnData.query || '');
    const logs = turnData.logs || data.logs || [];

    const intent = data.intent || 'NONE';
    const complexity = data.complexity || 'NONE';
    const searchQuery = (currentLang === 'en' && turnData.translations?.en?.search_query)
        ? turnData.translations.en.search_query
        : (data.search_query || turnData.query);
    const refs = (currentLang === 'en' && turnData.translations?.en?.references)
        ? turnData.translations.en.references
        : (data.references || []);
    const warnings = data.graph_warnings || [];

    let refsHtml = '';
    if (refs.length > 0) {
        refsHtml = refs.map(r => {
            const docName = formatDocName(r.doc_name, currentLang);
            const header = formatArticleHeader(r.article_id, r.article_title, currentLang);
            return `
            <div class="p-3 bg-white border border-slate-200 rounded-lg shadow-2xs space-y-1 break-words">
                <div class="flex items-center justify-between text-[11px]">
                    <span class="font-bold text-indigo-700">${escapeHtml(docName)}</span>
                    <span class="text-slate-400">${t('score_label')} ${r.rerank_score || '--'}</span>
                </div>
                <p class="font-semibold text-slate-800 text-[11px]">${escapeHtml(header)}</p>
                <p class="text-slate-600 line-clamp-3 text-[11px] font-sans">${escapeHtml(r.content || r.enriched_context || '')}</p>
            </div>
            `;
        }).join('');
    } else {
        refsHtml = `<p class="text-slate-400 italic">${t('refs_none')}</p>`;
    }

    let warningsHtml = '';
    if (warnings.length > 0) {
        warningsHtml = warnings.map(w => `
            <div class="p-2.5 bg-amber-50 border border-amber-200 rounded-lg text-amber-800 text-[11px] break-words">
                ${escapeHtml(w)}
            </div>
        `).join('');
    }

    let logsSectionHtml = '';
    if (logs.length > 0) {
        const termId = 'term-collapse-' + turnData.id;
        logsSectionHtml = `
            <div class="space-y-1 pt-1 border-t border-slate-200">
                <button onclick="toggleElement('${termId}')" class="w-full flex items-center justify-between text-[11px] font-bold text-slate-700 hover:text-indigo-600">
                    <span>${t('logs_label')} (${logs.length} ${t('steps_suffix')})</span>
                    <span class="text-slate-400 text-[10px]">▼</span>
                </button>
                <div id="${termId}" class="bg-slate-900 text-emerald-400 p-3 rounded-lg font-mono text-[11px] max-h-48 overflow-y-auto chat-scroll space-y-1 border border-slate-800 leading-relaxed break-words">
                    ${logs.map(l => `<p>${escapeHtml(formatLogForLang(l, currentLang, searchQuery))}</p>`).join('')}
                </div>
            </div>
        `;
    }

    inspector.innerHTML = `
        <div class="p-3 bg-slate-50 border border-slate-200 rounded-lg space-y-1 break-words">
            <p class="font-bold text-[11px] uppercase tracking-wider text-slate-500">${t('turn_label')} #${turnData.id}:</p>
            <p class="text-xs font-semibold text-slate-800">${escapeHtml(query)}</p>
        </div>

        <div class="p-3 bg-slate-50 border border-slate-200 rounded-lg space-y-1">
            <p class="font-bold text-slate-700">${t('router_label')}</p>
            <p><span class="font-semibold text-indigo-600">${intent}</span> | ${t('level_label')} <span class="font-semibold text-slate-800">${complexity}</span></p>
        </div>

        <div class="p-3 bg-slate-50 border border-slate-200 rounded-lg space-y-1 break-words">
            <p class="font-bold text-slate-700">${t('search_query_label')}</p>
            <p class="text-slate-800 italic">${escapeHtml(searchQuery)}</p>
        </div>

        ${warningsHtml}

        <div class="space-y-2">
            <div class="flex items-center justify-between">
                <p class="font-bold text-slate-700 uppercase tracking-wider text-[10px]">${t('refs_label')}</p>
                <span class="text-[10px] text-indigo-600 font-semibold">${refs.length} ${t('refs_count_suffix')}</span>
            </div>
            ${refsHtml}
        </div>

        ${logsSectionHtml}
    `;
}

// ================= GỬI CÂU HỎI VÀ ĐIỀU PHỐI DỊCH THUẬT =================
async function submitChat(e) {
    e.preventDefault();
    const input = document.getElementById('query-input');
    const userQuery = input.value.trim();
    if (!userQuery) return;

    input.value = '';
    input.style.height = '38px';
    input.disabled = true;
    document.getElementById('send-btn').disabled = true;

    // Khởi tạo đối tượng lượt hỏi
    const turnId = turnHistory.length + 1;
    const currentTurn = {
        id: turnId,
        query: userQuery,
        status: 'processing',
        percent: 10,
        logs: ['[Hệ thống] Tiếp nhận yêu cầu người dùng...'],
        result: null,
        translations: {
            [currentLang]: { query: userQuery }
        },
        timestamp: new Date()
    };
    turnHistory.push(currentTurn);
    activeTurnId = turnId;

    // Hiển thị User Message ngay lập tức
    appendUserMessage(userQuery, turnId);

    // Hiển thị thẻ và tiến trình
    updateTurnHistoryNav();
    renderRunningTurn(currentTurn);

    let queryForBackend = userQuery;

    // NẾU ĐANG Ở CHẾ ĐỘ TIẾNG ANH: Dịch sang tiếng Việt trước khi gọi AI
    if (currentLang === 'en') {
        const typingId = 'typing-trans-' + Date.now();
        appendTypingIndicator(typingId, t('translating_to_vi'));
        
        try {
            queryForBackend = await callTranslateAPI(userQuery, 'en', 'vi');
            currentTurn.translations.vi = { query: queryForBackend };
            currentTurn.logs.push(`[Google Translate] Đã chuyển đổi câu hỏi EN -> VI: "${queryForBackend}"`);
            if (activeTurnId === currentTurn.id) renderRunningTurn(currentTurn);
        } catch (err) {
            console.warn('Lỗi dịch sang tiếng Việt:', err);
        } finally {
            removeTypingIndicator(typingId);
        }
    }

    try {
        const res = await fetch('/api/v1/chat/query', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                query: queryForBackend,
                history: chatHistory.slice(-6),
                session_id: 'demo_session'
            })
        });

        if (!res.ok) throw new Error('Không thể gửi câu hỏi (Mã: ' + res.status + ')');
        const data = await res.json();
        const taskId = data.task_id;

        const sysLog = `[Hệ thống] Tác vụ được phân phối tới Query Worker (Mã: ${taskId})`;
        currentTurn.logs.push(sysLog);
        if (activeTurnId === currentTurn.id) {
            const terminal = document.getElementById('chat-terminal');
            if (terminal) {
                terminal.innerHTML += `<p class="text-indigo-400">${escapeHtml(sysLog)}</p>`;
                terminal.scrollTop = terminal.scrollHeight;
            }
        }

        // Bắt đầu polling tiến trình
        startPollingChatTask(taskId, queryForBackend, currentTurn);

    } catch (err) {
        currentTurn.status = 'failed';
        currentTurn.logs.push(`[Lỗi] ${err.message}`);
        updateTurnHistoryNav();
        appendBotMessage('Lỗi: ' + err.message, null, turnId);
        document.getElementById('query-input').disabled = false;
        document.getElementById('send-btn').disabled = false;
        const statusBadge = document.getElementById('pipeline-status');
        if (statusBadge) {
            statusBadge.className = 'text-xs font-semibold px-2 py-0.5 rounded bg-rose-100 text-rose-800';
            statusBadge.innerText = t('status_failed');
        }
    }
}

function startPollingChatTask(taskId, queryForBackend, currentTurn) {
    if (pollTimer) clearInterval(pollTimer);

    const typingId = 'typing-' + Date.now();
    appendTypingIndicator(typingId);

    let lastLogCount = 0;

    pollTimer = setInterval(async () => {
        try {
            const res = await fetch(`/api/v1/chat/tasks/${taskId}`);
            if (!res.ok) return;
            const task = await res.json();

            // Đang xử lý
            if (task.state === 'PROCESSING' || task.state === 'PROGRESS') {
                const meta = task.meta || {};
                if (meta.percent) currentTurn.percent = meta.percent;
                if (Array.isArray(meta.logs)) currentTurn.logs = meta.logs;

                if (activeTurnId === currentTurn.id) {
                    const statusBadge = document.getElementById('pipeline-status');
                    const progressBar = document.getElementById('chat-progress-bar');
                    const progressPct = document.getElementById('chat-progress-pct');
                    const terminal = document.getElementById('chat-terminal');
                    const countEl = document.getElementById('chat-log-count');

                    if (statusBadge) {
                        statusBadge.className = 'text-xs font-semibold px-2 py-0.5 rounded bg-indigo-100 text-indigo-700';
                        statusBadge.innerText = t('status_processing');
                    }
                    if (meta.percent && progressBar && progressPct) {
                        progressBar.style.width = `${Math.min(meta.percent, 95)}%`;
                        progressPct.innerText = `${Math.min(meta.percent, 95)}%`;
                    }
                    if (Array.isArray(meta.logs) && meta.logs.length > lastLogCount && terminal) {
                        lastLogCount = meta.logs.length;
                        terminal.innerHTML = meta.logs.map(line => {
                            let colorClass = 'text-emerald-400';
                            if (line.includes('Cảnh báo') || line.includes('WARNING')) colorClass = 'text-amber-400';
                            if (line.includes('Lỗi') || line.includes('ERROR')) colorClass = 'text-rose-400';
                            return `<p class="${colorClass}">${escapeHtml(formatLogForLang(line, currentLang))}</p>`;
                        }).join('');
                        if (countEl) countEl.innerText = `${lastLogCount} ${t('lines_suffix')}`;
                        terminal.scrollTop = terminal.scrollHeight;
                    }
                }
            }

            // Xử lý thành công
            if (task.state === 'SUCCESS') {
                clearInterval(pollTimer);
                removeTypingIndicator(typingId);
                document.getElementById('query-input').disabled = false;
                document.getElementById('send-btn').disabled = false;

                const result = task.result?.data || task.result || {};
                const answerVi = result.answer || 'Hệ thống đã xử lý nhưng không nhận được câu trả lời.';

                currentTurn.status = 'completed';
                currentTurn.result = result;
                currentTurn.logs = (task.result?.data?.logs || task.result?.logs || currentTurn.logs);

                if (!currentTurn.translations) currentTurn.translations = {};
                if (!currentTurn.translations.vi) currentTurn.translations.vi = {};
                currentTurn.translations.vi.answer = answerVi;
                currentTurn.translations.vi.search_query = result.search_query;
                currentTurn.translations.vi.references = result.references;

                // Nếu đang ở tiếng Anh, dịch toàn diện sang tiếng Anh trước khi hiển thị
                let answerToDisplay = answerVi;
                if (currentLang === 'en') {
                    const transTypingId = 'typing-trans-res-' + Date.now();
                    appendTypingIndicator(transTypingId, t('translating_to_en'));
                    try {
                        await preTranslateTurnToEnglish(currentTurn);
                        answerToDisplay = currentTurn.translations.en?.answer || answerVi;
                    } catch (e) {
                        console.warn('Lỗi dịch sang tiếng Anh:', e);
                    } finally {
                        removeTypingIndicator(transTypingId);
                    }
                } else {
                    // Nếu đang ở tiếng Việt: Kích hoạt dịch ngầm sang tiếng Anh và lưu LocalStorage
                    preTranslateTurnToEnglish(currentTurn);
                }

                // Cập nhật thanh điều hướng
                updateTurnHistoryNav();

                // Hiển thị câu trả lời với hiệu ứng stream từng chữ
                streamBotMessage(answerToDisplay, result, currentTurn.id);

                // Lưu ngữ cảnh
                chatHistory.push({role: 'user', content: queryForBackend});
                chatHistory.push({role: 'assistant', content: answerVi});

                // Cập nhật chi tiết bảng bên phải
                if (activeTurnId === currentTurn.id) {
                    const statusBadge = document.getElementById('pipeline-status');
                    if (statusBadge) {
                        statusBadge.className = 'text-xs font-semibold px-2 py-0.5 rounded bg-emerald-100 text-emerald-800';
                        statusBadge.innerText = t('status_completed');
                    }
                    document.getElementById('turn-indicator').innerText = `${t('turn_label')} #${currentTurn.id} (${currentTurn.timestamp.toLocaleTimeString('vi-VN')})`;
                    renderInspectionDetails(currentTurn);
                }

            } else if (task.state === 'FAILURE') {
                clearInterval(pollTimer);
                removeTypingIndicator(typingId);
                document.getElementById('query-input').disabled = false;
                document.getElementById('send-btn').disabled = false;

                currentTurn.status = 'failed';
                updateTurnHistoryNav();

                if (activeTurnId === currentTurn.id) {
                    const statusBadge = document.getElementById('pipeline-status');
                    if (statusBadge) {
                        statusBadge.className = 'text-xs font-semibold px-2 py-0.5 rounded bg-rose-100 text-rose-800';
                        statusBadge.innerText = t('status_failed');
                    }
                }
                appendBotMessage('Lỗi trong quá trình xử lý câu hỏi: ' + (task.error || 'Lỗi không xác định.'), null, currentTurn.id);
            }
        } catch (e) {
            console.error('Lỗi kiểm tra tiến trình câu hỏi:', e);
        }
    }, 800);
}

// ================= RENDER VÀ ĐỊNH DẠNG TIN NHẮN CHAT =================
function reRenderChatMessages() {
    const container = document.getElementById('chat-messages');
    if (!container) return;

    // Giữ lại lời chào đầu tiên
    const welcomeBlock = container.firstElementChild;
    container.innerHTML = '';
    if (welcomeBlock) container.appendChild(welcomeBlock);

    // Duyệt qua từng lượt hỏi đã hoàn tất để dựng lại tin nhắn
    turnHistory.forEach(turn => {
        const queryText = (currentLang === 'en' && turn.translations?.en?.query) 
            ? turn.translations.en.query 
            : turn.query;
        appendUserMessage(queryText, turn.id);

        if (turn.status === 'completed' && turn.result) {
            const answerText = (currentLang === 'en' && turn.translations?.en?.answer) 
                ? turn.translations.en.answer 
                : (turn.translations?.vi?.answer || turn.result.answer);
            appendBotMessage(answerText, turn.result, turn.id);
        } else if (turn.status === 'failed') {
            appendBotMessage(t('turn_error') + ': Không thể hoàn tất lượt hỏi này.', null, turn.id);
        }
    });
}

let activeStreamingTimer = null;

function appendUserMessage(text, turnId = null) {
    const container = document.getElementById('chat-messages');
    const div = document.createElement('div');
    div.className = 'flex items-start justify-end space-x-3';
    div.id = 'user-msg-' + (turnId || Date.now());
    const cleanText = text ? text.trim() : '';
    div.innerHTML = `<div class="bg-indigo-600 rounded-2xl rounded-tr-none px-4 py-2.5 text-sm text-white max-w-[85%] w-fit leading-relaxed shadow-sm">${escapeHtml(cleanText)}</div>`;
    container.appendChild(div);
    container.scrollTop = container.scrollHeight;
}

function streamBotMessage(fullText, result = null, turnId = null, onComplete = null) {
    const container = document.getElementById('chat-messages');
    const div = document.createElement('div');
    div.className = 'flex items-start space-x-3';
    div.id = 'bot-msg-' + (turnId || Date.now());

    let citationBoxHtml = '';
    const turnData = turnId ? turnHistory.find(t => t.id === turnId) : null;
    const refs = (currentLang === 'en' && turnData?.translations?.en?.references)
        ? turnData.translations.en.references
        : (result?.references || []);

    if (refs.length > 0) {
        const uniqueBoxId = 'refs-box-' + (turnId || Date.now());
        citationBoxHtml = `
            <div id="citation-wrap-${turnId}" class="mt-3 pt-2.5 border-t border-slate-200 transition-opacity duration-300 opacity-0 hidden">
                <button onclick="toggleElement('${uniqueBoxId}')" class="text-[11px] font-semibold text-indigo-700 hover:text-indigo-900 flex items-center space-x-1.5 transition">
                    <span>${t('refs_label')} (${refs.length} ${t('refs_count_suffix')})</span>
                    <span class="text-slate-400 text-[10px]">▼</span>
                </button>
                <div id="${uniqueBoxId}" class="hidden mt-2 space-y-2 text-xs">
                    ${refs.map(r => {
                        const docName = formatDocName(r.doc_name, currentLang);
                        const header = formatArticleHeader(r.article_id, r.article_title, currentLang);
                        return `
                        <div class="p-2.5 bg-white rounded-lg border border-slate-200 shadow-2xs space-y-0.5 break-words">
                            <div class="flex items-center justify-between text-[11px]">
                                <span class="font-bold text-indigo-700">${escapeHtml(docName)}</span>
                                <span class="text-slate-400 text-[10px]">${t('score_label')} ${r.rerank_score || '--'}</span>
                            </div>
                            <p class="font-semibold text-slate-800 text-[11px]">${escapeHtml(header)}</p>
                            <p class="text-slate-600 line-clamp-2 text-[11px] font-sans">${escapeHtml(r.content || r.enriched_context || '')}</p>
                        </div>
                        `;
                    }).join('')}
                    ${turnId ? `
                        <button onclick="selectTurn(${turnId})" class="text-[10px] text-indigo-600 underline font-medium mt-1 hover:text-indigo-800 block">
                            ${t('see_details_link')}
                        </button>
                    ` : ''}
                </div>
            </div>
        `;
    }

    div.innerHTML = `
        <div class="h-8 w-8 rounded-full bg-indigo-100 text-indigo-700 flex items-center justify-center text-xs font-bold shrink-0">
            AI
        </div>
        <div class="bg-slate-100 rounded-2xl rounded-tl-none px-4 py-3 text-sm text-slate-800 max-w-[85%] leading-relaxed border border-slate-200 shadow-2xs">
            <div id="stream-content-${turnId}" class="markdown-content font-sans leading-relaxed text-sm text-slate-800"></div>
            ${citationBoxHtml}
        </div>
    `;
    container.appendChild(div);
    container.scrollTop = container.scrollHeight;

    const contentEl = document.getElementById(`stream-content-${turnId}`);
    const citationWrap = document.getElementById(`citation-wrap-${turnId}`);

    if (activeStreamingTimer) {
        clearInterval(activeStreamingTimer);
        activeStreamingTimer = null;
    }

    // Tách văn bản thành các từ và khoảng trắng để stream chữ bình thường
    const tokens = fullText.split(/(\s+)/);
    let tokenIndex = 0;
    let accumulatedText = '';

    activeStreamingTimer = setInterval(() => {
        if (tokenIndex < tokens.length) {
            accumulatedText += tokens[tokenIndex++];
            if (tokenIndex < tokens.length && tokens[tokenIndex].trim() === '') {
                accumulatedText += tokens[tokenIndex++];
            }
            if (contentEl) {
                contentEl.innerHTML = formatMarkdown(accumulatedText);
            }
            container.scrollTop = container.scrollHeight;
        } else {
            clearInterval(activeStreamingTimer);
            activeStreamingTimer = null;
            if (contentEl) {
                contentEl.innerHTML = formatMarkdown(fullText);
            }
            if (citationWrap) {
                citationWrap.classList.remove('hidden');
                setTimeout(() => citationWrap.classList.remove('opacity-0'), 50);
            }
            container.scrollTop = container.scrollHeight;
            if (typeof onComplete === 'function') onComplete();
        }
    }, 18);
}

function appendBotMessage(text, result = null, turnId = null) {
    const container = document.getElementById('chat-messages');
    const div = document.createElement('div');
    div.className = 'flex items-start space-x-3';
    div.id = 'bot-msg-' + (turnId || Date.now());

    let citationBoxHtml = '';
    const turnData = turnId ? turnHistory.find(t => t.id === turnId) : null;
    const refs = (currentLang === 'en' && turnData?.translations?.en?.references)
        ? turnData.translations.en.references
        : (result?.references || []);

    if (refs.length > 0) {
        const uniqueBoxId = 'refs-box-' + (turnId || Date.now());
        citationBoxHtml = `
            <div class="mt-3 pt-2.5 border-t border-slate-200">
                <button onclick="toggleElement('${uniqueBoxId}')" class="text-[11px] font-semibold text-indigo-700 hover:text-indigo-900 flex items-center space-x-1.5 transition">
                    <span>${t('refs_label')} (${refs.length} ${t('refs_count_suffix')})</span>
                    <span class="text-slate-400 text-[10px]">▼</span>
                </button>
                <div id="${uniqueBoxId}" class="hidden mt-2 space-y-2 text-xs">
                    ${refs.map(r => {
                        const docName = formatDocName(r.doc_name, currentLang);
                        const header = formatArticleHeader(r.article_id, r.article_title, currentLang);
                        return `
                        <div class="p-2.5 bg-white rounded-lg border border-slate-200 shadow-2xs space-y-0.5 break-words">
                            <div class="flex items-center justify-between text-[11px]">
                                <span class="font-bold text-indigo-700">${escapeHtml(docName)}</span>
                                <span class="text-slate-400 text-[10px]">${t('score_label')} ${r.rerank_score || '--'}</span>
                            </div>
                            <p class="font-semibold text-slate-800 text-[11px]">${escapeHtml(header)}</p>
                            <p class="text-slate-600 line-clamp-2 text-[11px] font-sans">${escapeHtml(r.content || r.enriched_context || '')}</p>
                        </div>
                        `;
                    }).join('')}
                    ${turnId ? `
                        <button onclick="selectTurn(${turnId})" class="text-[10px] text-indigo-600 underline font-medium mt-1 hover:text-indigo-800 block">
                            ${t('see_details_link')}
                        </button>
                    ` : ''}
                </div>
            </div>
        `;
    }

    div.innerHTML = `
        <div class="h-8 w-8 rounded-full bg-indigo-100 text-indigo-700 flex items-center justify-center text-xs font-bold shrink-0">
            AI
        </div>
        <div class="bg-slate-100 rounded-2xl rounded-tl-none px-4 py-3 text-sm text-slate-800 max-w-[85%] leading-relaxed border border-slate-200 shadow-2xs">
            <div class="markdown-content font-sans leading-relaxed text-sm text-slate-800">${formatMarkdown(text)}</div>
            ${citationBoxHtml}
        </div>
    `;
    container.appendChild(div);
    container.scrollTop = container.scrollHeight;
}

function appendTypingIndicator(id, customText = null) {
    const container = document.getElementById('chat-messages');
    const div = document.createElement('div');
    div.id = id;
    div.className = 'flex items-start space-x-3';
    div.innerHTML = `
        <div class="h-8 w-8 rounded-full bg-indigo-100 text-indigo-700 flex items-center justify-center text-xs font-bold shrink-0">
            AI
        </div>
        <div class="bg-slate-100 rounded-2xl rounded-tl-none px-4 py-3 text-sm text-slate-500 border border-slate-200 flex items-center space-x-2">
            <span class="inline-block w-2 h-2 rounded-full bg-indigo-600 animate-ping"></span>
            <span>${customText || (currentLang === 'en' ? 'Reasoning and synthesizing legal answer...' : 'Đang suy luận và tổng hợp câu trả lời...')}</span>
        </div>
    `;
    container.appendChild(div);
    container.scrollTop = container.scrollHeight;
}

function removeTypingIndicator(id) {
    const el = document.getElementById(id);
    if (el) el.remove();
}

function toggleElement(id) {
    const el = document.getElementById(id);
    if (el) el.classList.toggle('hidden');
}

// ================= BỘ PHÂN TÍCH MARKDOWN THUẦN JAVASCRIPT =================
function formatMarkdown(raw) {
    if (!raw) return '';

    if (window.marked && typeof window.marked.parse === 'function') {
        try {
            return window.marked.parse(raw);
        } catch (e) {
            console.warn('Lỗi phân tích marked, dùng bộ phân tích nội bộ:', e);
        }
    }

    let text = escapeHtml(raw);

    text = text.replace(/^### (.*$)/gim, '<h4 class="font-bold text-slate-800 text-sm mt-3 mb-1.5">$1</h4>');
    text = text.replace(/^## (.*$)/gim, '<h3 class="font-bold text-slate-900 text-base mt-4 mb-2">$1</h3>');
    text = text.replace(/^# (.*$)/gim, '<h2 class="font-bold text-slate-900 text-lg mt-4 mb-2">$1</h2>');

    text = text.replace(/\*\*(.*?)\*\*/g, '<strong class="font-bold text-slate-900">$1</strong>');
    text = text.replace(/(^|[^\*])\*([^\*\n]+)\*(?!\*)/g, '$1<em class="italic text-slate-700">$2</em>');
    text = text.replace(/`([^`]+)`/g, '<code class="px-1.5 py-0.5 bg-slate-200 text-indigo-700 rounded text-xs font-mono">$1</code>');
    text = text.replace(/^\s*---\s*$/gm, '<hr class="my-3 border-slate-200">');

    const lines = text.split('\n');
    let inUl = false;
    let inOl = false;
    const htmlLines = [];

    for (let i = 0; i < lines.length; i++) {
        const line = lines[i];
        const trimmed = line.trim();

        const bulletMatch = trimmed.match(/^[\*\-\+]\s+(.*)$/);
        const numMatch = trimmed.match(/^(\d+)\.\s+(.*)$/);

        if (bulletMatch) {
            if (!inUl) {
                if (inOl) { htmlLines.push('</ol>'); inOl = false; }
                htmlLines.push('<ul class="list-disc pl-5 space-y-1 my-1.5">');
                inUl = true;
            }
            htmlLines.push(`<li class="leading-relaxed">${bulletMatch[1]}</li>`);
        } else if (numMatch) {
            if (!inOl) {
                if (inUl) { htmlLines.push('</ul>'); inUl = false; }
                htmlLines.push('<ol class="list-decimal pl-5 space-y-1 my-1.5">');
                inOl = true;
            }
            htmlLines.push(`<li class="leading-relaxed">${numMatch[2]}</li>`);
        } else {
            if (inUl) { htmlLines.push('</ul>'); inUl = false; }
            if (inOl) { htmlLines.push('</ol>'); inOl = false; }

            if (trimmed === '') {
                htmlLines.push('<div class="h-2"></div>');
            } else if (trimmed.startsWith('<h') || trimmed.startsWith('<hr')) {
                htmlLines.push(trimmed);
            } else {
                htmlLines.push(`<p class="leading-relaxed mb-1.5">${trimmed}</p>`);
            }
        }
    }
    if (inUl) htmlLines.push('</ul>');
    if (inOl) htmlLines.push('</ol>');

    return htmlLines.join('\n');
}

function escapeHtml(str) {
    if (!str) return '';
    return String(str)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#039;');
}

// ================= TAB 2: NẠP VĂN BẢN (UPLOAD) =================
let selectedFile = null;

function handleFileSelected(e) {
    const file = e.target && e.target.files ? e.target.files[0] : (e.dataTransfer && e.dataTransfer.files ? e.dataTransfer.files[0] : null);
    if (!file) return;
    selectedFile = file;
    const nameDisplay = document.getElementById('file-name-display');
    if (nameDisplay) nameDisplay.innerText = file.name + ' (' + (file.size / 1024).toFixed(1) + ' KB)';
    const btn = document.getElementById('upload-btn');
    if (btn) btn.disabled = false;
}

async function submitUpload(e) {
    if (e && e.preventDefault) e.preventDefault();
    if (!selectedFile) return;

    const btn = document.getElementById('upload-btn');
    btn.disabled = true;
    btn.innerText = currentLang === 'en' ? 'Uploading...' : 'Đang tải lên...';

    const container = document.getElementById('upload-result-container');
    const details = document.getElementById('upload-details');
    const badge = document.getElementById('upload-badge');

    container.classList.remove('hidden');
    badge.className = 'px-2.5 py-0.5 rounded-full text-xs font-semibold bg-amber-100 text-amber-800';
    badge.innerText = currentLang === 'en' ? 'Processing Celery Task' : 'Đang xử lý Celery Task';
    details.innerText = currentLang === 'en' ? 'Uploading file to server...' : 'Đang gửi file lên server...';

    const formData = new FormData();
    formData.append('file', selectedFile);

    try {
        const res = await fetch('/api/v1/documents/upload', {
            method: 'POST',
            body: formData
        });

        if (!res.ok) throw new Error('Upload thất bại (' + res.status + ')');
        const data = await res.json();
        const taskId = data.task_id;

        details.innerText = currentLang === 'en'
            ? 'File queued in doc_ingestion (Task ID: ' + taskId + '). Awaiting knowledge graph construction and indexing...'
            : 'File đã đưa vào hàng đợi doc_ingestion (Task ID: ' + taskId + '). Đang đợi biểu diễn đồ thị và indexing...';

        // Poll document task
        pollDocumentTask(taskId);

    } catch (err) {
        badge.className = 'px-2.5 py-0.5 rounded-full text-xs font-semibold bg-rose-100 text-rose-800';
        badge.innerText = currentLang === 'en' ? 'Upload Failed' : 'Lỗi upload';
        details.innerText = 'Lỗi: ' + err.message;
        btn.disabled = false;
        btn.innerText = currentLang === 'en' ? 'Start Document Ingestion' : 'Bắt đầu Nạp Tài liệu';
    }
}

function pollDocumentTask(taskId) {
    const timer = setInterval(async () => {
        try {
            const res = await fetch('/api/v1/documents/tasks/' + taskId);
            const task = await res.json();

            const badge = document.getElementById('upload-badge');
            const details = document.getElementById('upload-details');
            const btn = document.getElementById('upload-btn');

            if (task.state === 'SUCCESS') {
                clearInterval(timer);
                btn.disabled = false;
                btn.innerText = currentLang === 'en' ? 'Ingest Another Document' : 'Nạp thêm Tài liệu khác';
                badge.className = 'px-2.5 py-0.5 rounded-full text-xs font-semibold bg-emerald-100 text-emerald-800';
                badge.innerText = currentLang === 'en' ? 'Ingestion Completed' : 'Hoàn tất Ingestion';

                const r = task.result || {};
                details.innerHTML = `
Trạng thái: ${r.status || 'success'}
Tên tệp: ${r.file_name || ''}
Phân loại PhoBERT: Rank ${r.legal_rank || ''} (${r.label_name || ''})
Số chunk bóc tách: ${r.total_chunks || 0}
Elasticsearch indexed: ${r.elasticsearch_indexed || 0} bản ghi (BGE-M3 1024-dim)
NebulaGraph: ${JSON.stringify(r.graph_inserted || {}, null, 2)}
Thông điệp: ${r.message || ''}
                `;
            } else if (task.state === 'FAILURE') {
                clearInterval(timer);
                btn.disabled = false;
                btn.innerText = currentLang === 'en' ? 'Try Again' : 'Thử lại';
                badge.className = 'px-2.5 py-0.5 rounded-full text-xs font-semibold bg-rose-100 text-rose-800';
                badge.innerText = currentLang === 'en' ? 'Failed' : 'Thất bại';
                details.innerText = 'Lỗi: ' + (task.error || 'Unknown error');
            }
        } catch (e) {
            console.error('Doc polling error:', e);
        }
    }, 1500);
}

// ================= THANH TRA DỮ LIỆU THỰC TẾ (TAB 3: ELASTICSEARCH & NEBULAGRAPH) =================
async function fetchDatabaseInspection() {
    const timeEl = document.getElementById('data-updated-time');
    if (timeEl) timeEl.innerText = currentLang === 'en' ? 'Synchronizing...' : 'Đang đồng bộ...';
    try {
        const res = await fetch('/api/v1/system/inspection');
        if (!res.ok) throw new Error('HTTP ' + res.status);
        const data = await res.json();
        
        const es = data.elasticsearch || {};
        const nebula = data.nebulagraph || {};

        // Cập nhật Metrics
        const statEsTotal = document.getElementById('stat-es-total');
        if (statEsTotal) statEsTotal.innerText = (es.total_chunks !== undefined) ? es.total_chunks.toLocaleString('vi-VN') : '--';
        const statEsIndex = document.getElementById('stat-es-index');
        if (statEsIndex) statEsIndex.innerText = `Index: ${es.index_name || 'legal_chunks_v1'} (1024-dim)`;
        
        const statNebDocs = document.getElementById('stat-nebula-docs');
        if (statNebDocs) statNebDocs.innerText = (nebula.total_documents !== undefined) ? nebula.total_documents.toLocaleString('vi-VN') : '--';
        const statNebArticles = document.getElementById('stat-nebula-articles');
        if (statNebArticles) statNebArticles.innerText = (nebula.total_articles !== undefined) ? nebula.total_articles.toLocaleString('vi-VN') : '--';
        const statNebEdges = document.getElementById('stat-nebula-edges');
        if (statNebEdges) statNebEdges.innerText = (nebula.total_edges !== undefined) ? nebula.total_edges.toLocaleString('vi-VN') : '--';

        // Trạng thái Pills
        const esPill = document.getElementById('es-status-pill');
        if (esPill) {
            if (es.connected) {
                esPill.className = 'text-[11px] font-semibold px-2 py-0.5 rounded bg-emerald-100 text-emerald-800';
                esPill.innerText = currentLang === 'en' ? `Connected (${es.total_chunks || 0} chunks)` : `Đã kết nối (${es.total_chunks || 0} chunks)`;
            } else {
                esPill.className = 'text-[11px] font-semibold px-2 py-0.5 rounded bg-rose-100 text-rose-800';
                esPill.innerText = (currentLang === 'en' ? 'Disconnected: ' : 'Mất kết nối: ') + (es.error || '');
            }
        }

        const nebulaPill = document.getElementById('nebula-status-pill');
        if (nebulaPill) {
            if (nebula.connected) {
                nebulaPill.className = 'text-[11px] font-semibold px-2 py-0.5 rounded bg-emerald-100 text-emerald-800';
                nebulaPill.innerText = currentLang === 'en' ? `Connected (${nebula.space_name || 'legal_graph'})` : `Đã kết nối (${nebula.space_name || 'legal_graph'})`;
            } else {
                nebulaPill.className = 'text-[11px] font-semibold px-2 py-0.5 rounded bg-rose-100 text-rose-800';
                nebulaPill.innerText = (currentLang === 'en' ? 'Not Ready: ' : 'Chưa sẵn sàng: ') + (nebula.error || '');
            }
        }

        // Cập nhật thống kê các loại cạnh
        const ec = nebula.edge_counts || {};
        ['PART_OF', 'BASED_ON', 'GUIDES', 'AMENDS', 'REPLACES', 'REPEALS', 'REFERENCES'].forEach(k => {
            const el = document.getElementById('cnt-' + k);
            if (el) el.innerText = (ec[k] !== undefined) ? ec[k].toLocaleString('vi-VN') : '0';
        });

        // Hiển thị bảng văn bản Elasticsearch
        const esDocsTbody = document.getElementById('es-docs-tbody');
        if (esDocsTbody) {
            const esDocs = es.documents || [];
            if (esDocs.length === 0) {
                esDocsTbody.innerHTML = `<tr><td colspan="4" class="py-4 text-center text-slate-400 italic">${currentLang === 'en' ? 'No documents in Elasticsearch' : 'Chưa có tài liệu nào trong Elasticsearch'}</td></tr>`;
            } else {
                esDocsTbody.innerHTML = esDocs.map(d => `
                    <tr class="hover:bg-slate-50">
                        <td class="py-2.5 px-3 font-semibold text-slate-800">${escapeHtml(d.doc_name || '')}</td>
                        <td class="py-2.5 px-2"><span class="px-2 py-0.5 rounded bg-indigo-50 text-indigo-700 font-mono text-[11px]">Rank ${d.legal_rank || 0}</span></td>
                        <td class="py-2.5 px-2 text-right font-bold text-slate-700">${(d.chunk_count || 0).toLocaleString('vi-VN')}</td>
                        <td class="py-2.5 px-3 font-mono text-[11px] text-slate-500">${escapeHtml(d.content_hash || '--')}</td>
                    </tr>
                `).join('');
            }
        }

        // Hiển thị mẫu Chunks Elasticsearch
        const esSamplesList = document.getElementById('es-samples-list');
        if (esSamplesList) {
            const esSamples = es.sample_chunks || [];
            if (esSamples.length === 0) {
                esSamplesList.innerHTML = `<p class="text-slate-400 italic text-center py-4">${currentLang === 'en' ? 'No chunks available' : 'Chưa có chunks nào'}</p>`;
            } else {
                esSamplesList.innerHTML = esSamples.map(c => `
                    <div class="p-2.5 bg-slate-50 rounded-lg border border-slate-200 space-y-1">
                        <div class="flex items-center justify-between text-[11px]">
                            <span class="font-bold text-indigo-700">${escapeHtml(c.article_id || c.chunk_id || '')}</span>
                            <span class="text-slate-400 text-[10px]">${escapeHtml(c.doc_name || '')}</span>
                        </div>
                        <p class="text-slate-600 line-clamp-2 text-[11px] leading-relaxed">${escapeHtml(c.snippet || '')}</p>
                    </div>
                `).join('');
            }
        }

        // Hiển thị bảng văn bản NebulaGraph
        const nebulaDocsTbody = document.getElementById('nebula-docs-tbody');
        if (nebulaDocsTbody) {
            const nDocs = nebula.documents || [];
            if (nDocs.length === 0) {
                nebulaDocsTbody.innerHTML = `<tr><td colspan="4" class="py-4 text-center text-slate-400 italic">${currentLang === 'en' ? 'No document nodes in NebulaGraph' : 'Chưa có nút văn bản nào trong NebulaGraph'}</td></tr>`;
            } else {
                nebulaDocsTbody.innerHTML = nDocs.map(d => `
                    <tr class="hover:bg-slate-50">
                        <td class="py-2.5 px-3 font-mono font-semibold text-emerald-800 text-[11px]">${escapeHtml(d.doc_id || '')}</td>
                        <td class="py-2.5 px-3 text-slate-800">${escapeHtml(d.doc_name || '')}</td>
                        <td class="py-2.5 px-2"><span class="px-2 py-0.5 rounded bg-emerald-50 text-emerald-700 font-mono text-[11px]">Rank ${d.legal_rank || 0}</span></td>
                        <td class="py-2.5 px-3 text-slate-600 text-[11px]">${escapeHtml(currentLang === 'en' && d.issuer === 'Quốc hội / Cơ quan ban hành' ? 'National Assembly / Promulgating Authority' : (d.issuer || '--'))}</td>
                    </tr>
                `).join('');
            }
        }

        // Hiển thị mẫu các cạnh liên kết NebulaGraph
        const nebulaEdgesList = document.getElementById('nebula-edges-list');
        if (nebulaEdgesList) {
            const nEdges = nebula.sample_edges || [];
            if (nEdges.length === 0) {
                nebulaEdgesList.innerHTML = `<p class="text-slate-400 italic text-center py-4">${currentLang === 'en' ? 'No relational edges created' : 'Chưa có cạnh quan hệ nào được tạo'}</p>`;
            } else {
                nebulaEdgesList.innerHTML = nEdges.map(e => `
                    <div class="p-2.5 bg-slate-50 rounded-lg border border-slate-200 space-y-1 font-mono text-[11px]">
                        <div class="flex items-center space-x-1.5 flex-wrap">
                            <span class="font-semibold text-slate-800">${escapeHtml(e.from_id || '')}</span>
                            <span class="px-1.5 py-0.5 rounded bg-indigo-100 text-indigo-700 font-bold text-[10px]">${escapeHtml(e.edge_type || '')}</span>
                            <span class="font-semibold text-slate-800">${escapeHtml(e.to_id || '')}</span>
                        </div>
                        ${e.detail ? `<p class="text-slate-500 font-sans text-[11px]">${escapeHtml(currentLang === 'en' && e.detail === 'Điều thuộc văn bản' ? 'Article belongs to document' : e.detail)}</p>` : ''}
                    </div>
                `).join('');
            }
        }

        const now = new Date();
        if (timeEl) {
            timeEl.innerText = (currentLang === 'en' ? 'Updated at: ' : 'Cập nhật lúc: ') + now.toLocaleTimeString(currentLang === 'en' ? 'en-US' : 'vi-VN');
        }

    } catch (err) {
        console.error('Lỗi nạp dữ liệu thanh tra:', err);
        if (timeEl) {
            timeEl.innerText = (currentLang === 'en' ? 'Sync error: ' : 'Lỗi đồng bộ: ') + err.message;
        }
    }
}

// ================= KIỂM THỬ HÀNG LOẠT (TAB 4: EVALUATION & BENCHMARK) =================
let currentEvalDatasetPath = 'test/qa_test.json';
let selectedEvalLaw = 'ALL';
let evalSampleSize = 10;
let currentEvalTaskId = null;
let evalPollTimer = null;
let evalCurrentResults = [];
let evalFilterType = 'all';

async function fetchEvaluationSummary(customPath) {
    if (customPath) currentEvalDatasetPath = customPath;
    const infoEl = document.getElementById('eval-dataset-info');
    if (infoEl) infoEl.innerText = 'Đang tải thông tin dataset...';

    try {
        const url = '/api/v1/evaluation/summary?path=' + encodeURIComponent(currentEvalDatasetPath);
        const res = await fetch(url);
        if (!res.ok) throw new Error('HTTP ' + res.status);
        const data = await res.json();
        const summary = data.summary || {};
        const total = summary.total_samples || 0;
        const laws = summary.laws || [];

        if (infoEl) {
            infoEl.innerText = `Dataset: ${summary.dataset_path || currentEvalDatasetPath} (${total.toLocaleString('vi-VN')} câu hỏi)`;
        }

        // Render Law Selection Cards Grid
        const grid = document.getElementById('eval-laws-grid');
        if (!grid) return;

        const allCardActive = (selectedEvalLaw === 'ALL');
        let html = `
            <div onclick="selectEvalLaw('ALL')" class="cursor-pointer p-4 rounded-xl border transition text-center ${allCardActive ? 'bg-indigo-50 border-indigo-500 shadow-sm ring-2 ring-indigo-200' : 'bg-white border-slate-200 hover:border-indigo-300 shadow-2xs'}">
                <span class="text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded-full ${allCardActive ? 'bg-indigo-600 text-white' : 'bg-slate-100 text-slate-600'}">
                    ${allCardActive ? 'Đang chọn' : 'Toàn bộ'}
                </span>
                <h4 class="font-bold text-xs text-slate-800 mt-2 line-clamp-1">Tất cả Bộ luật</h4>
                <p class="text-lg font-bold text-indigo-600 mt-1">${total.toLocaleString('vi-VN')}</p>
                <p class="text-[10px] text-slate-400">câu hỏi tổng hợp</p>
            </div>
        `;

        laws.forEach(l => {
            const isActive = (selectedEvalLaw === l.name);
            html += `
                <div onclick="selectEvalLaw('${escapeHtml(l.name)}')" class="cursor-pointer p-4 rounded-xl border transition text-center ${isActive ? 'bg-indigo-50 border-indigo-500 shadow-sm ring-2 ring-indigo-200' : 'bg-white border-slate-200 hover:border-indigo-300 shadow-2xs'}">
                    <span class="text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded-full ${isActive ? 'bg-indigo-600 text-white' : 'bg-slate-100 text-slate-600'}">
                        ${isActive ? 'Đang chọn' : 'Bộ luật'}
                    </span>
                    <h4 class="font-bold text-xs text-slate-800 mt-2 line-clamp-2 title='${escapeHtml(l.name)}'">${escapeHtml(l.name)}</h4>
                    <p class="text-lg font-bold text-indigo-600 mt-1">${l.count.toLocaleString('vi-VN')}</p>
                    <p class="text-[10px] text-slate-400">câu hỏi tình huống</p>
                </div>
            `;
        });

        grid.innerHTML = html;

    } catch (err) {
        console.error('Lỗi nạp summary dataset:', err);
        if (infoEl) infoEl.innerText = 'Lỗi nạp dataset: ' + err.message;
    }
}

function selectEvalLaw(lawName) {
    selectedEvalLaw = lawName;
    fetchEvaluationSummary();
}

function setEvalSampleSize(size) {
    evalSampleSize = size;
    const group = document.getElementById('eval-sample-size-group');
    if (!group) return;
    group.querySelectorAll('button').forEach(btn => {
        const btnSize = parseInt(btn.getAttribute('data-size'));
        if (btnSize === size) {
            btn.className = 'px-3 py-1 text-xs font-semibold rounded-md transition bg-white text-indigo-700 shadow-sm';
        } else {
            btn.className = 'px-3 py-1 text-xs font-semibold rounded-md transition text-slate-600 hover:text-slate-900';
        }
    });
}

async function startEvaluation() {
    const startBtn = document.getElementById('eval-start-btn');
    const stopBtn = document.getElementById('eval-stop-btn');
    const exportBtn = document.getElementById('eval-export-btn');
    const progressContainer = document.getElementById('eval-progress-container');
    const progressBar = document.getElementById('eval-progress-bar');
    const progressStatus = document.getElementById('eval-progress-status');
    const progressCount = document.getElementById('eval-progress-count');

    const aiGenCheckbox = document.getElementById('eval-ai-gen-checkbox');
    const enableAi = aiGenCheckbox ? aiGenCheckbox.checked : false;

    // Reset giao diện bảng và chỉ số
    evalCurrentResults = [];
    document.getElementById('stat-eval-hit-rate').innerText = '0.0%';
    document.getElementById('stat-eval-doc-rate').innerText = '0.0%';
    document.getElementById('stat-eval-exact-count').innerText = '0';
    document.getElementById('stat-eval-avg-latency').innerText = '0.0s';
    document.getElementById('eval-results-count-pill').innerText = '0 mẫu';

    const tbody = document.getElementById('eval-results-tbody');
    tbody.innerHTML = '<tr><td colspan="7" class="py-8 text-center text-slate-400 italic">Đang khởi động tiến trình kiểm thử...</td></tr>';

    startBtn.disabled = true;
    startBtn.classList.add('opacity-50');
    stopBtn.classList.remove('hidden');
    exportBtn.classList.add('hidden');
    progressContainer.classList.remove('hidden');
    progressBar.style.width = '0%';
    progressStatus.innerText = 'Đang khởi chạy pipeline kiểm thử...';
    progressCount.innerText = '0 / --';

    try {
        const res = await fetch('/api/v1/evaluation/run', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                dataset_path: currentEvalDatasetPath,
                selected_law: selectedEvalLaw,
                limit_samples: evalSampleSize,
                enable_ai_generator: enableAi
            })
        });

        if (!res.ok) {
            const errData = await res.json();
            throw new Error(errData.detail || 'HTTP ' + res.status);
        }

        const data = await res.json();
        currentEvalTaskId = data.task_id;
        pollEvaluationTask(currentEvalTaskId);

    } catch (err) {
        alert('Lỗi bắt đầu kiểm thử: ' + err.message);
        startBtn.disabled = false;
        startBtn.classList.remove('opacity-50');
        stopBtn.classList.add('hidden');
        progressContainer.classList.add('hidden');
    }
}

async function stopEvaluation() {
    if (!currentEvalTaskId) return;
    try {
        await fetch(`/api/v1/evaluation/tasks/${currentEvalTaskId}/stop`, {method: 'POST'});
        document.getElementById('eval-progress-status').innerText = 'Đã gửi lệnh dừng kiểm thử.';
    } catch (err) {
        console.error('Lỗi dừng kiểm thử:', err);
    }
}

function pollEvaluationTask(taskId) {
    if (evalPollTimer) clearInterval(evalPollTimer);

    evalPollTimer = setInterval(async () => {
        try {
            const res = await fetch(`/api/v1/evaluation/tasks/${taskId}`);
            if (!res.ok) return;
            const task = await res.json();

            const completed = task.completed_samples || 0;
            const total = task.total_samples || 1;
            const pct = Math.min(100, Math.round((completed / total) * 100));

            // Cập nhật Progress Bar
            const progressBar = document.getElementById('eval-progress-bar');
            const progressStatus = document.getElementById('eval-progress-status');
            const progressCount = document.getElementById('eval-progress-count');

            if (progressBar) progressBar.style.width = pct + '%';
            if (progressCount) progressCount.innerText = `${completed} / ${total} câu (${pct}%)`;

            // Cập nhật Metrics Cards
            document.getElementById('stat-eval-hit-rate').innerText = (task.hit_rate !== undefined) ? `${task.hit_rate}%` : '--%';
            document.getElementById('stat-eval-hit-count').innerText = `${task.article_hit_count || 0} / ${completed} câu trúng điều`;

            document.getElementById('stat-eval-doc-rate').innerText = (task.doc_rate !== undefined) ? `${task.doc_rate}%` : '--%';
            document.getElementById('stat-eval-doc-count').innerText = `${task.doc_hit_count || 0} / ${completed} câu trúng bộ luật`;

            document.getElementById('stat-eval-exact-count').innerText = task.exact_match_count || 0;
            document.getElementById('stat-eval-avg-latency').innerText = `${task.average_latency || 0}s`;

            // Cập nhật kết quả chi tiết
            evalCurrentResults = task.results || [];
            document.getElementById('eval-results-count-pill').innerText = `${evalCurrentResults.length} mẫu`;
            renderEvalTable();

            if (task.status === 'RUNNING') {
                if (progressStatus) progressStatus.innerText = `Đang kiểm thử (${completed}/${total})...`;
            } else {
                // Đã kết thúc (COMPLETED, STOPPED, FAILED)
                clearInterval(evalPollTimer);
                evalPollTimer = null;

                const startBtn = document.getElementById('eval-start-btn');
                const stopBtn = document.getElementById('eval-stop-btn');
                const exportBtn = document.getElementById('eval-export-btn');

                if (startBtn) {
                    startBtn.disabled = false;
                    startBtn.classList.remove('opacity-50');
                }
                if (stopBtn) stopBtn.classList.add('hidden');
                if (exportBtn) exportBtn.classList.remove('hidden');

                if (task.status === 'COMPLETED') {
                    if (progressStatus) progressStatus.innerText = `Hoàn tất kiểm thử ${completed}/${total} câu hỏi!`;
                } else if (task.status === 'STOPPED') {
                    if (progressStatus) progressStatus.innerText = `Kiểm thử đã dừng lại tại câu ${completed}/${total}.`;
                } else if (task.status === 'FAILED') {
                    if (progressStatus) progressStatus.innerText = `Kiểm thử thất bại: ${task.error || ''}`;
                }
            }

        } catch (e) {
            console.error('Lỗi polling evaluation task:', e);
        }
    }, 2000);
}

function filterEvalResults(type) {
    evalFilterType = type;
    ['all', 'hit', 'missed'].forEach(t => {
        const btn = document.getElementById('filter-eval-' + t);
        if (!btn) return;
        if (t === type) {
            btn.className = 'px-2.5 py-1 rounded-md font-semibold bg-indigo-50 text-indigo-700 border border-indigo-200';
        } else {
            btn.className = 'px-2.5 py-1 rounded-md text-slate-600 hover:bg-slate-100';
        }
    });
    renderEvalTable();
}

function renderEvalTable() {
    const tbody = document.getElementById('eval-results-tbody');
    if (!tbody) return;

    if (!evalCurrentResults || evalCurrentResults.length === 0) {
        tbody.innerHTML = '<tr><td colspan="7" class="py-8 text-center text-slate-400 italic">Chưa có kết quả.</td></tr>';
        return;
    }

    let items = evalCurrentResults;
    if (evalFilterType === 'hit') {
        items = evalCurrentResults.filter(r => r.article_hit);
    } else if (evalFilterType === 'missed') {
        items = evalCurrentResults.filter(r => !r.article_hit);
    }

    if (items.length === 0) {
        tbody.innerHTML = '<tr><td colspan="7" class="py-6 text-center text-slate-400 italic">Không có mẫu nào trong bộ lọc này.</td></tr>';
        return;
    }

    tbody.innerHTML = items.map(item => {
        let badgeHtml = '';
        if (item.exact_match) {
            badgeHtml = '<span class="px-2 py-0.5 rounded text-[11px] font-bold bg-emerald-100 text-emerald-800 border border-emerald-200">ĐẠT (Khớp cả 2)</span>';
        } else if (item.article_hit) {
            badgeHtml = '<span class="px-2 py-0.5 rounded text-[11px] font-bold bg-blue-100 text-blue-800 border border-blue-200">ĐẠT (Khớp Điều)</span>';
        } else if (item.doc_hit) {
            badgeHtml = '<span class="px-2 py-0.5 rounded text-[11px] font-bold bg-amber-100 text-amber-800 border border-amber-200">GẦN ĐÚNG (Luật)</span>';
        } else {
            badgeHtml = '<span class="px-2 py-0.5 rounded text-[11px] font-bold bg-rose-100 text-rose-800 border border-rose-200">CHƯA ĐẠT</span>';
        }

        // Tóm tắt Top Điều luật truy xuất được + trích đoạn nội dung điều #1
        let retrievalsHtml = '<span class="text-slate-400 italic">Không tìm thấy</span>';
        if (item.top_retrievals && item.top_retrievals.length > 0) {
            const top1 = item.top_retrievals[0];
            const previewText = top1.content ? `<p class="text-[10px] text-slate-500 line-clamp-2 mt-1 leading-relaxed">${escapeHtml(top1.content)}</p>` : '';
            const itemsList = item.top_retrievals.slice(0, 3).map(t => {
                const matchClass = t.is_article_match ? 'text-emerald-700 font-bold bg-emerald-50 px-1 rounded' : 'text-slate-700';
                return `<div class="truncate ${matchClass}">• ${escapeHtml(t.article_id || '--')} (${escapeHtml(t.doc_name || '')}) [${t.rerank_score}]</div>`;
            }).join('');
            const graphRelCount = (item.graph_relations || []).length;
            const graphWarnCount = (item.graph_warnings || []).length;
            const graphBadge = `<div class="mt-1 text-[10px] text-indigo-600 font-medium">GraphRAG: ${graphRelCount} quan hệ${graphWarnCount > 0 ? `, ${graphWarnCount} cảnh báo` : ''}</div>`;
            retrievalsHtml = itemsList + previewText + graphBadge;
        }

        return `
            <tr class="hover:bg-slate-50">
                <td class="py-2.5 px-3 font-mono text-center text-slate-400">${item.index}</td>
                <td class="py-2.5 px-3">
                    <p class="font-medium text-slate-800 line-clamp-2">${escapeHtml(item.question)}</p>
                </td>
                <td class="py-2.5 px-3">
                    <div class="font-bold text-indigo-700">${escapeHtml(item.expected_article || '')}</div>
                    <div class="text-[10px] text-slate-400 truncate max-w-[140px]">${escapeHtml(item.expected_law || '')}</div>
                </td>
                <td class="py-2.5 px-3 text-[11px] max-w-[200px]">
                    ${retrievalsHtml}
                </td>
                <td class="py-2.5 px-2 text-center">
                    ${badgeHtml}
                </td>
                <td class="py-2.5 px-2 text-center font-mono text-[11px] text-slate-500">
                    ${item.latency_sec}s
                </td>
                <td class="py-2.5 px-2 text-center">
                    <button onclick="openEvalModal(${item.index - 1})" class="text-indigo-600 hover:text-indigo-800 font-semibold text-[11px] underline">
                        Xem
                    </button>
                </td>
            </tr>
        `;
    }).join('');
}

function openEvalModal(idx) {
    const item = evalCurrentResults[idx];
    if (!item) return;

    const modal = document.getElementById('eval-modal');
    const title = document.getElementById('eval-modal-title');
    const body = document.getElementById('eval-modal-body');

    title.innerText = `Chi tiết Mẫu #${item.index}: ${item.expected_law} - ${item.expected_article}`;

    let topRetrievalsList = '<p class="text-slate-400 italic">Không có điều khoản nào được truy xuất.</p>';
    if (item.top_retrievals && item.top_retrievals.length > 0) {
        topRetrievalsList = item.top_retrievals.map((t, rIdx) => `
            <div class="p-3 rounded-lg border ${t.is_article_match ? 'bg-emerald-50 border-emerald-200' : 'bg-slate-50 border-slate-200'} space-y-1.5">
                <div class="flex items-center justify-between text-xs">
                    <span class="font-bold ${t.is_article_match ? 'text-emerald-800' : 'text-slate-800'}">#${rIdx + 1} - ${escapeHtml(t.article_id || '--')}</span>
                    <span class="font-mono text-[11px] text-slate-500">Điểm Rerank: ${t.rerank_score}</span>
                </div>
                <div class="text-[11px] text-slate-500 font-medium">${escapeHtml(t.doc_name || '')}</div>
                ${t.content ? `<div class="text-[11px] text-slate-700 leading-relaxed whitespace-pre-wrap bg-white/80 p-2 rounded border border-slate-200/70 max-h-40 overflow-y-auto chat-scroll">${escapeHtml(t.content)}</div>` : '<div class="text-[11px] text-slate-400 italic">Không có nội dung chi tiết.</div>'}
            </div>
        `).join('');
    }

    const graphWarnings = item.graph_warnings || [];
    const graphRelations = item.graph_relations || [];
    let graphHtml = '<p class="text-[11px] text-slate-500 italic">Đã truy vấn NebulaGraph (không phát hiện cảnh báo hiệu lực hay liên kết sửa đổi/thay thế/hướng dẫn liên văn bản cho các điều này).</p>';
    if (graphWarnings.length > 0 || graphRelations.length > 0) {
        graphHtml = `
            ${graphWarnings.length > 0 ? `<div class="space-y-1 mb-2">${graphWarnings.map(w => `<div class="p-2 bg-amber-50 border border-amber-200 rounded text-[11px] text-amber-800 font-medium">${escapeHtml(w)}</div>`).join('')}</div>` : ''}
            ${graphRelations.length > 0 ? `<div class="space-y-1">${graphRelations.map(r => `<div class="p-2 bg-slate-50 border border-slate-200 rounded font-mono text-[11px] text-slate-700">[${escapeHtml(r.level || '')}] ${escapeHtml(r.from || '')} --(${escapeHtml(r.edge_type || '')})--> ${escapeHtml(r.to || '')}${r.detail ? ` | ${escapeHtml(r.detail)}` : ''}</div>`).join('')}</div>` : ''}
        `;
    }

    body.innerHTML = `
        <div class="space-y-1">
            <h4 class="font-bold text-slate-800 text-xs">1. Câu hỏi Tình huống (Question):</h4>
            <div class="p-3 bg-slate-50 rounded-lg border border-slate-200 text-slate-800 leading-relaxed font-medium">
                ${escapeHtml(item.question)}
            </div>
            ${item.search_query ? `<div class="text-[11px] text-slate-500 pt-1">Truy vấn chuẩn hóa (Rewriter): <span class="italic text-slate-700">${escapeHtml(item.search_query)}</span></div>` : ''}
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div class="space-y-1">
                <h4 class="font-bold text-slate-800 text-xs">2. Điều luật Chuẩn (Ground Truth):</h4>
                <div class="p-3 bg-indigo-50/50 rounded-lg border border-indigo-100 space-y-1.5">
                    <p class="font-bold text-indigo-900">${escapeHtml(item.expected_article)} - ${escapeHtml(item.expected_law)}</p>
                    <p class="text-[11px] text-slate-700 leading-relaxed whitespace-pre-wrap max-h-64 overflow-y-auto chat-scroll">${escapeHtml(item.expected_content || '')}</p>
                </div>
            </div>

            <div class="space-y-1">
                <h4 class="font-bold text-slate-800 text-xs">3. Nội dung Điều luật RAG Truy xuất (Top ${item.top_retrievals ? item.top_retrievals.length : 0} Chunks):</h4>
                <div class="space-y-2 max-h-72 overflow-y-auto chat-scroll pr-1">
                    ${topRetrievalsList}
                </div>
            </div>
        </div>

        <div class="space-y-1">
            <h4 class="font-bold text-slate-800 text-xs">4. Kết quả truy xuất Đồ thị NebulaGraph (GraphRAG):</h4>
            <div class="p-3 bg-white rounded-lg border border-slate-200">
                ${graphHtml}
            </div>
        </div>

        ${item.ai_answer ? `
            <div class="space-y-1">
                <h4 class="font-bold text-slate-800 text-xs">5. Câu trả lời AI Tạo ra (Generated Response):</h4>
                <div class="p-3 bg-slate-50 rounded-lg border border-slate-200 text-slate-800 leading-relaxed whitespace-pre-wrap max-h-48 overflow-y-auto chat-scroll">
                    ${escapeHtml(item.ai_answer)}
                </div>
            </div>
        ` : ''}

        <div class="flex items-center justify-between text-xs pt-2 border-t border-slate-100">
            <span class="font-bold">Đánh giá kết quả: ${item.status_label}</span>
            <span class="text-slate-500 font-mono">Thời gian xử lý: ${item.latency_sec} giây</span>
        </div>
    `;

    modal.classList.remove('hidden');
}

function closeEvalModal() {
    const modal = document.getElementById('eval-modal');
    if (modal) modal.classList.add('hidden');
}

function exportEvaluationResults() {
    if (!evalCurrentResults || evalCurrentResults.length === 0) {
        alert('Chưa có kết quả để xuất.');
        return;
    }
    const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(evalCurrentResults, null, 2));
    const dlAnchorElem = document.createElement('a');
    dlAnchorElem.setAttribute("href", dataStr);
    dlAnchorElem.setAttribute("download", `benchmark_results_${selectedEvalLaw.replace(/\s+/g, '_')}_${Date.now()}.json`);
    dlAnchorElem.click();
}

async function handleEvalFileSelected(event) {
    const file = event.target.files ? event.target.files[0] : null;
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);

    try {
        const res = await fetch('/api/v1/evaluation/upload', {
            method: 'POST',
            body: formData
        });
        if (!res.ok) throw new Error('HTTP ' + res.status);
        const data = await res.json();
        alert(`Đã nạp tệp dataset: ${data.file_name} (${data.summary?.total_samples || 0} câu hỏi).`);
        fetchEvaluationSummary(data.saved_path);
    } catch (err) {
        alert('Lỗi tải tệp dataset: ' + err.message);
    }
}

// Khởi chạy khi tài liệu tải xong
document.addEventListener('DOMContentLoaded', () => {
    initAutoResizeTextarea();
    setLanguage(currentLang);
});

