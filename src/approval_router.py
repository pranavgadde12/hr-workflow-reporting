"""
Approval Router - Intelligent routing and approval tracking module

Manages approval routing logic, escalations, and approval checkpoints
based on business rules and organizational hierarchy.
"""

import logging
from typing import Dict, List, Optional, Any
from enum import Enum
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class ApprovalLevel(Enum):
    """Approval hierarchy levels."""
    MANAGER = "manager"
    COMPLIANCE = "compliance"
    EXECUTIVE = "executive"
    ESCALATION = "escalation"


class ApprovalStatus(Enum):
    """Approval statuses."""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    ESCALATED = "escalated"


class ApprovalRouter:
    """
    Intelligent approval routing system.
    
    Handles:
    - Dynamic approval path determination
    - Escalation logic
    - Approval tracking and history
    - Time-based escalation
    - Manager and compliance checkpoints
    """
    
    def __init__(self, config_path: str = 'config/approval_rules.yaml'):
        """
        Initialize Approval Router.
        
        Args:
            config_path: Path to approval rules configuration
        """
        self.config_path = config_path
        self.approval_cache: Dict[str, Dict] = {}
        self.escalation_timeout_days = 5
        logger.info(f"ApprovalRouter initialized with config: {config_path}")
    
    def determine_approval_path(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """
        Determine the approval path for a request based on rules.
        
        Args:
            request: Request data
            
        Returns:
            Approval path specification
        """
        approval_path = {
            'levels': [],
            'required_count': 0,
            'parallel': False,
            'sequence': []
        }
        
        # Manager approval always required
        approval_path['levels'].append({
            'level': ApprovalLevel.MANAGER.value,
            'approver': request.get('manager_id'),
            'required': True
        })
        
        # Determine compliance approval need
        if self._requires_compliance_approval(request):
            approval_path['levels'].append({
                'level': ApprovalLevel.COMPLIANCE.value,
                'approver': 'compliance_team',
                'required': True
            })
        
        # Determine executive approval need
        if self._requires_executive_approval(request):
            approval_path['levels'].append({
                'level': ApprovalLevel.EXECUTIVE.value,
                'approver': 'executive_team',
                'required': True
            })
        
        # Determine if parallel approval is possible
        approval_path['parallel'] = self._can_approve_in_parallel(request)
        approval_path['required_count'] = len(approval_path['levels'])
        
        logger.info(f"Approval path determined: {len(approval_path['levels'])} levels")
        return approval_path
    
    def _requires_compliance_approval(self, request: Dict) -> bool:
        """
        Determine if compliance approval is required.
        
        High-risk categories requiring compliance review:
        - Security/Admin roles
        - System access changes
        - Privileged access
        """
        risk_indicators = [
            'Admin', 'Security', 'Database', 'System',
            'Privileged', 'Executive'
        ]
        
        role = request.get('new_role', '')
        access_level = request.get('access_level', '')
        
        return any(indicator in role or indicator in access_level 
                  for indicator in risk_indicators)
    
    def _requires_executive_approval(self, request: Dict) -> bool:
        """
        Determine if executive approval is required.
        
        Executive approval needed for:
        - Executive roles
        - Department changes
        - Large scope changes
        """
        executive_roles = ['VP', 'Director', 'Chief', 'President']
        new_role = request.get('new_role', '')
        
        return any(exec_role in new_role for exec_role in executive_roles)
    
    def _can_approve_in_parallel(self, request: Dict) -> bool:
        """
        Determine if approvals can happen in parallel.
        
        Some approvals can happen concurrently (e.g., manager and compliance),
        while others must be sequential (e.g., manager before executive).
        """
        # Manager and compliance can run in parallel
        # Executive must wait for manager approval
        return request.get('request_type') != 'role_change'
    
    def create_approval_task(self, workflow_id: str, approval_level: str,
                            approver_id: str, due_date: Optional[datetime] = None) -> str:
        """
        Create an approval task for a specific approver.
        
        Args:
            workflow_id: ID of the workflow
            approval_level: Level of approval (manager, compliance, etc.)
            approver_id: ID of the approver
            due_date: Due date for approval (optional)
            
        Returns:
            Approval task ID
        """
        if due_date is None:
            due_date = datetime.utcnow() + timedelta(days=3)
        
        task_id = f"{workflow_id}_{approval_level}"
        
        task = {
            'task_id': task_id,
            'workflow_id': workflow_id,
            'approval_level': approval_level,
            'approver_id': approver_id,
            'status': ApprovalStatus.PENDING.value,
            'created_at': datetime.utcnow().isoformat(),
            'due_date': due_date.isoformat(),
            'response_date': None,
            'comments': None
        }
        
        self.approval_cache[task_id] = task
        logger.info(f"Approval task created: {task_id}")
        
        return task_id
    
    def submit_approval(self, task_id: str, approved: bool, 
                       comments: Optional[str] = None) -> bool:
        """
        Submit an approval decision.
        
        Args:
            task_id: ID of approval task
            approved: True if approved, False if rejected
            comments: Optional comments
            
        Returns:
            True if submission successful
        """
        if task_id not in self.approval_cache:
            raise ValueError(f"Approval task not found: {task_id}")
        
        task = self.approval_cache[task_id]
        task['status'] = (ApprovalStatus.APPROVED.value if approved 
                         else ApprovalStatus.REJECTED.value)
        task['response_date'] = datetime.utcnow().isoformat()
        task['comments'] = comments
        
        logger.info(f"Approval submitted - Task: {task_id}, Status: {task['status']}")
        return True
    
    def check_approval_status(self, workflow_id: str) -> Dict[str, Any]:
        """
        Check overall approval status for a workflow.
        
        Args:
            workflow_id: ID of workflow
            
        Returns:
            Approval status summary
        """
        workflow_tasks = {
            task_id: task for task_id, task in self.approval_cache.items()
            if task['workflow_id'] == workflow_id
        }
        
        total = len(workflow_tasks)
        approved = sum(1 for t in workflow_tasks.values() 
                      if t['status'] == ApprovalStatus.APPROVED.value)
        rejected = sum(1 for t in workflow_tasks.values() 
                      if t['status'] == ApprovalStatus.REJECTED.value)
        pending = sum(1 for t in workflow_tasks.values() 
                     if t['status'] == ApprovalStatus.PENDING.value)
        
        all_approved = total > 0 and approved == total and rejected == 0
        
        return {
            'workflow_id': workflow_id,
            'total_approvals': total,
            'approved': approved,
            'rejected': rejected,
            'pending': pending,
            'all_approved': all_approved,
            'all_rejected': rejected > 0,
            'status': ApprovalStatus.APPROVED.value if all_approved 
                     else ApprovalStatus.REJECTED.value if rejected > 0
                     else ApprovalStatus.PENDING.value
        }
    
    def escalate_approval(self, task_id: str, reason: str) -> bool:
        """
        Escalate an approval task.
        
        Used when approval is overdue or stuck.
        
        Args:
            task_id: ID of approval task
            reason: Reason for escalation
            
        Returns:
            True if escalation successful
        """
        if task_id not in self.approval_cache:
            raise ValueError(f"Approval task not found: {task_id}")
        
        task = self.approval_cache[task_id]
        task['status'] = ApprovalStatus.ESCALATED.value
        task['escalation_reason'] = reason
        task['escalated_at'] = datetime.utcnow().isoformat()
        
        logger.warning(f"Approval escalated - Task: {task_id}, Reason: {reason}")
        return True
    
    def check_overdue_approvals(self) -> List[Dict]:
        """
        Check for overdue approvals and return them.
        
        Returns:
            List of overdue approval tasks
        """
        now = datetime.utcnow()
        overdue = []
        
        for task_id, task in self.approval_cache.items():
            if task['status'] == ApprovalStatus.PENDING.value:
                due_date = datetime.fromisoformat(task['due_date'])
                if due_date < now:
                    overdue.append(task)
        
        logger.info(f"Found {len(overdue)} overdue approvals")
        return overdue
    
    def auto_escalate_overdue(self) -> int:
        """
        Automatically escalate overdue approvals.
        
        Returns:
            Number of escalations performed
        """
        overdue = self.check_overdue_approvals()
        escalation_count = 0
        
        for task in overdue:
            self.escalate_approval(
                task['task_id'],
                'Auto-escalation: Approval overdue'
            )
            escalation_count += 1
        
        logger.info(f"Auto-escalated {escalation_count} approval tasks")
        return escalation_count
    
    def get_approval_history(self, workflow_id: str) -> List[Dict]:
        """
        Get approval history for a workflow.
        
        Args:
            workflow_id: ID of workflow
            
        Returns:
            List of approval records with timestamps
        """
        history = []
        
        for task_id, task in self.approval_cache.items():
            if task['workflow_id'] == workflow_id:
                history.append({
                    'level': task['approval_level'],
                    'approver': task['approver_id'],
                    'status': task['status'],
                    'created_at': task['created_at'],
                    'response_date': task['response_date'],
                    'comments': task['comments']
                })
        
        # Sort by creation date
        history.sort(key=lambda x: x['created_at'])
        return history
    
    def get_pending_approvals_for_user(self, user_id: str) -> List[Dict]:
        """
        Get all pending approvals for a specific user.
        
        Args:
            user_id: ID of the approver
            
        Returns:
            List of pending approval tasks
        """
        pending = []
        
        for task_id, task in self.approval_cache.items():
            if (task['approver_id'] == user_id and 
                task['status'] == ApprovalStatus.PENDING.value):
                pending.append(task)
        
        # Sort by due date
        pending.sort(key=lambda x: x['due_date'])
        return pending


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    
    router = ApprovalRouter()
    
    request = {
        'request_id': 'REQ-2025-001',
        'request_type': 'role_change',
        'new_role': 'Security Admin',
        'manager_id': 'MGR-001'
    }
    
    approval_path = router.determine_approval_path(request)
    print(f"Approval path: {approval_path}")
