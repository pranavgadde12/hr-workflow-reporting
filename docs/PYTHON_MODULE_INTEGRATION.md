# How the Python Modules Work Together

This guide shows exactly how `workflow_manager.py`, `approval_router.py`, `document_generator.py`, and `api_integration.py` integrate.

---

## 🔗 The Python Pipeline

```
Google Apps Script
      ↓
      API Request: POST /api/requests
      ↓
  ┌─────────────────────────────────┐
  │  workflow_manager.py             │
  │  submit_request()                │
  ├─────────────────────────────────┤
  │ 1. Validate input                │
  │ 2. Create workflow_id            │
  │ 3. Call approval_router          │
  │ 4. Save to database              │
  │ 5. Return workflow_id            │
  └──────────┬──────────────────────┘
             │
             ├─→ approval_router.py
             │   determine_approval_path()
             │   ├─ Check salary change?
             │   ├─ Check security role?
             │   ├─ Check executive?
             │   └─ Return: [Finance, HR]
             │
             ├─→ document_generator.py
             │   (Called later by GAS)
             │
             └─→ api_integration.py
                 (Called after approval)
```

---

## 📋 Module 1: `workflow_manager.py`

**What it does:** Orchestrates the entire workflow

**Key methods:**

```python
# When Google Apps Script calls POST /api/requests
submit_request(request_data)
    ├─ Input: Employee name, role, salary, etc.
    ├─ Process:
    │   ├─ Generate unique workflow_id
    │   ├─ Validate all required fields
    │   ├─ Call approval_router.determine_approval_path()
    │   ├─ Create workflow record in database
    │   └─ Log to audit system
    ├─ Returns: workflow_id
    └─ Throws: ValidationError if data invalid

# When manager checks status
check_workflow_status(workflow_id)
    ├─ Input: workflow_id
    ├─ Query: database for workflow record
    ├─ Returns: Current status + approvers + documents
    └─ Used by: GAS polling for approval status
```

**Database schema:**

```python
workflows = {
    'workflow_id': 'wf_550e8400',
    'request_id': 'REQ-2025-001',
    'employee_id': 'EMP-456',
    'employee_name': 'Sarah Johnson',
    'request_type': 'role_change',
    'current_role': 'Developer',
    'new_role': 'Senior Developer',
    'new_salary': 120000,
    'manager_id': 'MGR-123',
    'created_at': '2025-01-08T14:30:00Z',
    'status': 'PENDING_APPROVAL',
    'approval_path': ['Finance', 'HR'],
    'approvals': {
        'Finance': None,  # Not yet approved
        'HR': None        # Not yet approved
    },
    'escalated': False,
    'escalation_reason': None,
    'document_id': None,
    'envelope_id': None,
    'completed_at': None
}
```

---

## 🧠 Module 2: `approval_router.py`

**What it does:** Determines who needs to approve, sends emails, tracks approvals

**Called by:** `workflow_manager.py` when request submitted

**Key decision logic:**

```python
determine_approval_path(request_data)
    
    Salary change? → Add Finance approver
    ├─ New salary > 10% increase?    → Add Finance
    └─ New salary > $200k?           → Add Executive + Finance
    
    Role change? → Check role level
    ├─ Security role?                → Add Compliance + HR
    ├─ Executive role?               → Add Executive + HR
    └─ Normal role?                  → Add HR
    
    Returns: {
        'approvers': ['Finance', 'HR'],
        'escalated': False,
        'estimated_time': '2 hours'
    }
```

**Approval workflow:**

```python
# Step 1: GAS submits approval
submit_approval(workflow_id, approved_by, approved, comments)
    ├─ Find workflow in database
    ├─ Check if user is in approvers list
    ├─ Update: approvals[approved_by] = {approved: True, time: now}
    ├─ Log to audit
    └─ Return: approval_status

# Step 2: Check if all approvals done
check_approval_status(workflow_id)
    ├─ Get workflow from database
    ├─ Check: all approvers approved?
    ├─ If all approved:
    │   └─ Return: {all_approved: True}
    └─ If pending:
        └─ Return: {all_approved: False, pending: [list]}

# Step 3: GAS polls this repeatedly
# Once it returns all_approved=True, GAS triggers Stage 3
```

**Email sending:**

```python
send_approval_emails(workflow_id, approvers, request_data)
    
    For each approver:
    ├─ Generate unique approval link with token
    ├─ Email contains:
    │   ├─ Employee name: Sarah Johnson
    │   ├─ New role: Senior Developer
    │   ├─ Request reason: Performance review
    │   ├─ [APPROVE] button (links to GAS doPost)
    │   ├─ [REJECT] button
    │   └─ Deadline: 48 hours
    └─ Store approval token in database for security

# When approver clicks button, GAS doPost is called:
# GAS extracts approval token
# GAS calls Python: PUT /api/requests/{id}/approve?token=xxx
```

---

## 📄 Module 3: `document_generator.py`

**What it does:** Generates documents from templates

**Called by:** GAS `triggerDocumentGeneration()` after all approvals

**How it works:**

```python
# GAS calls Python:
generate_document(workflow_id, request_data)
    
    ├─ Step 1: Get workflow from database
    ├─ Step 2: Load template
    │   ├─ Template: "role_change_offer_letter.docx"
    │   └─ Location: /templates/
    │
    ├─ Step 3: Merge data into template
    │   ├─ {{EMPLOYEE_NAME}} → Sarah Johnson
    │   ├─ {{NEW_ROLE}} → Senior Developer
    │   ├─ {{NEW_SALARY}} → $120,000
    │   ├─ {{EFFECTIVE_DATE}} → 2025-02-01
    │   ├─ {{MANAGER_NAME}} → John Smith
    │   ├─ {{APPROVAL_DATE}} → 2025-01-08
    │   └─ {{SIGNATURE_DATE}} → [blank for signing]
    │
    ├─ Step 4: Generate PDF
    │   └─ Convert merged document to PDF
    │
    ├─ Step 5: Verify integrity
    │   ├─ Check: All required fields populated
    │   ├─ Check: No empty placeholders remain
    │   ├─ Generate: Checksum for audit trail
    │   └─ Verify: Correct document type
    │
    ├─ Step 6: Save to storage
    │   ├─ Location: /documents/wf_550e8400/
    │   ├─ Filename: role_change_sarah_johnson_2025-01-08.pdf
    │   └─ Update database: document_id = doc_xyz123
    │
    └─ Returns: {
        'document_id': 'doc_xyz123',
        'pdf_url': 'https://storage.../doc_xyz123.pdf'
    }

# GAS receives response
# GAS calls document_generator.export_document()
# GAS creates DocuSign envelope with PDF
```

**Template variables reference:**

```python
TEMPLATE_VARIABLES = {
    'EMPLOYEE_NAME': 'string',
    'EMPLOYEE_ID': 'string',
    'NEW_ROLE': 'string',
    'NEW_SALARY': 'currency',
    'CURRENT_SALARY': 'currency',
    'EFFECTIVE_DATE': 'date',
    'MANAGER_NAME': 'string',
    'MANAGER_EMAIL': 'email',
    'DEPARTMENT': 'string',
    'APPROVAL_DATE': 'date',
    'CREATED_BY': 'string',
    'COMPANY_NAME': 'string',
    'SIGNATURE_DATE': 'date'
}
```

---

## 🔄 Module 4: `api_integration.py`

**What it does:** Syncs approved changes to downstream systems

**Called by:** GAS `triggerSystemUpdates()` after signatures collected

**System sync workflow:**

```python
# GAS calls Python after signature complete:
sync_permissions(workflow_id, permissions_to_grant)
    
    ├─ Step 1: Get workflow from database
    ├─ Step 2: Extract system sync instructions
    │   └─ From workflow.request_type:
    │       ├─ If 'role_change': Update ADP + AD + Access
    │       └─ If 'salary_change': Update ADP + Payroll
    │
    ├─ Step 3: Sync to each system
    │   ├─ ADP API:
    │   │   └─ PUT /employees/EMP-456
    │   │       ├─ jobTitle = "Senior Developer"
    │   │       ├─ salary = 120000
    │   │       └─ effectiveDate = "2025-02-01"
    │   │
    │   ├─ Active Directory API:
    │   │   └─ PATCH /users/sarah@company.com
    │   │       ├─ jobTitle = "Senior Developer"
    │   │       └─ department = "Engineering"
    │   │
    │   ├─ Access Control API:
    │   │   └─ POST /access/grant
    │   │       ├─ userId = "EMP-456"
    │   │       ├─ grantAccess = ["senior_dev_resources"]
    │   │       └─ removeAccess = ["junior_dev_resources"]
    │   │
    │   └─ Audit API:
    │       └─ POST /events/log
    │           ├─ event_type = "ROLE_CHANGE"
    │           ├─ employee = "Sarah Johnson"
    │           ├─ new_role = "Senior Developer"
    │           └─ timestamp = now
    │
    ├─ Step 4: Verify each sync succeeded
    │   ├─ If failed: Retry up to 3 times
    │   ├─ If still failed: Add to escalation queue
    │   └─ Update database: sync_results
    │
    └─ Returns: {
        'sync_id': 'sync_xyz',
        'results': {
            'adp': {'status': 'success'},
            'active_directory': {'status': 'success'},
            'access_control': {'status': 'success'},
            'audit_system': {'status': 'success'}
        }
    }

# GAS receives response
# If any failed: Email admin for manual follow-up
# If all succeeded: Send completion email to employee
```

---

## 🔀 The Complete Integration Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                     STAGE 1: INTAKE                             │
│ Google Form → Google Sheets → onFormSubmit() [GAS]             │
└────────────────┬────────────────────────────────────────────────┘
                 │
                 │ GAS extracts form data
                 │ GAS calls: POST /api/requests
                 │
┌────────────────▼────────────────────────────────────────────────┐
│ PYTHON: workflow_manager.submit_request(data)                  │
├─────────────────────────────────────────────────────────────────┤
│ ├─ Validate input ✓                                             │
│ ├─ Generate workflow_id = wf_550e8400                          │
│ └─ Call approval_router.determine_approval_path()              │
└────────────────┬────────────────────────────────────────────────┘
                 │
                 │ Calls internal Python method
                 │
┌────────────────▼────────────────────────────────────────────────┐
│ PYTHON: approval_router.determine_approval_path()              │
├─────────────────────────────────────────────────────────────────┤
│ ├─ Check: Salary change? → Yes → Add Finance                  │
│ ├─ Check: Security role? → No                                 │
│ ├─ Check: Executive? → No                                     │
│ ├─ Always: Add HR                                             │
│ └─ Return: approvers = ['Finance', 'HR']                     │
└────────────────┬────────────────────────────────────────────────┘
                 │
                 │ Back to workflow_manager
                 │
┌────────────────▼────────────────────────────────────────────────┐
│ PYTHON: workflow_manager.save_to_database()                    │
├─────────────────────────────────────────────────────────────────┤
│ ├─ workflows[workflow_id] = {request_data}                     │
│ ├─ workflows[workflow_id].approvers = ['Finance', 'HR']       │
│ ├─ workflows[workflow_id].status = 'PENDING_APPROVAL'         │
│ └─ Return: {'workflow_id': 'wf_550e8400'}                    │
└────────────────┬────────────────────────────────────────────────┘
                 │
                 │ Response back to GAS
                 │
┌────────────────▼────────────────────────────────────────────────┐
│ STAGE 2: THE BRAIN (Approval Routing) [GAS + PYTHON]          │
├─────────────────────────────────────────────────────────────────┤
│ GAS: sendApprovalEmails()                                       │
│ ├─ For each approver (Finance, HR):                           │
│ │  └─ Send email with [APPROVE] [REJECT] buttons              │
│ └─ Approvers click buttons → GAS doPost()                     │
│                                                                 │
│ GAS: doPost() when approver clicks button                      │
│ ├─ Extract: approval_token, workflow_id                       │
│ └─ Call: PUT /api/requests/{id}/approve                       │
│                                                                 │
│ PYTHON: approval_router.submit_approval()                      │
│ ├─ Update: workflows[id].approvals[Finance] = approved        │
│ └─ Check: approval_router.check_approval_status()             │
│                                                                 │
│ PYTHON: check_approval_status()                               │
│ ├─ If all approved: Return {all_approved: True}               │
│ └─ If pending: Return {all_approved: False}                   │
│                                                                 │
│ GAS: Polls Python for approval status                          │
│ ├─ Every 30 seconds: GET /api/requests/{id}/approvals        │
│ └─ When all_approved=True: Continue to Stage 3                │
└────────────────┬────────────────────────────────────────────────┘
                 │
                 │ All approvals obtained
                 │ GAS: triggerDocumentGeneration()
                 │
┌────────────────▼────────────────────────────────────────────────┐
│ STAGE 3: DOCUMENT GENERATION [GAS + PYTHON]                    │
├─────────────────────────────────────────────────────────────────┤
│ GAS: Get request data                                           │
│ └─ Call: GET /api/requests/{id}                               │
│                                                                 │
│ GAS: Generate document from template                            │
│ ├─ Load: Google Docs template                                 │
│ ├─ Merge: {{variables}} with request data                     │
│ └─ Call: POST /api/requests/{id}/documents                    │
│                                                                 │
│ PYTHON: document_generator.generate_document()                 │
│ ├─ Load template                                              │
│ ├─ Merge all variables                                        │
│ ├─ Verify integrity                                           │
│ ├─ Convert to PDF                                             │
│ └─ Return: document_id                                        │
│                                                                 │
│ GAS: Create DocuSign envelope                                  │
│ ├─ Load PDF from document_id                                  │
│ ├─ Create envelope with PDF                                   │
│ ├─ Add signers: Employee, Manager                            │
│ └─ Send signature emails                                      │
│                                                                 │
│ DocuSign: Collect signatures                                   │
│ ├─ Employee signs                                             │
│ ├─ Manager approves                                           │
│ └─ Envelope = COMPLETED                                       │
└────────────────┬────────────────────────────────────────────────┘
                 │
                 │ DocuSign webhook calls GAS doPost()
                 │ GAS detects: envelope-completed event
                 │ GAS: triggerSystemUpdates()
                 │
┌────────────────▼────────────────────────────────────────────────┐
│ STAGE 4: SYSTEM UPDATES [GAS + PYTHON]                         │
├─────────────────────────────────────────────────────────────────┤
│ GAS: Call Python API to sync systems                            │
│ └─ POST /api/permissions/sync                                  │
│                                                                 │
│ PYTHON: api_integration.sync_permissions()                     │
│ ├─ Sync to ADP:                                               │
│ │  └─ PUT /employees/EMP-456 (Update salary, role)           │
│ │                                                              │
│ ├─ Sync to Active Directory:                                  │
│ │  └─ PATCH /users/sarah@company.com (Update jobTitle)      │
│ │                                                              │
│ ├─ Sync to Access Control:                                    │
│ │  └─ POST /access/grant (Grant new permissions)             │
│ │                                                              │
│ └─ Log to Audit System:                                       │
│    └─ POST /audit/events (Record all changes)                 │
│                                                                 │
│ PYTHON: Return results from all syncs                          │
│                                                                 │
│ GAS: Receive results                                           │
│ └─ Send completion email to employee                          │
│                                                                 │
└────────────────┬────────────────────────────────────────────────┘
                 │
                 │
                 ▼
            ✅ WORKFLOW COMPLETE

Document signed
Approvals recorded
Systems updated
Audit trail logged
```

---

## 🧪 Testing Integration

### Test 1: Form to Workflow
```bash
# Submit form in Google Sheets
# → Triggers onFormSubmit()
# → GAS calls POST /api/requests

# Check Python received it:
curl -X GET http://localhost:5000/api/requests/wf_550e8400 \
  -H "Authorization: Bearer TOKEN"

# Response should show:
{
  "workflow_id": "wf_550e8400",
  "status": "PENDING_APPROVAL",
  "approvers": ["Finance", "HR"],
  "employee": "Sarah Johnson"
}
```

### Test 2: Approval to Document Generation
```bash
# Simulate approver clicking [APPROVE]
curl -X PUT http://localhost:5000/api/requests/wf_550e8400/approve \
  -H "Authorization: Bearer TOKEN" \
  -d '{"approved_by": "finance@company.com", "comments": "Approved"}'

# Then approval from HR:
curl -X PUT http://localhost:5000/api/requests/wf_550e8400/approve \
  -d '{"approved_by": "hr@company.com"}'

# Check status:
curl -X GET http://localhost:5000/api/requests/wf_550e8400/approvals

# Response should show:
{
  "all_approved": true,
  "next_step": "document_generation"
}

# GAS detects this and calls:
# POST /api/requests/wf_550e8400/documents
```

### Test 3: Document Generated
```bash
# Check document was created:
curl -X GET http://localhost:5000/api/requests/wf_550e8400/documents

# Response:
{
  "document_id": "doc_xyz123",
  "status": "READY_FOR_SIGNATURE"
}

# GAS would then create DocuSign envelope
```

### Test 4: Signature Complete to System Sync
```bash
# Simulate DocuSign webhook:
curl -X POST http://localhost:5000/webhooks/docusign \
  -d '{
    "eventType": "envelope-completed",
    "envelopeId": "xxx",
    "customFields": {"workflowId": "wf_550e8400"}
  }'

# This triggers GAS doPost() → triggerSystemUpdates()
# Which calls: POST /api/permissions/sync

# Check that sync completed:
curl -X GET http://localhost:5000/api/requests/wf_550e8400/sync-results

# Response:
{
  "sync_id": "sync_xyz",
  "status": "COMPLETE",
  "results": {
    "adp": {"status": "success"},
    "active_directory": {"status": "success"},
    "access_control": {"status": "success"},
    "audit_system": {"status": "success"}
  }
}
```

---

## 🎯 Quick Reference

| When This Happens | Python Module Handles It | Method Called |
|------------------|--------------------------|----------------|
| Form submitted | workflow_manager | `submit_request()` |
| Need to determine approvers | approval_router | `determine_approval_path()` |
| Approver clicks button | approval_router | `submit_approval()` |
| Check if all approved | approval_router | `check_approval_status()` |
| Generate document | document_generator | `generate_document()` |
| Sync to systems | api_integration | `sync_permissions()` |
| Log audit event | api_integration (or any) | `log_audit_event()` |

---

**This is how all your Python modules work together as one integrated system!** 🚀

