"""
Test API - Quick test script for HR Automation Workflow API

Tests all main endpoints to verify the system is working correctly.
"""

import requests
import json
from datetime import datetime, timedelta

# API Configuration
BASE_URL = "http://localhost:5000"
API_KEY = "test-api-key"

# ANSI Colors for output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'

def print_header(title):
    """Print a section header."""
    print(f"\n{BLUE}{'='*60}")
    print(f"{title}")
    print(f"{'='*60}{RESET}\n")

def print_success(message):
    """Print success message."""
    print(f"{GREEN}[OK] {message}{RESET}")

def print_error(message):
    """Print error message."""
    print(f"{RED}[FAIL] {message}{RESET}")

def print_info(message):
    """Print info message."""
    print(f"{YELLOW}[INFO] {message}{RESET}")

def test_health_check():
    """Test the health check endpoint."""
    print_header("Test 1: Health Check")
    
    try:
        response = requests.get(f"{BASE_URL}/health")
        
        if response.status_code == 200:
            data = response.json()
            print_success(f"Health check passed")
            print(f"  Status: {data.get('status')}")
            print(f"  Version: {data.get('version')}")
            print(f"  Timestamp: {data.get('timestamp')}")
            return True
        else:
            print_error(f"Health check failed with status {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print_error("Could not connect to API. Is the server running on port 5000?")
        print_info("Start the server with: python src/app.py")
        return False
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return False

def test_api_status():
    """Test the API status endpoint."""
    print_header("Test 2: API Status")
    
    try:
        response = requests.get(f"{BASE_URL}/api/status")
        
        if response.status_code == 200:
            data = response.json()
            print_success(f"API status retrieved")
            print(f"  API Version: {data.get('api_version')}")
            print(f"  Status: {data.get('status')}")
            print(f"  Available Endpoints:")
            for endpoint, path in data.get('endpoints', {}).items():
                print(f"    - {endpoint}: {path}")
            return True
        else:
            print_error(f"Failed with status {response.status_code}")
            return False
            
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return False

def test_submit_request():
    """Test submitting a new workflow request."""
    print_header("Test 3: Submit New Request (STAGE 1)")
    
    try:
        # Sample request data
        request_data = {
            "request_id": "TEST-REQ-001",
            "employee_id": "EMP-456",
            "employee_name": "Sarah Johnson",
            "current_role": "Developer",
            "new_role": "Senior Developer",
            "new_salary": 120000,
            "manager_id": "MGR-123",
            "manager_email": "john@company.com",
            "request_type": "role_change",
            "reason": "Performance review",
            "effective_date": "2025-02-01"
        }
        
        response = requests.post(f"{BASE_URL}/api/requests", json=request_data)
        
        if response.status_code == 201:
            data = response.json()
            workflow_id = data.get('workflow_id')
            print_success(f"Request submitted successfully")
            print(f"  Workflow ID: {workflow_id}")
            print(f"  Status: {data.get('status')}")
            print(f"  Approvers Required: {', '.join(data.get('approvers', []))}")
            return True, workflow_id
        else:
            print_error(f"Failed with status {response.status_code}")
            print(f"  Response: {response.text}")
            return False, None
            
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return False, None

def test_get_request(workflow_id):
    """Test retrieving request details."""
    print_header("Test 4: Get Request Details")
    
    if not workflow_id:
        print_info("Skipping - no workflow_id from previous test")
        return False
    
    try:
        response = requests.get(f"{BASE_URL}/api/requests/{workflow_id}")
        
        if response.status_code == 200:
            data = response.json()
            print_success(f"Request retrieved successfully")
            print(f"  Workflow ID: {data.get('workflow_id', 'N/A')}")
            print(f"  Status: {data.get('status', 'N/A')}")
            return True
        else:
            print_error(f"Failed with status {response.status_code}")
            return False
            
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return False

def test_get_approval_status(workflow_id):
    """Test checking approval status."""
    print_header("Test 5: Check Approval Status (STAGE 2)")
    
    if not workflow_id:
        print_info("Skipping - no workflow_id from previous test")
        return False
    
    try:
        response = requests.get(f"{BASE_URL}/api/requests/{workflow_id}/approvals")
        
        if response.status_code == 200:
            data = response.json()
            print_success(f"Approval status retrieved")
            print(f"  Workflow ID: {data.get('workflow_id', 'N/A')}")
            print(f"  All Approved: {data.get('all_approved', False)}")
            print(f"  Pending Approvals: {data.get('pending', [])}")
            return True
        else:
            print_error(f"Failed with status {response.status_code}")
            return False
            
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return False

def test_submit_approval(workflow_id):
    """Test submitting an approval."""
    print_header("Test 6: Submit Approval (STAGE 2)")
    
    if not workflow_id:
        print_info("Skipping - no workflow_id from previous test")
        return False
    
    try:
        approval_data = {
            "approved_by": "finance@company.com",
            "approved": True,
            "comments": "Approved for budget allocation"
        }
        
        response = requests.put(
            f"{BASE_URL}/api/requests/{workflow_id}/approve",
            json=approval_data
        )
        
        if response.status_code == 200:
            data = response.json()
            print_success(f"Approval recorded")
            print(f"  Workflow ID: {data.get('workflow_id')}")
            print(f"  All Approved: {data.get('all_approved')}")
            print(f"  Pending: {data.get('pending_approvals', [])}")
            return True
        else:
            print_error(f"Failed with status {response.status_code}")
            print(f"  Response: {response.text}")
            return False
            
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return False

def test_generate_document(workflow_id):
    """Test document generation."""
    print_header("Test 7: Generate Document (STAGE 3)")
    
    if not workflow_id:
        print_info("Skipping - no workflow_id from previous test")
        return False, None
    
    try:
        doc_data = {
            "template_type": "role_change",
            "employee_name": "Sarah Johnson",
            "new_role": "Senior Developer",
            "new_salary": 120000
        }
        
        response = requests.post(
            f"{BASE_URL}/api/requests/{workflow_id}/documents",
            json=doc_data
        )
        
        if response.status_code == 201:
            data = response.json()
            doc_id = data.get('document_id')
            print_success(f"Document generated")
            print(f"  Document ID: {doc_id}")
            print(f"  Status: {data.get('status')}")
            return True, doc_id
        else:
            print_error(f"Failed with status {response.status_code}")
            print(f"  Response: {response.text}")
            return False, None
            
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return False, None

def test_sync_permissions(workflow_id):
    """Test system synchronization."""
    print_header("Test 8: Sync to Systems (STAGE 4)")
    
    if not workflow_id:
        print_info("Skipping - no workflow_id from previous test")
        return False
    
    try:
        sync_data = {
            "workflow_id": workflow_id,
            "employee_id": "EMP-456",
            "new_role": "Senior Developer",
            "new_salary": 120000,
            "systems": ["adp", "active_directory", "access_control"]
        }
        
        response = requests.post(
            f"{BASE_URL}/api/permissions/sync",
            json=sync_data
        )
        
        if response.status_code == 200:
            data = response.json()
            print_success(f"Systems synchronized")
            print(f"  Sync ID: {data.get('sync_id')}")
            print(f"  Status: {data.get('status')}")
            print(f"  Results:")
            for system, result in data.get('results', {}).items():
                status = result.get('status', 'unknown')
                print(f"    - {system}: {status}")
            return True
        else:
            print_error(f"Failed with status {response.status_code}")
            print(f"  Response: {response.text}")
            return False
            
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return False

def test_audit_log(workflow_id):
    """Test audit logging."""
    print_header("Test 9: Log Audit Event")
    
    if not workflow_id:
        print_info("Skipping - no workflow_id from previous test")
        return False
    
    try:
        audit_data = {
            "event_type": "ROLE_CHANGE",
            "workflow_id": workflow_id,
            "user_id": "EMP-456",
            "action": "completed",
            "details": {
                "old_role": "Developer",
                "new_role": "Senior Developer",
                "old_salary": 100000,
                "new_salary": 120000
            }
        }
        
        response = requests.post(
            f"{BASE_URL}/api/audit/log",
            json=audit_data
        )
        
        if response.status_code == 201:
            data = response.json()
            print_success(f"Audit event logged")
            print(f"  Status: {data.get('status')}")
            print(f"  Message: {data.get('message')}")
            return True
        else:
            print_error(f"Failed with status {response.status_code}")
            return False
            
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return False

def test_workflow_history(workflow_id):
    """Test retrieving workflow history."""
    print_header("Test 10: Get Workflow History")
    
    if not workflow_id:
        print_info("Skipping - no workflow_id from previous test")
        return False
    
    try:
        response = requests.get(f"{BASE_URL}/api/requests/{workflow_id}/history")
        
        if response.status_code == 200:
            data = response.json()
            history = data.get('history', [])
            print_success(f"Workflow history retrieved")
            print(f"  Total Events: {len(history)}")
            for i, event in enumerate(history[:3], 1):  # Show first 3 events
                print(f"  Event {i}: {event.get('event_type', 'Unknown')}")
            return True
        else:
            print_error(f"Failed with status {response.status_code}")
            return False
            
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return False

def main():
    """Run all tests."""
    print(f"\n{BLUE}")
    print("=" * 60)
    print("HR Automation Workflow API - Test Suite")
    print("Testing all 4 stages of the pipeline")
    print("=" * 60)
    print(f"{RESET}\n")

    
    results = {
        "passed": 0,
        "failed": 0,
        "skipped": 0
    }
    
    # Run health check first
    if not test_health_check():
        print_error("Cannot continue - API server is not responding")
        return
    
    results["passed"] += 1
    
    # Run API status check
    if test_api_status():
        results["passed"] += 1
    else:
        results["failed"] += 1
    
    # Test Stage 1: Submit Request
    success, workflow_id = test_submit_request()
    if success:
        results["passed"] += 1
    else:
        results["failed"] += 1
    
    # Test getting request details
    if test_get_request(workflow_id):
        results["passed"] += 1
    else:
        results["failed"] += 1
    
    # Test Stage 2: Check Approval Status
    if test_get_approval_status(workflow_id):
        results["passed"] += 1
    else:
        results["failed"] += 1
    
    # Test Stage 2: Submit Approval
    if test_submit_approval(workflow_id):
        results["passed"] += 1
    else:
        results["failed"] += 1
    
    # Test Stage 3: Generate Document
    success, doc_id = test_generate_document(workflow_id)
    if success:
        results["passed"] += 1
    else:
        results["failed"] += 1
    
    # Test Stage 4: Sync Permissions
    if test_sync_permissions(workflow_id):
        results["passed"] += 1
    else:
        results["failed"] += 1
    
    # Test Audit Logging
    if test_audit_log(workflow_id):
        results["passed"] += 1
    else:
        results["failed"] += 1
    
    # Test Workflow History
    if test_workflow_history(workflow_id):
        results["passed"] += 1
    else:
        results["failed"] += 1
    
    # Print Summary
    print_header("Test Summary")
    print(f"{GREEN}Passed: {results['passed']}{RESET}")
    if results["failed"] > 0:
        print(f"{RED}Failed: {results['failed']}{RESET}")
    print(f"\nTotal Tests: {results['passed'] + results['failed']}")
    
    if results["failed"] == 0 and results["passed"] > 0:
        print(f"\n{GREEN}{'='*60}")
        print("[SUCCESS] All tests passed! Your API is working correctly.")
        print(f"{'='*60}{RESET}\n")
    else:
        print(f"\n{YELLOW}Some tests failed. Check the output above for details.{RESET}\n")

if __name__ == '__main__':
    main()
