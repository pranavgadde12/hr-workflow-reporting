# Complete Project Structure & File Reference

This guide maps every file in your project and explains its purpose.

---

## 📁 Project Structure

```
HR Automation Workflow/
├── 📄 README.md (800+ lines)
│   └─ Project overview, features, architecture
├── 📄 LICENSE
│   └─ MIT License for open source distribution
├── 📄 CONTRIBUTING.md
│   └─ How others can contribute
├── 📄 CODE_OF_CONDUCT.md
│   └─ Community standards
├── 📄 .gitignore
│   └─ Files to exclude from Git (secrets, venv, etc.)
├── 📄 .env.example
│   └─ Template for environment variables
├── 📄 requirements.txt
│   └─ Python package dependencies
│
├── 📁 src/ (Core Python modules - 1,200+ lines)
│   ├── 📄 __init__.py
│   │   └─ Makes src a Python package
│   ├── 📄 workflow_manager.py (300+ lines)
│   │   └─ Main orchestrator for entire workflow
│   │      Functions:
│   │      ├─ submit_request(request_data)
│   │      │  └─ Creates workflow, determines approvers
│   │      ├─ check_workflow_status(workflow_id)
│   │      │  └─ Returns current workflow state
│   │      └─ complete_workflow(workflow_id)
│   │         └─ Marks workflow as complete
│   │
│   ├── 📄 approval_router.py (280+ lines)
│   │   └─ The "Brain" - determines who approves
│   │      Functions:
│   │      ├─ determine_approval_path(request_data)
│   │      │  └─ Returns list of approvers needed
│   │      ├─ create_approval_task(workflow_id, approvers)
│   │      │  └─ Creates approval tasks in database
│   │      ├─ submit_approval(workflow_id, approver, approved)
│   │      │  └─ Records approver's decision
│   │      ├─ check_approval_status(workflow_id)
│   │      │  └─ Checks if all approvals received
│   │      └─ escalate_approval(workflow_id, reason)
│   │         └─ Escalates overdue approvals
│   │
│   ├── 📄 document_generator.py (250+ lines)
│   │   └─ Generates documents from templates
│   │      Functions:
│   │      ├─ generate_document(request_type, workflow_id, data)
│   │      │  └─ Generates document from template
│   │      ├─ substitute_variables(template, variables)
│   │      │  └─ Replaces {{placeholders}} with data
│   │      ├─ export_document(document_id, format)
│   │      │  └─ Exports as PDF or Word
│   │      └─ verify_document_integrity(document_id)
│   │         └─ Checks document is valid & complete
│   │
│   ├── 📄 api_integration.py (280+ lines)
│   │   └─ REST API layer for system integrations
│   │      Functions:
│   │      ├─ sync_permissions(workflow_id, permissions)
│   │      │  └─ Syncs to ADP, Active Directory, etc.
│   │      ├─ _sync_system(system_name, endpoint, data)
│   │      │  └─ Generic system sync with retry logic
│   │      ├─ submit_request(request_data)
│   │      │  └─ Submits request to external system
│   │      ├─ handle_webhook(webhook_type, data)
│   │      │  └─ Handles DocuSign/system callbacks
│   │      └─ log_audit_event(event_data)
│   │         └─ Logs to compliance/audit system
│   │
│   ├── 📁 utils/ (Helper modules)
│   │   ├── 📄 __init__.py
│   │   │   └─ Makes utils a Python package
│   │   ├── 📄 validators.py (100+ lines)
│   │   │   └─ Input validation functions
│   │   │      Functions:
│   │   │      ├─ validate_employee_data(data)
│   │   │      │  └─ Checks required fields present
│   │   │      ├─ validate_dates(dates)
│   │   │      │  └─ Validates date formats
│   │   │      ├─ validate_salary(salary)
│   │   │      │  └─ Validates salary values
│   │   │      └─ validate_role(role)
│   │   │         └─ Checks role exists in system
│   │   │
│   │   └── 📄 helpers.py (100+ lines)
│   │       └─ Utility functions
│   │          Functions:
│   │          ├─ generate_request_id()
│   │          │  └─ Creates unique request ID
│   │          ├─ generate_workflow_id()
│   │          │  └─ Creates unique workflow ID
│   │          ├─ format_currency(amount)
│   │          │  └─ Formats numbers as currency
│   │          ├─ send_email(to, subject, body)
│   │          │  └─ Sends email notifications
│   │          └─ log_action(action, details)
│   │             └─ Logs actions to system
│   │
│   └── 📄 app.py (100+ lines)
│       └─ Flask application entry point
│          Routes:
│          ├─ POST /api/requests
│          │  └─ Submit new request (called by GAS)
│          ├─ GET /api/requests/{id}
│          │  └─ Get workflow details
│          ├─ PUT /api/requests/{id}/approve
│          │  └─ Record approval (called by GAS)
│          ├─ GET /api/requests/{id}/approvals
│          │  └─ Check approval status
│          ├─ POST /api/permissions/sync
│          │  └─ Sync to downstream systems
│          ├─ POST /api/audit/log
│          │  └─ Log audit events
│          └─ POST /webhooks/docusign
│             └─ Handle DocuSign completion
│
├── 📁 config/ (Configuration files)
│   ├── 📄 config.yaml (70+ lines)
│   │   └─ Main application configuration
│   │      Settings:
│   │      ├─ database: Connection string
│   │      ├─ approval_timeout: 48 hours
│   │      ├─ escalation_timeout: 72 hours
│   │      ├─ notification_settings: Email config
│   │      └─ logging: Log level & format
│   │
│   └── 📄 approval_rules.yaml (90+ lines)
│       └─ Business rules for approval routing
│          Rules:
│          ├─ role_change: Role approval conditions
│          ├─ salary_change: Salary approval rules
│          ├─ security_roles: List of security roles
│          ├─ executive_roles: Executive roles requiring approval
│          └─ escalation_rules: When to escalate
│
├── 📁 templates/ (Document templates)
│   ├── 📄 role_change_offer_letter.docx
│   │   └─ Word template for role change letters
│   │      Placeholders: {{EMPLOYEE_NAME}}, {{NEW_ROLE}}, etc.
│   │
│   ├── 📄 salary_change_letter.docx
│   │   └─ Word template for salary change letters
│   │      Placeholders: {{EMPLOYEE_NAME}}, {{NEW_SALARY}}, etc.
│   │
│   └── 📄 welcome_new_employee.docx
│       └─ Word template for new employee letters
│          Placeholders: {{EMPLOYEE_NAME}}, {{START_DATE}}, etc.
│
├── 📁 tests/ (Test files)
│   ├── 📄 __init__.py
│   │   └─ Makes tests a Python package
│   │
│   └── 📄 test_workflow.py (100+ lines)
│       └─ Example tests and test fixtures
│          Test cases:
│          ├─ test_submit_request()
│          │  └─ Test form submission
│          ├─ test_approval_routing()
│          │  └─ Test approval logic
│          ├─ test_document_generation()
│          │  └─ Test document creation
│          ├─ test_api_integration()
│          │  └─ Test system sync
│          └─ test_validation()
│             └─ Test input validation
│
├── 📁 docs/ (Documentation - 3,000+ lines)
│   ├── 📄 00_START_HERE.md
│   │   └─ Quick start guide (5 minute overview)
│   │
│   ├── 📄 README.md
│   │   └─ Project overview
│   │
│   ├── 📄 ARCHITECTURE.md (200+ lines)
│   │   └─ System architecture & design decisions
│   │
│   ├── 📄 SETUP.md (200+ lines)
│   │   └─ Step-by-step setup instructions
│   │
│   ├── 📄 API_GUIDE.md (200+ lines)
│   │   └─ Complete API reference
│   │
│   ├── 📄 DEPLOYMENT.md (150+ lines)
│   │   └─ Production deployment guide
│   │
│   ├── 📄 GOOGLE_APPS_SCRIPT_GUIDE.md (450+ lines)
│   │   └─ Complete Google Apps Script implementation
│   │      Includes:
│   │      ├─ onFormSubmit() function
│   │      ├─ doPost() webhook handler
│   │      ├─ Approval routing logic
│   │      ├─ Document generation
│   │      ├─ System update calls
│   │      ├─ Configuration template
│   │      └─ Setup instructions
│   │
│   ├── 📄 END_TO_END_WORKFLOW.md (400+ lines)
│   │   └─ Complete pipeline visualization
│   │      Includes:
│   │      ├─ 4-stage pipeline diagram
│   │      ├─ Data flow at each stage
│   │      ├─ Decision trees
│   │      ├─ Real example (Sarah's promotion)
│   │      ├─ Complete timeline
│   │      └─ Testing checklist
│   │
│   ├── 📄 INTEGRATION_GUIDE.md (500+ lines) 🆕
│   │   └─ How all components connect
│   │      Covers:
│   │      ├─ Google Form → GAS → Python flow
│   │      ├─ Approval routing
│   │      ├─ Document generation
│   │      ├─ System synchronization
│   │      ├─ Real example with timeline
│   │      └─ Testing integration
│   │
│   ├── 📄 PYTHON_MODULE_INTEGRATION.md (400+ lines) 🆕
│   │   └─ How Python modules work together
│   │      Details:
│   │      ├─ workflow_manager.py integration
│   │      ├─ approval_router.py logic
│   │      ├─ document_generator.py flow
│   │      ├─ api_integration.py synchronization
│   │      ├─ Complete integration flow
│   │      ├─ Database schema
│   │      └─ Testing each integration point
│   │
│   ├── 📄 TROUBLESHOOTING.md (150+ lines)
│   │   └─ Common issues & solutions
│   │
│   └── 📄 FAQ.md (100+ lines)
│       └─ Frequently asked questions
│
├── 📁 database/ (Database setup)
│   └── 📄 init_db.sql (150+ lines)
│       └─ Database schema creation
│          Tables:
│          ├─ workflows
│          │  └─ Main workflow records
│          ├─ approvals
│          │  └─ Approval decisions
│          ├─ documents
│          │  └─ Generated documents
│          ├─ audit_logs
│          │  └─ Complete activity history
│          └─ system_syncs
│             └─ Synchronization records
│
└── 📁 scripts/ (Utility scripts)
    ├── 📄 run_local.sh (Linux/Mac)
    │   └─ Run Flask locally for testing
    │
    ├── 📄 run_local.bat (Windows)
    │   └─ Run Flask locally for testing
    │
    ├── 📄 setup_db.py
    │   └─ Initialize database
    │
    └── 📄 test_api.py
        └─ Quick API testing script
```

---

## 📊 File Statistics

| Component | Files | Lines | Purpose |
|-----------|-------|-------|---------|
| **Core Python** | 7 | 1,200+ | Main business logic |
| **Configuration** | 2 | 160+ | Settings & rules |
| **Templates** | 3 | N/A | Document templates |
| **Tests** | 2 | 100+ | Example tests |
| **Documentation** | 12 | 3,000+ | Guides & references |
| **Database** | 1 | 150+ | Schema |
| **Scripts** | 4 | 100+ | Utilities |
| **Root config** | 4 | 50+ | .gitignore, .env, etc. |
| **TOTAL** | **36** | **4,700+** | Complete system |

---

## 🔄 How Files Connect

### Entry Points
```
Google Form Submission
    ↓
Google Apps Script (external)
    ↓
app.py (Flask) - POST /api/requests
    ↓
workflow_manager.py - submit_request()
```

### Approval Routing
```
workflow_manager.py - submit_request()
    ↓
approval_router.py - determine_approval_path()
    ↓
config/approval_rules.yaml (business logic)
    ↓
returns: [Finance, HR]
    ↓
utils/helpers.py - send_email()
```

### Document Generation
```
approval_router.py - check_approval_status()
    ↓ (when all approved)
Google Apps Script calls: /api/requests/{id}/documents
    ↓
document_generator.py - generate_document()
    ↓
templates/role_change_offer_letter.docx
    ↓
export_document() → PDF for DocuSign
```

### System Updates
```
DocuSign webhook (external)
    ↓
app.py - POST /webhooks/docusign
    ↓
api_integration.py - sync_permissions()
    ↓
Makes calls to:
├─ ADP API
├─ Active Directory API
├─ Access Control API
└─ Audit System API
```

### Database Flow
```
Any Python module
    ↓
database/ (SQLAlchemy models)
    ↓
SQLite or PostgreSQL
    ↓
Queries logged to audit_logs table
```

---

## 📝 Configuration Files Reference

### config.yaml (Main Settings)
```yaml
database:
  url: "sqlite:///workflows.db"  # or PostgreSQL
approval_timeout: 48  # hours
escalation_timeout: 72  # hours
notification:
  smtp_server: "smtp.gmail.com"
  from_email: "workflows@company.com"
logging:
  level: "INFO"
  file: "logs/workflow.log"
```

### approval_rules.yaml (Business Logic)
```yaml
rules:
  role_change:
    always_require: ["HR"]
    salary_range:
      increase_lt_10: ["HR"]
      increase_10_20: ["Finance", "HR"]
      increase_gt_20: ["Executive", "Finance", "HR"]
  
  security_roles:
    - "Security Officer"
    - "Database Admin"
    - "Network Admin"
    → Require: ["Compliance", "HR"]
  
  executive_roles:
    - "VP"
    - "Director"
    - "C-Suite"
    → Require: ["Executive", "HR"]
```

### .env.example (Secrets Template)
```
# Google APIs
GOOGLE_FORMS_ID=1a2b3c4d5e6f7g8h9i0j
GOOGLE_SHEETS_ID=1k2l3m4n5o6p7q8r9s0t
GOOGLE_DRIVE_API_KEY=xxxxxxxxxxx

# ADP API
ADP_API_KEY=xxxxxxxxxxx
ADP_API_URL=https://api.adp.com/v1

# Microsoft Graph (Active Directory)
GRAPH_API_TOKEN=xxxxxxxxxxx
GRAPH_API_URL=https://graph.microsoft.com/v1.0

# DocuSign
DOCUSIGN_INTEGRATION_KEY=xxxxxxxxxxx
DOCUSIGN_USER_ID=xxxxxxxxxxx
DOCUSIGN_PRIVATE_KEY=xxxxxxxxxxx

# Database
DATABASE_URL=sqlite:///workflows.db

# Flask
FLASK_ENV=development
SECRET_KEY=your-secret-key-here
```

---

## 🚀 Which File to Edit When

| Scenario | File to Edit |
|----------|--------------|
| Change approval logic | `config/approval_rules.yaml` |
| Add new approval condition | `approval_router.py` |
| Change database settings | `config/config.yaml` |
| Add new document template | `templates/` + update `document_generator.py` |
| Add new system integration | `api_integration.py` |
| Add new API endpoint | `app.py` |
| Add validation rules | `utils/validators.py` |
| Change notification email | `utils/helpers.py` |
| Add test case | `tests/test_workflow.py` |

---

## 📋 Dependency Map

```
app.py (Flask entry point)
├─ imports: workflow_manager
│  ├─ imports: approval_router
│  │  ├─ imports: config/approval_rules.yaml
│  │  ├─ imports: utils/helpers.py
│  │  └─ imports: utils/validators.py
│  ├─ imports: document_generator
│  │  ├─ imports: templates/
│  │  └─ imports: utils/helpers.py
│  └─ imports: api_integration
│     ├─ imports: config/config.yaml
│     └─ imports: utils/helpers.py
├─ imports: config/config.yaml
└─ Database
   └─ database/init_db.sql

Google Apps Script (external)
├─ Calls: POST /api/requests → app.py
├─ Calls: PUT /api/requests/{id}/approve → app.py
├─ Calls: GET /api/requests/{id}/approvals → app.py
├─ Calls: POST /api/permissions/sync → app.py
└─ Listens: Webhook from DocuSign → app.py
```

---

## ✅ Complete File Checklist

- [x] Core Python modules (workflow_manager, approval_router, document_generator, api_integration)
- [x] Utility modules (validators, helpers)
- [x] Flask application entry point (app.py)
- [x] Configuration files (YAML with business rules)
- [x] Document templates (Word files)
- [x] Database schema (SQL)
- [x] Test suite with examples
- [x] Comprehensive documentation (12 files, 3,000+ lines)
- [x] GitHub-ready files (LICENSE, CONTRIBUTING, CODE_OF_CONDUCT)
- [x] Environment template (.env.example)
- [x] Requirements file (Python packages)
- [x] Google Apps Script guide (complete implementation)
- [x] End-to-end workflow documentation
- [x] Integration guide (new!)
- [x] Python module integration guide (new!)

---

**This is your complete, production-ready HR Automation Workflow project!** 🎉

All 36 files working together to automate the entire 4-stage pipeline from intake through system updates.

