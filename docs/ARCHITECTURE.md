# System Architecture

## Overview

The HR Automation Workflow is built on a modular, event-driven architecture designed for scalability, maintainability, and compliance. The system orchestrates complex approval workflows for role and access change requests with comprehensive audit trails.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    Client Applications                       │
│              (Web UI, Mobile, External Systems)             │
└──────────────────────┬──────────────────────────────────────┘
                       │ REST API
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                    API Integration Layer                     │
│  (APIIntegration - Authentication, Rate Limiting, Logging) │
└──────────────────────┬──────────────────────────────────────┘
                       │
      ┌────────────────┼────────────────┐
      │                │                │
      ▼                ▼                ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│  Workflow    │ │  Approval    │ │  Document    │
│  Manager     │ │  Router      │ │  Generator   │
│              │ │              │ │              │
│ - Submit     │ │ - Routing    │ │ - Templates  │
│ - Validate   │ │ - Track      │ │ - Generation │
│ - Status     │ │ - Escalate   │ │ - Versions   │
└────────┬─────┘ └──────┬───────┘ └──────┬───────┘
         │              │                │
         └──────────────┼────────────────┘
                        │
         ┌──────────────┼────────────────┐
         │              │                │
         ▼              ▼                ▼
    ┌─────────┐   ┌─────────┐   ┌─────────────┐
    │ Storage │   │  Audit  │   │ Validation  │
    │ & Cache │   │  Logger │   │  & Business │
    │         │   │         │   │  Rules      │
    └────┬────┘   └────┬────┘   └─────────────┘
         │             │
         └─────────────┼─────────────────┐
                       │                 │
                  ┌────▼─────┐      ┌───▼──────┐
                  │ Database  │      │  File    │
                  │           │      │ System   │
                  └───────────┘      └──────────┘
```

## Core Components

### 1. **Workflow Manager** (`workflow_manager.py`)

The central orchestrator for the entire workflow lifecycle.

**Responsibilities:**
- Request intake and validation
- Workflow state management
- Process orchestration
- Status tracking

**Key Methods:**
- `submit_request()` - Creates new workflow
- `validate_workflow()` - Runs business rule checks
- `route_for_approval()` - Determines approval path
- `get_status()` - Returns current state

**Workflow States:**
```
SUBMITTED → VALIDATING → PENDING_APPROVAL → APPROVED → GENERATING_DOCS → SYNCING → COMPLETED
                  ↓                  ↓
            REJECTED          ESCALATED
```

### 2. **Approval Router** (`approval_router.py`)

Intelligent routing and approval management system.

**Responsibilities:**
- Dynamic approval path determination
- Approval task creation and tracking
- Escalation management
- Time-based enforcement

**Key Methods:**
- `determine_approval_path()` - Route based on rules
- `create_approval_task()` - Create tasks for approvers
- `submit_approval()` - Record approval decisions
- `check_approval_status()` - Get approval state

**Approval Levels:**
1. **Manager Review** - Always required
2. **Compliance Review** - For sensitive roles/access
3. **Executive Review** - For high-level changes
4. **Escalation** - For overdue or high-risk items

### 3. **Document Generator** (`document_generator.py`)

Generates standardized documents from templates.

**Responsibilities:**
- Template-based document creation
- Variable substitution
- Version control
- Document integrity verification

**Key Methods:**
- `generate_document()` - Create from template
- `get_document()` - Retrieve generated doc
- `verify_document_integrity()` - Integrity checks
- `export_document()` - Export in various formats

**Document Types:**
- Role Change Form
- Access Request Form
- Audit Trail Report
- Approval Memo
- Compliance Certificate

### 4. **API Integration** (`api_integration.py`)

Manages integration with downstream systems.

**Responsibilities:**
- REST API endpoint management
- Request submission to external systems
- Permission synchronization
- Webhook handling

**Key Methods:**
- `submit_request()` - Send request to API
- `sync_permissions()` - Sync with multiple systems
- `get_request_status()` - Poll status
- `handle_webhook()` - Process incoming events

**Integrated Systems:**
- User Management System
- Access Control System
- Identity Provider
- Payroll System (optional)
- Audit System

## Data Flow

### Request Submission Flow

```
1. Client submits request via API
   ↓
2. APIIntegration validates and logs request
   ↓
3. WorkflowManager.submit_request() creates workflow
   ↓
4. Audit logger records submission
   ↓
5. Validation rules are applied
   ↓
6. ApprovalRouter determines approval path
   ↓
7. Approval tasks created for each approver
   ↓
8. Notification sent to approvers
```

### Approval Flow

```
1. Approver receives task notification
   ↓
2. Approver reviews request via UI
   ↓
3. Approver submits decision
   ↓
4. ApprovalRouter.submit_approval() records decision
   ↓
5. Check if all required approvals complete
   ↓
6. If complete, trigger document generation
   ↓
7. If escalation needed, escalate to next level
```

### Completion Flow

```
1. All approvals obtained
   ↓
2. DocumentGenerator creates standardized docs
   ↓
3. Documents stored with version control
   ↓
4. APIIntegration.sync_permissions() called
   ↓
5. Update multiple downstream systems
   ↓
6. Collect sync results
   ↓
7. Generate final audit report
   ↓
8. Mark workflow as completed
```

## Module Interactions

```
┌─────────────────────────┐
│   Workflow Manager      │
│  (Orchestrator)         │
└───────┬───────┬───────┬─┘
        │       │       │
    ┌───▼──┐┌───▼──┐┌───▼─────┐
    │Route │├─┬────┘│ Document │
    │by AR ││ │     │Generator │
    └──────┘│ │     └──────────┘
           │ │
      ┌────▼─▼────────┐
      │API Integration│
      │  (Sync All)   │
      └───────────────┘
```

### Component Communication

1. **Synchronous Communication:**
   - WorkflowManager calls ApprovalRouter for routing decisions
   - WorkflowManager calls DocumentGenerator for docs
   - All return immediate results

2. **Asynchronous Communication:**
   - Notifications sent to approvers (email, webhooks)
   - System sync operations (may take time)
   - Audit logging (non-blocking)

## Storage Architecture

### Workflow Storage

Workflows are stored with:
- Unique workflow ID
- Request metadata
- Current status
- Approval records
- Document references
- Audit trail entries

### Audit Trail

Immutable audit logs track:
- Every action taken
- Who performed it
- When it happened
- What changed
- System information

### Document Storage

Documents stored with:
- Version control
- Checksum for integrity
- Creation timestamp
- Approval status
- Encrypted sensitive data

## Security Architecture

### Authentication & Authorization

- API key-based authentication
- Role-based access control (RBAC)
- Manager/Compliance/Executive levels
- Session management

### Data Protection

- Encryption at rest (AES-256)
- Encryption in transit (TLS 1.2+)
- Sensitive field masking in logs
- Secure API communication

### Audit & Compliance

- Time-stamped audit logs
- Immutable audit trail
- Configurable retention
- Compliance reporting
- Access logging

## Scalability Considerations

### Horizontal Scaling

- Stateless API layer (can replicate)
- Centralized workflow store
- Message queue for async operations
- Load balancing for API endpoints

### Performance Optimization

- Caching of frequently accessed data
- Batch operations for bulk requests
- Asynchronous approval notifications
- Database indexing on common queries

### High Availability

- Database replication
- API redundancy
- Backup and recovery procedures
- Fallback systems for critical paths

## Error Handling

### Request Validation Errors
```
→ Return validation error immediately
→ Log validation failure in audit
→ Notify requester of issues
```

### Approval Timeout
```
→ Auto-escalate to next level
→ Send escalation notification
→ Log escalation in audit trail
→ Flag for management attention
```

### System Integration Failures
```
→ Retry with exponential backoff
→ Log failure with details
→ Provide partial success feedback
→ Allow manual retry option
```

## Configuration Management

Configurations stored in:
- `config/config.yaml` - Main settings
- `config/approval_rules.yaml` - Approval logic
- `.env` - Environment-specific values
- Database - Runtime configurations

## Integration Points

### External Systems Connected

1. **User Management** - Employee/manager validation
2. **Access Control** - Permission updates
3. **Identity Provider** - SAML/OAuth integration
4. **Payroll System** - Salary change processing
5. **Audit System** - Compliance reporting
6. **Email Service** - Notifications
7. **Slack/Teams** - Status updates

## Deployment Architecture

```
Production Environment:
├── API Server (Flask/WSGI)
├── Worker Processes (Celery/APScheduler)
├── Database (PostgreSQL)
├── Cache Layer (Redis)
├── File Storage (S3/Local)
├── Message Queue (RabbitMQ)
└── Monitoring Stack (Prometheus/Grafana)
```

---

**Last Updated:** January 2025
**Version:** 1.0.0
