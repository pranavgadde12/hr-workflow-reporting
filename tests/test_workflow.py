"""
Tests for Workflow Manager module
"""

import pytest
from datetime import datetime
from src.workflow_manager import WorkflowManager, WorkflowStatus, RequestType


@pytest.fixture
def workflow_manager():
    """Create a workflow manager instance for testing."""
    return WorkflowManager()


@pytest.fixture
def sample_request():
    """Create a sample role change request."""
    return {
        'request_id': 'TEST-REQ-001',
        'employee_id': 'EMP-12345',
        'request_type': 'role_change',
        'new_role': 'Senior Developer',
        'manager_id': 'MGR-001',
        'reason': 'Career progression'
    }


class TestWorkflowSubmission:
    
    def test_submit_request_success(self, workflow_manager, sample_request):
        """Test successful request submission."""
        workflow_id = workflow_manager.submit_request(sample_request)
        
        assert workflow_id is not None
        assert len(workflow_id) > 0
        assert workflow_id in workflow_manager.workflows
    
    def test_submit_request_missing_field(self, workflow_manager):
        """Test submission with missing required field."""
        incomplete_request = {
            'employee_id': 'EMP-12345',
            # Missing required fields
        }
        
        with pytest.raises(ValueError):
            workflow_manager.submit_request(incomplete_request)
    
    def test_submit_request_invalid_type(self, workflow_manager):
        """Test submission with invalid request type."""
        invalid_request = {
            'request_id': 'TEST-001',
            'employee_id': 'EMP-12345',
            'request_type': 'invalid_type',
            'manager_id': 'MGR-001'
        }
        
        with pytest.raises(ValueError):
            workflow_manager.submit_request(invalid_request)


class TestWorkflowValidation:
    
    def test_validate_workflow_success(self, workflow_manager, sample_request):
        """Test successful workflow validation."""
        workflow_id = workflow_manager.submit_request(sample_request)
        is_valid = workflow_manager.validate_workflow(workflow_id)
        
        assert is_valid is True
    
    def test_get_status(self, workflow_manager, sample_request):
        """Test getting workflow status."""
        workflow_id = workflow_manager.submit_request(sample_request)
        status = workflow_manager.get_status(workflow_id)
        
        assert status['workflow_id'] == workflow_id
        assert status['stage'] == WorkflowStatus.SUBMITTED.value


class TestApprovalRouting:
    
    def test_route_for_approval(self, workflow_manager, sample_request):
        """Test approval routing."""
        workflow_id = workflow_manager.submit_request(sample_request)
        routing = workflow_manager.route_for_approval(workflow_id)
        
        assert 'approvers' in routing
        assert 'manager' in routing['approvers']


class TestApproval:
    
    def test_approve_request(self, workflow_manager, sample_request):
        """Test request approval."""
        workflow_id = workflow_manager.submit_request(sample_request)
        workflow_manager.validate_workflow(workflow_id)
        workflow_manager.route_for_approval(workflow_id)
        
        result = workflow_manager.approve_request(
            workflow_id,
            approved_by='MGR-001',
            comments='Approved'
        )
        
        assert result is True
        status = workflow_manager.get_status(workflow_id)
        assert status['stage'] == WorkflowStatus.APPROVED.value
    
    def test_reject_request(self, workflow_manager, sample_request):
        """Test request rejection."""
        workflow_id = workflow_manager.submit_request(sample_request)
        
        result = workflow_manager.reject_request(
            workflow_id,
            rejected_by='MGR-001',
            reason='Not appropriate timing'
        )
        
        assert result is True
        status = workflow_manager.get_status(workflow_id)
        assert status['stage'] == WorkflowStatus.REJECTED.value


class TestDocumentGeneration:
    
    def test_generate_documents(self, workflow_manager, sample_request):
        """Test document generation."""
        workflow_id = workflow_manager.submit_request(sample_request)
        workflow_manager.validate_workflow(workflow_id)
        workflow_manager.approve_request(workflow_id, 'MGR-001')
        
        documents = workflow_manager.generate_documents(workflow_id)
        
        assert len(documents) > 0
        assert all(isinstance(doc, str) for doc in documents)


class TestAuditLogging:
    
    def test_audit_trail(self, workflow_manager, sample_request):
        """Test audit trail logging."""
        workflow_id = workflow_manager.submit_request(sample_request)
        
        audit_trail = workflow_manager.get_audit_trail(workflow_id)
        
        assert len(audit_trail) > 0
        assert any(entry['action'] == 'REQUEST_SUBMITTED' for entry in audit_trail)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
