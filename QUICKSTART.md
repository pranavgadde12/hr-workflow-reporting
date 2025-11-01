# Quick Start Guide

## For First-Time Users

### 1. Installation (5 minutes)

```bash
# Clone repository
git clone https://github.com/yourusername/hr-automation-workflow.git
cd hr-automation-workflow

# Create environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure
cp .env.example .env
```

### 2. Run Example (2 minutes)

```python
from src.workflow_manager import WorkflowManager

# Create manager
wf = WorkflowManager()

# Submit request
request = {
    'request_id': 'REQ-2025-001',
    'employee_id': 'EMP-12345',
    'request_type': 'role_change',
    'new_role': 'Senior Developer',
    'manager_id': 'MGR-001'
}

workflow_id = wf.submit_request(request)
print(f"Created: {workflow_id}")

# Check status
status = wf.get_status(workflow_id)
print(f"Status: {status}")
```

## Key Files

- **README.md** - Project overview
- **docs/SETUP.md** - Installation guide  
- **docs/ARCHITECTURE.md** - System design
- **docs/API_GUIDE.md** - API endpoints
- **docs/APPROVAL_RULES.md** - Approval logic

## Core Components

1. **WorkflowManager** - Main orchestrator
2. **ApprovalRouter** - Approval logic
3. **DocumentGenerator** - Document creation
4. **APIIntegration** - System integration

## Common Tasks

### Submit a Request
```python
workflow_id = wf.submit_request(request_data)
```

### Check Status
```python
status = wf.get_status(workflow_id)
```

### Approve Request
```python
wf.approve_request(workflow_id, approved_by='MGR-001')
```

### Generate Documents
```python
docs = wf.generate_documents(workflow_id)
```

## Next Steps

1. Read [SETUP.md](docs/SETUP.md)
2. Review [ARCHITECTURE.md](docs/ARCHITECTURE.md)
3. Check [API_GUIDE.md](docs/API_GUIDE.md)
4. Customize approval rules
5. Deploy to production

---

See full documentation in `docs/` folder.
