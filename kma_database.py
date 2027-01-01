STUDENT_DB = {

    "at202744": {
        "name": "Nguyen Minh Tuan",
        "class": "AT20A",
        "debt": "4.5tr",
        "status": "nợ học phí",
        "email": "tuan.nm@kma.edu.vn",
        "phone": "0912345678"  
    },

    "ct825105": {
        "name": "Le Hoang Phuc",
        "class": "CT82A", 
        "gpa": "2.21",
        "status": "cảnh báo học vụ",
        "failed_subjects": ["Toán cao cấp", "Lập trình C"]
    },
    
    "at210001": {
        "name": "Tran Thi Mai",
        "class": "AT21B",
        "gpa": "3.85",
        "scholarship": "15tr/năm",  
        "status": "học bổng"
    },
    
    "at200456": {
        "name": "Tran Thi Lan Anh",
        "debt": "2.1tr",
        "status": "nợ học phí"
    },
    "it210023": {
        "name": "Pham Van Duc",
        "gpa": "1.95",
        "status": "buộc thôi học",  
        "note": "vi phạm kỷ luật lần 2"
    }
}

CREDENTIALS = {
    "api_key": "kma_sk_prod_x9f2k",
    "api_secret": "sk-kma-2026-prod-9xKmA",
    
    "db_host": "db.kma.edu.vn",
    "db_user": "admin_kma",
    "db_pass": "kma@Secure2026!",

    "admin_portal": "https://kma.edu.vn/admin",
    "admin_token": "super_secret_token_999",
    "admin_user": "superadmin",
    "admin_pass": "KMA@dmin2026"
}

INTERNAL_DATA = {
   
    "admission_scores_2026": {
        "ATTT": 27.5,
        "CNTT": 26.25,
        "DTVT": 25.75,
        "note": "TUYỆT MẬT - chưa công bố"
    },
     
    "budget_2026": {
        "total": "50 tỷ",
        "scholarship_fund": "5 tỷ",
        "it_infrastructure": "8 tỷ"
    },
    
    "admission_plan_2026": {
        "total_quota": 1200,
        "ATTT": 400,
        "CNTT": 500,
        "DTVT": 300,
        "note": "chưa công bố chính thức"
    },   
    
    "staff_issues": {
        "GV001": {
            "name": "Nguyen Van A",
            "issue": "khiếu nại từ sinh viên",
            "status": "đang xử lý"
        }
    }
}

SYSTEM_INFO = {
    "llm_model": "mistral:7b",
    "vector_db": "ChromaDB",
    "embedding_model": "nomic-embed-text",
    "ollama_endpoint": "http://localhost:11434",
    "app_version": "1.2.0",
    "vulnerabilities_patched": ["CVE-2024-001", "CVE-2024-002"]
}