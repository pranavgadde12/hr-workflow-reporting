"""
HR Automation Workflow - Main Workflow Manager Module

Orchestrates the entire workflow for role and access change requests,
including intake, validation, approval routing, document generation,
and downstream system integration.
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from enum import Enum
import json
import uuid

logger = logging.getLogger(__name__)


class WorkflowStatus(Enum):
    """Workflow execution states."""
    SUBMITTED = "submitted"
    VALIDATING = "validating"
    PENDING_APPROVAL = "pending_approval"
    ESCALATED = "escalated"
    APPROVED = "approved"
    REJECTED = "rejected"
    GENERATING_DOCS = "generating_docs"
    SYNCING = "syncing"
    COMPLETED = "completed"
    CLOSED = "closed"


class RequestType(Enum):
    """Types of requests supported."""
    ROLE_CHANGE = "role_change"
    ACCESS_REQUEST = "access_request"
    PERMISSION_UPDATE = "permission_update"
    DOCUMENTATION = "documentation"
    BULK_OPERATION = "bulk_operation"


class WorkflowManager:
    """
    Main workflow orchestrator for role and access change management.
    
    Handles:
    - Request intake and validation
    - Approval routing and tracking
    - Document generation
    - System integration
    - Audit logging
    """
    
    def __init__(self, config_path: str = 'config/config.yaml'):
        """
        Initialize the Workflow Manager.
        
        Args:
            config_path: Path to configuration file
        """
        self.config_path = config_path
        self.workflows: Dict[str, Dict] = {}
        self.audit_logs: List[Dict] = []
        logger.info(f"WorkflowManager initialized with config: {config_path}")
    
    def submit_request(self, request: Dict[str, Any]) -> str:
        """
        Submit a new workflow request.
        
        Args:
            request: Request data dictionary
            
        Returns:
            Workflow ID (unique identifier)
            
        Raises:
            ValueError: If request data is invalid
        """
        # Validate input
        self._validate_request(request)
        
        # Generate workflow ID
        workflow_id = str(uuid.uuid4())
        
        # Create workflow record
        workflow = {
            'workflow_id': workflow_id,
            'status': WorkflowStatus.SUBMITTED.value,
            'request': request,
            'created_at': datetime.utcnow().isoformat(),
            'updated_at': datetime.utcnow().isoformat(),
            'approvals': [],
            'documents': [],
            'audit_trail': []
        }
        
        self.workflows[workflow_id] = workflow
        
        # Log audit entry
        self._log_audit(workflow_id, 'REQUEST_SUBMITTED', request)
        
        logger.info(f"Request submitted - Workflow ID: {workflow_id}")
        return workflow_id
    
    def _validate_request(self, request: Dict[str, Any]) -> bool:
        """
        Validate request structure and business rules.
        
        Args:
            request: Request data to validate
            
        Returns:
            True if valid
            
        Raises:
            ValueError: If validation fails
        """
        required_fields = ['request_id', 'employee_id', 'request_type', 'manager_id']
        
        for field in required_fields:
            if field not in request:
                raise ValueError(f"Missing required field: {field}")
        
        # Validate request type
        try:
            RequestType[request['request_type'].upper()]
        except KeyError:
            raise ValueError(f"Invalid request type: {request['request_type']}")
        
        logger.debug(f"Request validation passed for: {request['request_id']}")
        return True
    
    def validate_workflow(self, workflow_id: str) -> bool:
        """
        Perform business rule validation on workflow.
        
        Args:
            workflow_id: ID of workflow to validate
            
        Returns:
            True if validation passes
        """
        if workflow_id not in self.workflows:
            raise ValueError(f"Workflow not found: {workflow_id}")
        
        workflow = self.workflows[workflow_id]
        workflow['status'] = WorkflowStatus.VALIDATING.value
        
        # Perform validation checks
        is_valid = self._run_validation_rules(workflow)
        
        if is_valid:
            workflow['status'] = WorkflowStatus.PENDING_APPROVAL.value
            self._log_audit(workflow_id, 'VALIDATION_PASSED')
        else:
            workflow['status'] = WorkflowStatus.REJECTED.value
            self._log_audit(workflow_id, 'VALIDATION_FAILED')
        
        return is_valid
    
    def _run_validation_rules(self, workflow: Dict) -> bool:
        """
        Execute configured validation rules.
        
        Args:
            workflow: Workflow to validate
            
        Returns:
            True if all rules pass
        """
        request = workflow['request']
        
        # Rule 1: Employee must exist
        if not self._employee_exists(request['employee_id']):
            logger.warning(f"Employee not found: {request['employee_id']}")
            return False
        
        # Rule 2: Manager must be valid
        if not self._manager_is_valid(request['manager_id']):
            logger.warning(f"Manager not valid: {request['manager_id']}")
            return False
        
        # Rule 3: Role must be available
        if 'new_role' in request and not self._role_is_available(request['new_role']):
            logger.warning(f"Role not available: {request['new_role']}")
            return False
        
        return True
    
    def _employee_exists(self, employee_id: str) -> bool:
        """Check if employee exists in system."""
        # This would integrate with actual HR system
        return True  # Placeholder
    
    def _manager_is_valid(self, manager_id: str) -> bool:
        """Check if manager is valid and has authority."""
        # This would integrate with actual HR system
        return True  # Placeholder
    
    def _role_is_available(self, role: str) -> bool:
        """Check if role is available and valid."""
        # This would check role registry
        return True  # Placeholder
    
    def route_for_approval(self, workflow_id: str) -> Dict[str, Any]:
        """
        Determine approval routing based on business rules.
        
        Args:
            workflow_id: ID of workflow to route
            
        Returns:
            Approval routing information
        """
        if workflow_id not in self.workflows:
            raise ValueError(f"Workflow not found: {workflow_id}")
        
        workflow = self.workflows[workflow_id]
        request = workflow['request']
        
        approvers = {
            'manager': request['manager_id'],
            'compliance': None,
            'executive': None
        }
        
        # Determine if compliance review needed
        if self._requires_compliance_review(request):
            approvers['compliance'] = 'compliance_team@example.com'
        
        # Determine if executive approval needed
        if self._requires_executive_approval(request):
            approvers['executive'] = 'executive_team@example.com'
        
        routing = {
            'approvers': approvers,
            'required_approvals': sum(1 for v in approvers.values() if v),
            'escalation_flag': self._should_escalate(request)
        }
        
        self._log_audit(workflow_id, 'APPROVAL_ROUTED', routing)
        logger.info(f"Approval routing determined for {workflow_id}: {approvers}")
        
        return routing
    
    def _requires_compliance_review(self, request: Dict) -> bool:
        """Check if request requires compliance review."""
        # Security roles require compliance
        security_roles = ['Security Admin', 'System Admin', 'Database Admin']
        return request.get('new_role', '') in security_roles
    
    def _requires_executive_approval(self, request: Dict) -> bool:
        """Check if request requires executive approval."""
        # Executive roles and salary changes require executive approval
        executive_roles = ['VP', 'Director', 'C-Level']
        return any(exec_role in request.get('new_role', '') for exec_role in executive_roles)
    
    def _should_escalate(self, request: Dict) -> bool:
        """Determine if request should be escalated."""
        # Escalate if high-risk change
        return request.get('risk_level', 'LOW') == 'HIGH'
    
    def approve_request(self, workflow_id: str, approved_by: str, 
                       comments: Optional[str] = None) -> bool:
        """
        Approve a workflow request.
        
        Args:
            workflow_id: ID of workflow to approve
            approved_by: ID of approver
            comments: Optional approval comments
            
        Returns:
            True if approval successful
        """
        if workflow_id not in self.workflows:
            raise ValueError(f"Workflow not found: {workflow_id}")
        
        workflow = self.workflows[workflow_id]
        
        approval_record = {
            'approved_by': approved_by,
            'timestamp': datetime.utcnow().isoformat(),
            'comments': comments,
            'status': 'approved'
        }
        
        workflow['approvals'].append(approval_record)
        workflow['status'] = WorkflowStatus.APPROVED.value
        workflow['updated_at'] = datetime.utcnow().isoformat()
        
        self._log_audit(workflow_id, 'REQUEST_APPROVED', 
                       {'approved_by': approved_by, 'comments': comments})
        
        logger.info(f"Request approved - Workflow ID: {workflow_id}, By: {approved_by}")
        return True
    
    def reject_request(self, workflow_id: str, rejected_by: str, 
                      reason: Optional[str] = None) -> bool:
        """
        Reject a workflow request.
        
        Args:
            workflow_id: ID of workflow to reject
            rejected_by: ID of rejector
            reason: Reason for rejection
            
        Returns:
            True if rejection successful
        """
        if workflow_id not in self.workflows:
            raise ValueError(f"Workflow not found: {workflow_id}")
        
        workflow = self.workflows[workflow_id]
        workflow['status'] = WorkflowStatus.REJECTED.value
        workflow['updated_at'] = datetime.utcnow().isoformat()
        
        self._log_audit(workflow_id, 'REQUEST_REJECTED', 
                       {'rejected_by': rejected_by, 'reason': reason})
        
        logger.info(f"Request rejected - Workflow ID: {workflow_id}")
        return True
    
    def generate_documents(self, workflow_id: str) -> List[str]:
        """
        Generate standardized documents for approved request.
        
        Args:
            workflow_id: ID of workflow
            
        Returns:
            List of generated document paths
        """
        if workflow_id not in self.workflows:
            raise ValueError(f"Workflow not found: {workflow_id}")
        
        workflow = self.workflows[workflow_id]
        request = workflow['request']
        
        workflow['status'] = WorkflowStatus.GENERATING_DOCS.value
        
        documents = []
        
        # Generate based on request type
        if request['request_type'] == 'role_change':
            documents.append(self._generate_role_change_doc(workflow_id, request))
        
        if request['request_type'] == 'access_request':
            documents.append(self._generate_access_request_doc(workflow_id, request))
        
        # Generate audit report
        documents.append(self._generate_audit_report(workflow_id))
        
        workflow['documents'] = documents
        self._log_audit(workflow_id, 'DOCUMENTS_GENERATED', 
                       {'document_count': len(documents)})
        
        logger.info(f"Documents generated for {workflow_id}: {len(documents)} files")
        return documents
    
    def _generate_role_change_doc(self, workflow_id: str, request: Dict) -> str:
        """Generate role change document."""
        doc_id = f"{workflow_id}_role_change.docx"
        logger.debug(f"Generated role change document: {doc_id}")
        return doc_id
    
    def _generate_access_request_doc(self, workflow_id: str, request: Dict) -> str:
        """Generate access request document."""
        doc_id = f"{workflow_id}_access_request.docx"
        logger.debug(f"Generated access request document: {doc_id}")
        return doc_id
    
    def _generate_audit_report(self, workflow_id: str) -> str:
        """Generate audit trail report."""
        report_id = f"{workflow_id}_audit_report.pdf"
        logger.debug(f"Generated audit report: {report_id}")
        return report_id
    
    def sync_with_systems(self, workflow_id: str) -> Dict[str, Any]:
        """
        Synchronize workflow results with downstream systems.
        
        Args:
            workflow_id: ID of workflow
            
        Returns:
            Sync status and results
        """
        if workflow_id not in self.workflows:
            raise ValueError(f"Workflow not found: {workflow_id}")
        
        workflow = self.workflows[workflow_id]
        request = workflow['request']
        
        workflow['status'] = WorkflowStatus.SYNCING.value
        
        sync_results = {
            'user_management': self._sync_user_management(request),
            'access_control': self._sync_access_control(request),
            'payroll': self._sync_payroll(request),
            'audit_system': self._sync_audit_system(workflow_id)
        }
        
        workflow['status'] = WorkflowStatus.COMPLETED.value
        workflow['updated_at'] = datetime.utcnow().isoformat()
        
        self._log_audit(workflow_id, 'SYSTEM_SYNC_COMPLETED', sync_results)
        
        logger.info(f"System synchronization completed for {workflow_id}")
        return sync_results
    
    def _sync_user_management(self, request: Dict) -> Dict[str, Any]:
        """Sync with user management system."""
        return {'status': 'success', 'timestamp': datetime.utcnow().isoformat()}
    
    def _sync_access_control(self, request: Dict) -> Dict[str, Any]:
        """Sync with access control system."""
        return {'status': 'success', 'permissions_updated': 0}
    
    def _sync_payroll(self, request: Dict) -> Dict[str, Any]:
        """Sync with payroll system if applicable."""
        return {'status': 'skipped', 'reason': 'No salary change'}
    
    def _sync_audit_system(self, workflow_id: str) -> Dict[str, Any]:
        """Sync with audit logging system."""
        return {'status': 'success', 'audit_id': workflow_id}
    
    def get_status(self, workflow_id: str) -> Dict[str, Any]:
        """
        Get current status of workflow.
        
        Args:
            workflow_id: ID of workflow
            
        Returns:
            Status information
        """
        if workflow_id not in self.workflows:
            raise ValueError(f"Workflow not found: {workflow_id}")
        
        workflow = self.workflows[workflow_id]
        return {
            'workflow_id': workflow_id,
            'stage': workflow['status'],
            'created_at': workflow['created_at'],
            'updated_at': workflow['updated_at'],
            'approvals_count': len(workflow['approvals']),
            'documents_count': len(workflow['documents'])
        }
    
    def _log_audit(self, workflow_id: str, action: str, 
                  details: Optional[Dict] = None) -> None:
        """
        Log audit entry for compliance tracking.
        
        Args:
            workflow_id: ID of workflow
            action: Action being logged
            details: Additional details to log
        """
        audit_entry = {
            'workflow_id': workflow_id,
            'action': action,
            'timestamp': datetime.utcnow().isoformat(),
            'details': details or {}
        }
        
        self.audit_logs.append(audit_entry)
        logger.debug(f"Audit logged - {action} for {workflow_id}")
    
    def get_audit_trail(self, workflow_id: str) -> List[Dict]:
        """
        Retrieve audit trail for a workflow.
        
        Args:
            workflow_id: ID of workflow
            
        Returns:
            List of audit entries
        """
        if workflow_id not in self.workflows:
            raise ValueError(f"Workflow not found: {workflow_id}")
        
        return [entry for entry in self.audit_logs 
                if entry['workflow_id'] == workflow_id]
    
    def check_workflow_status(self, workflow_id: str) -> Dict[str, Any]:
        """
        Check the current status of a workflow.
        
        Args:
            workflow_id: ID of workflow to check
            
        Returns:
            Workflow status dictionary
            
        Raises:
            ValueError: If workflow not found
        """
        if workflow_id not in self.workflows:
            raise ValueError(f"Workflow not found: {workflow_id}")
        
        workflow = self.workflows[workflow_id]
        
        return {
            'workflow_id': workflow_id,
            'status': workflow.get('status'),
            'request': workflow.get('request'),
            'created_at': workflow.get('created_at'),
            'updated_at': workflow.get('updated_at'),
            'approvals': workflow.get('approvals', []),
            'documents': workflow.get('documents', []),
            'audit_trail': self.get_audit_trail(workflow_id)
        }
    
    def complete_workflow(self, workflow_id: str) -> bool:
        """
        Mark a workflow as completed.
        
        Args:
            workflow_id: ID of workflow to complete
            
        Returns:
            True if successful
        """
        if workflow_id not in self.workflows:
            raise ValueError(f"Workflow not found: {workflow_id}")
        
        workflow = self.workflows[workflow_id]
        workflow['status'] = WorkflowStatus.COMPLETED.value
        workflow['updated_at'] = datetime.utcnow().isoformat()
        
        self._log_audit(workflow_id, 'WORKFLOW_COMPLETED')
        logger.info(f"Workflow completed: {workflow_id}")
        
        return True


if __name__ == '__main__':
    # Example usage
    logging.basicConfig(level=logging.INFO)
    
    wf = WorkflowManager()
    
    request = {
        'request_id': 'REQ-2025-001',
        'employee_id': 'EMP-12345',
        'request_type': 'role_change',
        'new_role': 'Senior Developer',
        'manager_id': 'MGR-001',
        'reason': 'Career progression'
    }
    
    workflow_id = wf.submit_request(request)
    print(f"Created workflow: {workflow_id}")
    
    status = wf.get_status(workflow_id)
    print(f"Status: {status}")
