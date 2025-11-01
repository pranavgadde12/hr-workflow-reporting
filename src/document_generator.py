"""
Document Generator - Automated document generation from templates

Generates standardized documents from templates with variable substitution,
version control, and compliance tracking.
"""

import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
from pathlib import Path
import json

logger = logging.getLogger(__name__)


class DocumentType(object):
    """Document types that can be generated."""
    ROLE_CHANGE = "role_change"
    ACCESS_REQUEST = "access_request"
    AUDIT_REPORT = "audit_report"
    APPROVAL_MEMO = "approval_memo"
    COMPLIANCE_CERT = "compliance_certificate"


class DocumentGenerator:
    """
    Generates standardized documents from templates.
    
    Features:
    - Template-based document generation
    - Variable substitution
    - Version control tracking
    - Document storage and retrieval
    - Compliance certification
    """
    
    def __init__(self, templates_dir: str = 'templates'):
        """
        Initialize Document Generator.
        
        Args:
            templates_dir: Directory containing document templates
        """
        self.templates_dir = Path(templates_dir)
        self.documents: Dict[str, Dict] = {}
        logger.info(f"DocumentGenerator initialized with templates dir: {templates_dir}")
    
    def generate_document(self, doc_type: str, workflow_id: str,
                        variables: Dict[str, Any]) -> str:
        """
        Generate a document from template.
        
        Args:
            doc_type: Type of document to generate
            workflow_id: ID of associated workflow
            variables: Variables for template substitution
            
        Returns:
            Document ID
        """
        # Get template
        template_path = self._get_template_path(doc_type)
        if not template_path.exists():
            logger.warning(f"Template not found: {template_path}")
            # Create placeholder for demonstration
            template_content = self._get_default_template(doc_type)
        else:
            with open(template_path, 'r') as f:
                template_content = f.read()
        
        # Substitute variables
        document_content = self._substitute_variables(template_content, variables)
        
        # Create document record
        doc_id = f"{workflow_id}_{doc_type}_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
        
        document = {
            'doc_id': doc_id,
            'workflow_id': workflow_id,
            'doc_type': doc_type,
            'content': document_content,
            'variables': variables,
            'created_at': datetime.utcnow().isoformat(),
            'version': 1,
            'status': 'generated',
            'checksum': self._calculate_checksum(document_content)
        }
        
        self.documents[doc_id] = document
        logger.info(f"Document generated: {doc_id}")
        
        return doc_id
    
    def _get_template_path(self, doc_type: str) -> Path:
        """Get path to template file."""
        template_name = f"{doc_type}_template.docx"
        return self.templates_dir / template_name
    
    def _get_default_template(self, doc_type: str) -> str:
        """Get default template content based on type."""
        templates = {
            DocumentType.ROLE_CHANGE: """
ROLE CHANGE REQUEST FORM
=======================
Date: {{date}}
Employee: {{employee_name}} ({{employee_id}})
Manager: {{manager_name}}

Current Role: {{current_role}}
New Role: {{new_role}}
Effective Date: {{effective_date}}

Reason for Change:
{{reason}}

Approvals:
- Manager: _______________
- HR: _______________
- Compliance (if required): _______________

Document Version: {{version}}
""",
            DocumentType.ACCESS_REQUEST: """
ACCESS REQUEST FORM
===================
Date: {{date}}
Employee: {{employee_name}} ({{employee_id}})
Manager: {{manager_name}}

Systems to Access:
{{systems}}

Access Level: {{access_level}}
Duration: {{duration}}

Business Justification:
{{justification}}

Approvals:
- Manager: _______________
- IT Security: _______________

Document Version: {{version}}
""",
            DocumentType.AUDIT_REPORT: """
AUDIT TRAIL REPORT
==================
Generated: {{date}}
Workflow ID: {{workflow_id}}

Request Summary:
- Type: {{request_type}}
- Status: {{status}}
- Employee: {{employee_name}}

Timeline:
{{timeline}}

Approvals and Actions:
{{approvals}}

Compliance Status: {{compliance_status}}
Document Version: {{version}}
"""
        }
        
        return templates.get(doc_type, "GENERIC DOCUMENT\nContent pending...")
    
    def _substitute_variables(self, template: str, variables: Dict[str, Any]) -> str:
        """
        Substitute variables in template.
        
        Args:
            template: Template content with {{variable}} placeholders
            variables: Dictionary of variables
            
        Returns:
            Content with variables substituted
        """
        content = template
        
        # Add timestamp
        variables['date'] = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')
        variables['version'] = '1.0'
        
        # Replace all variables
        for key, value in variables.items():
            placeholder = f"{{{{{key}}}}}"
            content = content.replace(placeholder, str(value))
        
        return content
    
    def _calculate_checksum(self, content: str) -> str:
        """
        Calculate checksum of document content.
        
        Args:
            content: Document content
            
        Returns:
            Checksum hash
        """
        import hashlib
        return hashlib.sha256(content.encode()).hexdigest()[:16]
    
    def get_document(self, doc_id: str) -> Optional[Dict]:
        """
        Retrieve a generated document.
        
        Args:
            doc_id: ID of document
            
        Returns:
            Document record or None if not found
        """
        return self.documents.get(doc_id)
    
    def get_document_info(self, doc_id: str) -> Optional[Dict]:
        """
        Retrieve document information (metadata).
        
        Args:
            doc_id: ID of document
            
        Returns:
            Document info or None if not found
        """
        doc = self.documents.get(doc_id)
        if not doc:
            return None
        
        return {
            'doc_id': doc['doc_id'],
            'workflow_id': doc['workflow_id'],
            'doc_type': doc['doc_type'],
            'created_at': doc['created_at'],
            'updated_at': doc.get('updated_at'),
            'version': doc['version'],
            'status': doc['status'],
            'checksum': doc['checksum']
        }
    
    def list_documents(self, workflow_id: str) -> List[Dict]:
        """
        List all documents for a workflow.
        
        Args:
            workflow_id: ID of workflow
            
        Returns:
            List of document records
        """
        return [doc for doc in self.documents.values()
                if doc['workflow_id'] == workflow_id]
    
    def update_document(self, doc_id: str, updates: Dict[str, Any]) -> bool:
        """
        Update a document record.
        
        Args:
            doc_id: ID of document
            updates: Dictionary of updates
            
        Returns:
            True if update successful
        """
        if doc_id not in self.documents:
            raise ValueError(f"Document not found: {doc_id}")
        
        doc = self.documents[doc_id]
        doc['version'] += 1
        doc['updated_at'] = datetime.utcnow().isoformat()
        
        # Update allowed fields
        for key in ['status', 'comments']:
            if key in updates:
                doc[key] = updates[key]
        
        logger.info(f"Document updated: {doc_id}, Version: {doc['version']}")
        return True
    
    def approve_document(self, doc_id: str, approved_by: str) -> bool:
        """
        Approve a generated document.
        
        Args:
            doc_id: ID of document
            approved_by: ID of approver
            
        Returns:
            True if approval successful
        """
        if doc_id not in self.documents:
            raise ValueError(f"Document not found: {doc_id}")
        
        doc = self.documents[doc_id]
        doc['status'] = 'approved'
        doc['approved_by'] = approved_by
        doc['approved_at'] = datetime.utcnow().isoformat()
        
        logger.info(f"Document approved: {doc_id}")
        return True
    
    def generate_audit_report(self, workflow_id: str, 
                             audit_trail: List[Dict]) -> str:
        """
        Generate audit report for compliance.
        
        Args:
            workflow_id: ID of workflow
            audit_trail: List of audit entries
            
        Returns:
            Document ID
        """
        # Format audit trail
        timeline = "\n".join([
            f"- {entry['timestamp']}: {entry['action']}"
            for entry in audit_trail
        ])
        
        approvals = "\n".join([
            f"- {entry.get('approved_by', 'Unknown')}: {entry.get('comments', 'No comments')}"
            for entry in audit_trail
            if entry['action'] == 'REQUEST_APPROVED'
        ])
        
        variables = {
            'workflow_id': workflow_id,
            'timeline': timeline or 'No timeline available',
            'approvals': approvals or 'No approvals yet',
            'compliance_status': 'COMPLIANT',
            'employee_name': 'Employee Name',
            'request_type': 'Unknown',
            'status': 'In Progress'
        }
        
        return self.generate_document(
            DocumentType.AUDIT_REPORT,
            workflow_id,
            variables
        )
    
    def export_document(self, doc_id: str, format: str = 'json') -> str:
        """
        Export document in specified format.
        
        Args:
            doc_id: ID of document
            format: Export format (json, txt, pdf)
            
        Returns:
            Exported content as string
        """
        if doc_id not in self.documents:
            raise ValueError(f"Document not found: {doc_id}")
        
        doc = self.documents[doc_id]
        
        if format == 'json':
            return json.dumps(doc, indent=2)
        elif format == 'txt':
            return doc['content']
        elif format == 'pdf':
            # Would integrate with PDF library in production
            logger.warning("PDF export not yet implemented")
            return doc['content']
        else:
            raise ValueError(f"Unsupported format: {format}")
    
    def verify_document_integrity(self, doc_id: str) -> bool:
        """
        Verify document integrity using checksum.
        
        Args:
            doc_id: ID of document
            
        Returns:
            True if document is valid
        """
        if doc_id not in self.documents:
            raise ValueError(f"Document not found: {doc_id}")
        
        doc = self.documents[doc_id]
        current_checksum = self._calculate_checksum(doc['content'])
        
        is_valid = current_checksum == doc['checksum']
        logger.info(f"Document integrity check - {doc_id}: {'VALID' if is_valid else 'CORRUPTED'}")
        
        return is_valid


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    
    gen = DocumentGenerator()
    
    variables = {
        'employee_name': 'John Doe',
        'employee_id': 'EMP-12345',
        'manager_name': 'Jane Smith',
        'current_role': 'Developer',
        'new_role': 'Senior Developer',
        'effective_date': '2025-01-15',
        'reason': 'Career progression and proven track record'
    }
    
    doc_id = gen.generate_document('role_change', 'WF-001', variables)
    print(f"Generated document: {doc_id}")
    
    doc = gen.get_document(doc_id)
    print(f"Document content preview:\n{doc['content'][:200]}...")
