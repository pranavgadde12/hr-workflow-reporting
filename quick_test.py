#!/usr/bin/env python
"""Quick test of the API"""

import requests
import json
import time

BASE_URL = "http://localhost:5000"

print("=" * 60)
print("Quick API Test")
print("=" * 60)

# Test 1: Health check
print("\n[TEST 1] Health Check")
try:
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
except Exception as e:
    print(f"ERROR: {e}")

# Test 2: Submit a request
print("\n[TEST 2] Submit Request")
try:
    data = {
        "request_id": "REQ-001",
        "employee_id": "EMP-123",
        "employee_name": "John Doe",
        "current_role": "Developer",
        "new_role": "Senior Developer",
        "new_salary": 120000,
        "manager_id": "MGR-001",
        "request_type": "role_change",
        "reason": "Performance review"
    }
    response = requests.post(f"{BASE_URL}/api/requests", json=data)
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Response: {result}")
    workflow_id = result.get('workflow_id')
    print(f"Workflow ID: {workflow_id}")
except Exception as e:
    print(f"ERROR: {e}")
    workflow_id = None

# Test 3: Get request details
if workflow_id:
    print(f"\n[TEST 3] Get Request Details for {workflow_id}")
    try:
        response = requests.get(f"{BASE_URL}/api/requests/{workflow_id}")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
    except Exception as e:
        print(f"ERROR: {e}")

print("\n" + "=" * 60)
print("Tests Complete")
print("=" * 60)
