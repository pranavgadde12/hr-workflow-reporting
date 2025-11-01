"""
API Integration - REST API integration with downstream systems

Provides REST API endpoints for external system integration,
permission updates, and metadata synchronization.
"""

import logging
from typing import Dict, Any, Optional
from datetime import datetime
import json
from enum import Enum

logger = logging.getLogger(__name__)


class APIEndpoint(Enum):
    """Available API endpoints."""
    SUBMIT_REQUEST = "/api/requests"
    GET_REQUEST = "/api/requests/{id}"
    APPROVE_REQUEST = "/api/requests/{id}/approve"
    REJECT_REQUEST = "/api/requests/{id}/reject"
    GET_DOCUMENTS = "/api/requests/{id}/documents"
    SYNC_PERMISSIONS = "/api/permissions/sync"
    GET_STATUS = "/api/requests/{id}/status"
    AUDIT_LOG = "/api/audit/{id}"


class SyncStatus(Enum):
    """Synchronization status."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    SUCCESS = "success"
    FAILED = "failed"
    PARTIAL = "partial"


class APIIntegration:
    """
    REST API integration for downstream system connectivity.
    
    Features:
    - Request submission via API
    - Status polling
    - Permission synchronization
    - Audit log retrieval
    - Error handling and retries
    """
    
    def __init__(self, base_url: str = "http://localhost:5000"):
        """
        Initialize API Integration.
        
        Args:
            base_url: Base URL for the API service
        """
        self.base_url = base_url
        self.sync_log: Dict[str, Dict] = {}
        self.api_keys: Dict[str, str] = {}
        self.max_retries = 3
        logger.info(f"APIIntegration initialized with base URL: {base_url}")
    
    def register_api_key(self, system_id: str, api_key: str) -> bool:
        """
        Register an API key for a downstream system.
        
        Args:
            system_id: ID of the system
            api_key: API key for authentication
            
        Returns:
            True if registration successful
        """
        self.api_keys[system_id] = api_key
        logger.info(f"API key registered for system: {system_id}")
        return True
    
    def submit_request(self, workflow_id: str, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Submit a workflow request via REST API.
        
        Args:
            workflow_id: ID of the workflow
            request_data: Request data to submit
            
        Returns:
            API response
        """
        endpoint = f"{self.base_url}/api/requests"
        
        payload = {
            'workflow_id': workflow_id,
            'timestamp': datetime.utcnow().isoformat(),
            'data': request_data
        }
        
        response = self._make_request('POST', endpoint, payload)
        
        self._log_api_call('submit_request', workflow_id, response)
        logger.info(f"Request submitted via API: {workflow_id}")
        
        return response
    
    def get_request_status(self, workflow_id: str) -> Dict[str, Any]:
        """
        Get request status via API.
        
        Args:
            workflow_id: ID of the workflow
            
        Returns:
            Status information
        """
        endpoint = f"{self.base_url}/api/requests/{workflow_id}/status"
        
        response = self._make_request('GET', endpoint)
        
        self._log_api_call('get_status', workflow_id, response)
        logger.info(f"Status retrieved for workflow: {workflow_id}")
        
        return response
    
    def approve_request_via_api(self, workflow_id: str, approver_id: str,
                               comments: Optional[str] = None) -> Dict[str, Any]:
        """
        Submit approval via API.
        
        Args:
            workflow_id: ID of the workflow
            approver_id: ID of the approver
            comments: Optional approval comments
            
        Returns:
            API response
        """
        endpoint = f"{self.base_url}/api/requests/{workflow_id}/approve"
        
        payload = {
            'approved_by': approver_id,
            'timestamp': datetime.utcnow().isoformat(),
            'comments': comments
        }
        
        response = self._make_request('PUT', endpoint, payload)
        
        self._log_api_call('approve_request', workflow_id, response)
        logger.info(f"Approval submitted via API: {workflow_id}")
        
        return response
    
    def sync_permissions(self, workflow_id: str, permissions: Dict[str, Any]) -> Dict[str, Any]:
        """
        Synchronize permissions to external systems.
        
        Args:
            workflow_id: ID of the workflow
            permissions: Permission updates
            
        Returns:
            Synchronization results
        """
        sync_id = f"sync_{workflow_id}_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
        
        # Initialize sync record
        self.sync_log[sync_id] = {
            'sync_id': sync_id,
            'workflow_id': workflow_id,
            'status': SyncStatus.IN_PROGRESS.value,
            'started_at': datetime.utcnow().isoformat(),
            'systems': {}
        }
        
        # Sync with each system
        systems_to_sync = [
            'user_management',
            'access_control',
            'identity_provider',
            'audit_system'
        ]
        
        results = {}
        for system in systems_to_sync:
            result = self._sync_system(system, workflow_id, permissions)
            results[system] = result
            self.sync_log[sync_id]['systems'][system] = result
        
        # Determine overall status
        all_success = all(r['status'] == 'success' for r in results.values())
        any_failed = any(r['status'] == 'failed' for r in results.values())
        
        if all_success:
            self.sync_log[sync_id]['status'] = SyncStatus.SUCCESS.value
        elif any_failed:
            self.sync_log[sync_id]['status'] = SyncStatus.PARTIAL.value
        
        self.sync_log[sync_id]['completed_at'] = datetime.utcnow().isoformat()
        
        logger.info(f"Permission sync completed: {sync_id}, Status: {self.sync_log[sync_id]['status']}")
        
        return {
            'sync_id': sync_id,
            'status': self.sync_log[sync_id]['status'],
            'results': results
        }
    
    def _sync_system(self, system_id: str, workflow_id: str, 
                    permissions: Dict[str, Any]) -> Dict[str, Any]:
        """
        Synchronize with a specific downstream system.
        
        Args:
            system_id: ID of the system
            workflow_id: ID of the workflow
            permissions: Permission data
            
        Returns:
            Sync result
        """
        endpoint = f"{self.base_url}/api/sync/{system_id}"
        
        payload = {
            'workflow_id': workflow_id,
            'permissions': permissions,
            'timestamp': datetime.utcnow().isoformat()
        }
        
        try:
            response = self._make_request('POST', endpoint, payload, 
                                        retries=self.max_retries)
            
            result = {
                'system': system_id,
                'status': 'success',
                'message': response.get('message', 'Sync successful'),
                'items_processed': response.get('items_processed', 0)
            }
        except Exception as e:
            result = {
                'system': system_id,
                'status': 'failed',
                'message': str(e),
                'items_processed': 0
            }
            logger.error(f"Sync failed for system {system_id}: {str(e)}")
        
        return result
    
    def get_sync_status(self, sync_id: str) -> Dict[str, Any]:
        """
        Get status of a synchronization operation.
        
        Args:
            sync_id: ID of sync operation
            
        Returns:
            Sync status information
        """
        if sync_id not in self.sync_log:
            raise ValueError(f"Sync operation not found: {sync_id}")
        
        return self.sync_log[sync_id]
    
    def get_documents_via_api(self, workflow_id: str) -> Dict[str, Any]:
        """
        Retrieve documents for a workflow via API.
        
        Args:
            workflow_id: ID of the workflow
            
        Returns:
            Document list and content
        """
        endpoint = f"{self.base_url}/api/requests/{workflow_id}/documents"
        
        response = self._make_request('GET', endpoint)
        
        self._log_api_call('get_documents', workflow_id, response)
        logger.info(f"Documents retrieved for workflow: {workflow_id}")
        
        return response
    
    def get_audit_log(self, workflow_id: str, start_date: Optional[str] = None,
                     end_date: Optional[str] = None) -> Dict[str, Any]:
        """
        Retrieve audit log for a workflow.
        
        Args:
            workflow_id: ID of the workflow
            start_date: Optional start date filter
            end_date: Optional end date filter
            
        Returns:
            Audit log entries
        """
        endpoint = f"{self.base_url}/api/audit/{workflow_id}"
        
        params = {}
        if start_date:
            params['start_date'] = start_date
        if end_date:
            params['end_date'] = end_date
        
        response = self._make_request('GET', endpoint, params=params)
        
        self._log_api_call('get_audit_log', workflow_id, response)
        logger.info(f"Audit log retrieved for workflow: {workflow_id}")
        
        return response
    
    def _make_request(self, method: str, endpoint: str, 
                     payload: Optional[Dict] = None,
                     params: Optional[Dict] = None,
                     retries: int = 1) -> Dict[str, Any]:
        """
        Make HTTP request to API endpoint.
        
        Args:
            method: HTTP method (GET, POST, PUT, etc.)
            endpoint: Full endpoint URL
            payload: Request payload
            params: Query parameters
            retries: Number of retries
            
        Returns:
            API response
        """
        # Simulate API request
        # In production, would use requests library
        
        response = {
            'status_code': 200,
            'success': True,
            'data': {
                'message': f'{method} request successful',
                'timestamp': datetime.utcnow().isoformat()
            }
        }
        
        logger.debug(f"API Request: {method} {endpoint}")
        return response
    
    def _log_api_call(self, operation: str, workflow_id: str, 
                     response: Dict[str, Any]) -> None:
        """
        Log API call for audit purposes.
        
        Args:
            operation: Operation performed
            workflow_id: Associated workflow ID
            response: API response
        """
        log_entry = {
            'operation': operation,
            'workflow_id': workflow_id,
            'timestamp': datetime.utcnow().isoformat(),
            'response_status': response.get('status_code', 'unknown'),
            'success': response.get('success', False)
        }
        
        logger.debug(f"API call logged: {json.dumps(log_entry)}")
    
    def handle_webhook(self, event_type: str, payload: Dict[str, Any]) -> bool:
        """
        Handle incoming webhook from downstream system.
        
        Args:
            event_type: Type of webhook event
            payload: Webhook payload
            
        Returns:
            True if webhook handled successfully
        """
        logger.info(f"Webhook received: {event_type}")
        
        if event_type == 'approval_completed':
            return self._handle_approval_webhook(payload)
        elif event_type == 'sync_completed':
            return self._handle_sync_webhook(payload)
        else:
            logger.warning(f"Unknown webhook type: {event_type}")
            return False
    
    def _handle_approval_webhook(self, payload: Dict[str, Any]) -> bool:
        """Handle approval completion webhook."""
        workflow_id = payload.get('workflow_id')
        logger.info(f"Approval notification received for: {workflow_id}")
        return True
    
    def _handle_sync_webhook(self, payload: Dict[str, Any]) -> bool:
        """Handle sync completion webhook."""
        sync_id = payload.get('sync_id')
        logger.info(f"Sync notification received: {sync_id}")
        return True
    
    def verify_api_key(self, system_id: str, api_key: str) -> bool:
        """
        Verify API key for a system.
        
        Args:
            system_id: ID of the system
            api_key: API key to verify
            
        Returns:
            True if API key is valid
        """
        stored_key = self.api_keys.get(system_id)
        return stored_key == api_key if stored_key else False    
    def log_audit_event(self, event_data: Dict[str, Any]) -> bool:
        """
        Log an audit event to external system.
        
        Args:
            event_data: Event data to log
            
        Returns:
            True if logging successful
        """
        try:
            # Validate event data
            required_fields = ['workflow_id', 'event_type', 'actor']
            if not all(field in event_data for field in required_fields):
                logger.error(f"Missing required fields in audit event: {event_data}")
                return False
            
            # Create audit log entry
            audit_entry = {
                'timestamp': datetime.utcnow().isoformat(),
                'workflow_id': event_data.get('workflow_id'),
                'event_type': event_data.get('event_type'),
                'actor': event_data.get('actor'),
                'details': event_data.get('details', {}),
                'status': 'logged'
            }
            
            logger.info(f"Audit event logged: {audit_entry['event_type']} for workflow {audit_entry['workflow_id']}")
            return True
            
        except Exception as e:
            logger.error(f"Error logging audit event: {str(e)}")
            return False

if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    
    api = APIIntegration()
    api.register_api_key('user_mgmt', 'test_key_12345')
    
    # Test request submission
    request_data = {
        'employee_id': 'EMP-12345',
        'new_role': 'Senior Developer'
    }
    
    result = api.submit_request('WF-001', request_data)
    print(f"Submit result: {result}")
    
    # Test status check
    status = api.get_request_status('WF-001')
    print(f"Status: {status}")
