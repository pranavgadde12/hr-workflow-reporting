# API Guide

## Overview

The HR Automation Workflow provides a comprehensive REST API for integrating with external systems. This guide covers all available endpoints, request/response formats, and integration patterns.

## Base URL

```
http://localhost:5000/api
```

## Authentication

All API requests require authentication via API Key:

```bash
curl -H "X-API-Key: YOUR_API_KEY" http://localhost:5000/api/requests
```

## Request/Response Format

### Request Headers

```
Content-Type: application/json
X-API-Key: your_api_key_here
Accept: application/json
```

### Response Format

All responses follow standard JSON format:

```json
{
  "success": true,
  "data": { /* response data */ },
  "error": null,
  "timestamp": "2025-01-08T12:00:00Z"
}
```

### Error Response

```json
{
  "success": false,
  "data": null,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Missing required field: employee_id",
    "details": []
  },
  "timestamp": "2025-01-08T12:00:00Z"
}
```

## Endpoints

### 1. Submit Request

**POST** `/api/requests`

Submit a new workflow request.

**Request Body:**

```json
{
  "request_id": "REQ-2025-001",
  "employee_id": "EMP-12345",
  "request_type": "role_change",
  "new_role": "Senior Developer",
  "manager_id": "MGR-001",
  "effective_date": "2025-01-15",
  "reason": "Career progression"
}
```

**Response:**

```json
{
  "success": true,
  "data": {
    "workflow_id": "wf_550e8400-e29b-41d4-a716-446655440000",
    "request_id": "REQ-2025-001",
    "status": "submitted",
    "created_at": "2025-01-08T12:00:00Z"
  }
}
```

**Status Codes:**
- `201 Created` - Request successfully submitted
- `400 Bad Request` - Invalid request data
- `401 Unauthorized` - Invalid API key
- `422 Unprocessable Entity` - Validation failed

---

### 2. Get Request Status

**GET** `/api/requests/{id}`

Get the current status of a workflow request.

**Path Parameters:**
- `id` (string, required) - Workflow ID

**Response:**

```json
{
  "success": true,
  "data": {
    "workflow_id": "wf_550e8400-e29b-41d4-a716-446655440000",
    "status": "pending_approval",
    "stage": "Awaiting Manager Approval",
    "created_at": "2025-01-08T12:00:00Z",
    "updated_at": "2025-01-08T13:30:00Z",
    "approvals": [
      {
        "level": "manager",
        "approver": "MGR-001",
        "status": "pending",
        "due_date": "2025-01-10T12:00:00Z"
      }
    ],
    "progress": 25
  }
}
```

**Status Codes:**
- `200 OK` - Request found
- `404 Not Found` - Request not found
- `401 Unauthorized` - Invalid API key

---

### 3. Approve Request

**PUT** `/api/requests/{id}/approve`

Submit an approval for a request.

**Path Parameters:**
- `id` (string, required) - Workflow ID

**Request Body:**

```json
{
  "approved_by": "MGR-001",
  "comments": "Approved. Employee is ready for promotion.",
  "approval_token": "optional_security_token"
}
```

**Response:**

```json
{
  "success": true,
  "data": {
    "workflow_id": "wf_550e8400-e29b-41d4-a716-446655440000",
    "status": "approved",
    "message": "Request approved successfully",
    "next_step": "Document generation"
  }
}
```

**Status Codes:**
- `200 OK` - Approval submitted
- `400 Bad Request` - Invalid approval data
- `404 Not Found` - Request not found
- `409 Conflict` - Invalid state for approval

---

### 4. Reject Request

**PUT** `/api/requests/{id}/reject`

Reject a request.

**Path Parameters:**
- `id` (string, required) - Workflow ID

**Request Body:**

```json
{
  "rejected_by": "MGR-001",
  "reason": "Not ready for promotion at this time",
  "comments": "Please reapply in 6 months"
}
```

**Response:**

```json
{
  "success": true,
  "data": {
    "workflow_id": "wf_550e8400-e29b-41d4-a716-446655440000",
    "status": "rejected",
    "message": "Request rejected",
    "reason": "Not ready for promotion at this time"
  }
}
```

---

### 5. Get Documents

**GET** `/api/requests/{id}/documents`

Retrieve generated documents for a request.

**Path Parameters:**
- `id` (string, required) - Workflow ID

**Query Parameters:**
- `format` (string, optional) - Export format: `json`, `txt`, `pdf`. Default: `json`

**Response:**

```json
{
  "success": true,
  "data": {
    "workflow_id": "wf_550e8400-e29b-41d4-a716-446655440000",
    "documents": [
      {
        "doc_id": "wf_550e8400_role_change_20250108120000",
        "doc_type": "role_change",
        "created_at": "2025-01-08T14:00:00Z",
        "status": "approved",
        "version": 1,
        "checksum": "a1b2c3d4e5f6g7h8"
      },
      {
        "doc_id": "wf_550e8400_audit_report_20250108120000",
        "doc_type": "audit_report",
        "created_at": "2025-01-08T14:05:00Z",
        "status": "generated",
        "version": 1
      }
    ],
    "count": 2
  }
}
```

---

### 6. Sync Permissions

**POST** `/api/permissions/sync`

Synchronize permissions with downstream systems.

**Request Body:**

```json
{
  "workflow_id": "wf_550e8400-e29b-41d4-a716-446655440000",
  "employee_id": "EMP-12345",
  "permissions": {
    "systems": ["system_a", "system_b"],
    "access_level": "editor",
    "duration": "indefinite"
  },
  "target_systems": ["user_management", "access_control"]
}
```

**Response:**

```json
{
  "success": true,
  "data": {
    "sync_id": "sync_20250108_120000",
    "workflow_id": "wf_550e8400-e29b-41d4-a716-446655440000",
    "status": "success",
    "results": {
      "user_management": {
        "status": "success",
        "items_processed": 1
      },
      "access_control": {
        "status": "success",
        "items_processed": 3
      }
    },
    "completed_at": "2025-01-08T14:10:00Z"
  }
}
```

---

### 7. Get Audit Log

**GET** `/api/audit/{id}`

Retrieve audit trail for a workflow.

**Path Parameters:**
- `id` (string, required) - Workflow ID

**Query Parameters:**
- `start_date` (string, optional) - ISO format date
- `end_date` (string, optional) - ISO format date
- `action` (string, optional) - Filter by action type
- `limit` (integer, optional) - Max results. Default: 100

**Response:**

```json
{
  "success": true,
  "data": {
    "workflow_id": "wf_550e8400-e29b-41d4-a716-446655440000",
    "entries": [
      {
        "timestamp": "2025-01-08T12:00:00Z",
        "action": "REQUEST_SUBMITTED",
        "user": "EMP-12345",
        "details": {
          "request_type": "role_change"
        }
      },
      {
        "timestamp": "2025-01-08T13:30:00Z",
        "action": "VALIDATION_PASSED",
        "user": "system",
        "details": {}
      }
    ],
    "total": 2
  }
}
```

---

### 8. List Pending Approvals

**GET** `/api/approvals/pending`

Get all pending approvals for a user.

**Query Parameters:**
- `user_id` (string, required) - Manager/approver ID
- `limit` (integer, optional) - Max results. Default: 50
- `offset` (integer, optional) - Pagination offset. Default: 0

**Response:**

```json
{
  "success": true,
  "data": {
    "user_id": "MGR-001",
    "pending_count": 5,
    "approvals": [
      {
        "workflow_id": "wf_550e8400-e29b-41d4-a716-446655440000",
        "request_id": "REQ-2025-001",
        "employee_name": "John Doe",
        "request_type": "role_change",
        "new_role": "Senior Developer",
        "created_at": "2025-01-08T12:00:00Z",
        "due_date": "2025-01-10T12:00:00Z",
        "days_pending": 2
      }
    ]
  }
}
```

---

### 9. Get Sync Status

**GET** `/api/sync/{sync_id}`

Check status of a synchronization operation.

**Path Parameters:**
- `sync_id` (string, required) - Sync operation ID

**Response:**

```json
{
  "success": true,
  "data": {
    "sync_id": "sync_20250108_120000",
    "workflow_id": "wf_550e8400-e29b-41d4-a716-446655440000",
    "status": "success",
    "started_at": "2025-01-08T14:05:00Z",
    "completed_at": "2025-01-08T14:10:00Z",
    "systems": {
      "user_management": "success",
      "access_control": "success",
      "audit_system": "success"
    }
  }
}
```

---

## Error Codes

| Code | HTTP Status | Description |
|------|-------------|-------------|
| `VALIDATION_ERROR` | 400 | Request validation failed |
| `INVALID_API_KEY` | 401 | API key is missing or invalid |
| `UNAUTHORIZED` | 403 | User lacks permission |
| `NOT_FOUND` | 404 | Resource not found |
| `CONFLICT` | 409 | Request conflicts with current state |
| `INTERNAL_ERROR` | 500 | Server error |
| `SERVICE_UNAVAILABLE` | 503 | Service temporarily unavailable |

---

## Rate Limiting

API requests are rate-limited:
- **100 requests per minute** per API key
- **1000 requests per hour** per API key

Rate limit headers:
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1641600000
```

---

## Webhooks

Configure webhooks to receive notifications:

**Webhook Events:**
- `approval_submitted` - Approval decision submitted
- `sync_completed` - System synchronization completed
- `workflow_completed` - Workflow finished
- `escalation_triggered` - Approval escalated

**Webhook Payload:**

```json
{
  "event": "approval_submitted",
  "workflow_id": "wf_550e8400-e29b-41d4-a716-446655440000",
  "timestamp": "2025-01-08T13:30:00Z",
  "data": {
    "approver": "MGR-001",
    "status": "approved",
    "comments": "Approved"
  }
}
```

---

## Code Examples

### Python

```python
import requests
import json

API_KEY = "your_api_key_here"
BASE_URL = "http://localhost:5000/api"

headers = {
    "Content-Type": "application/json",
    "X-API-Key": API_KEY
}

# Submit request
request_data = {
    "request_id": "REQ-2025-001",
    "employee_id": "EMP-12345",
    "request_type": "role_change",
    "new_role": "Senior Developer",
    "manager_id": "MGR-001"
}

response = requests.post(
    f"{BASE_URL}/requests",
    json=request_data,
    headers=headers
)

result = response.json()
workflow_id = result['data']['workflow_id']
print(f"Created workflow: {workflow_id}")

# Get status
response = requests.get(
    f"{BASE_URL}/requests/{workflow_id}",
    headers=headers
)
status = response.json()
print(f"Status: {status['data']['status']}")
```

### cURL

```bash
# Submit request
curl -X POST http://localhost:5000/api/requests \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your_api_key_here" \
  -d '{
    "request_id": "REQ-2025-001",
    "employee_id": "EMP-12345",
    "request_type": "role_change",
    "new_role": "Senior Developer",
    "manager_id": "MGR-001"
  }'

# Get status
curl -X GET http://localhost:5000/api/requests/wf_550e8400-e29b-41d4-a716-446655440000 \
  -H "X-API-Key: your_api_key_here"
```

### JavaScript

```javascript
const API_KEY = 'your_api_key_here';
const BASE_URL = 'http://localhost:5000/api';

// Submit request
const requestData = {
  request_id: 'REQ-2025-001',
  employee_id: 'EMP-12345',
  request_type: 'role_change',
  new_role: 'Senior Developer',
  manager_id: 'MGR-001'
};

fetch(`${BASE_URL}/requests`, {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'X-API-Key': API_KEY
  },
  body: JSON.stringify(requestData)
})
.then(response => response.json())
.then(data => {
  const workflowId = data.data.workflow_id;
  console.log(`Created workflow: ${workflowId}`);
});
```

---

## Best Practices

1. **Error Handling** - Always check response status and handle errors gracefully
2. **Rate Limiting** - Monitor rate limit headers and implement backoff
3. **Idempotency** - Include idempotency keys for important operations
4. **Validation** - Validate all input data before sending
5. **Logging** - Log all API calls for debugging and audit
6. **Security** - Keep API keys secure, use HTTPS in production
7. **Timeouts** - Set appropriate timeouts for API calls
8. **Retries** - Implement exponential backoff for retries

---

**Last Updated:** January 2025
**API Version:** 1.0.0
