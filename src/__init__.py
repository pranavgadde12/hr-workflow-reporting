"""
HR Automation Workflow Package

Main module for role and access change management automation.
"""

__version__ = "1.0.0"
__author__ = "Your Team"
__description__ = "Enterprise HR Automation Workflow for Role & Access Management"

from src.workflow_manager import WorkflowManager, WorkflowStatus, RequestType
from src.approval_router import ApprovalRouter, ApprovalLevel, ApprovalStatus
from src.document_generator import DocumentGenerator, DocumentType
from src.api_integration import APIIntegration, APIEndpoint, SyncStatus

__all__ = [
    'WorkflowManager',
    'ApprovalRouter',
    'DocumentGenerator',
    'APIIntegration',
    'WorkflowStatus',
    'RequestType',
    'ApprovalLevel',
    'ApprovalStatus',
    'DocumentType',
    'APIEndpoint',
    'SyncStatus'
]
