"""
Flask REST API Application - HR Automation Workflow

Entry point for the HR Automation Workflow system.
Provides REST API endpoints for workflow management.
"""

import logging
from flask import Flask, request, jsonify
from flask_jwt_extended import JWTManager
import os
from dotenv import load_dotenv
import sys

# Add src directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from workflow_manager import WorkflowManager
from approval_router import ApprovalRouter
from document_generator import DocumentGenerator
from api_integration import APIIntegration

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)

# Configuration
app.config['JWT_SECRET_KEY'] = os.getenv('SECRET_KEY', 'your-secret-key-change-in-production')
app.config['JSON_SORT_KEYS'] = False

# Initialize JWT
jwt = JWTManager(app)

# Initialize modules
workflow_manager = WorkflowManager()
approval_router = ApprovalRouter()
document_generator = DocumentGenerator()
api_integration = APIIntegration()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/workflow.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


# ============================================================================
# STAGE 1: REQUEST SUBMISSION
# ============================================================================

@app.route('/api/requests', methods=['POST'])
def submit_request():
    """
    Submit a new HR workflow request.
    
    Expected JSON:
    {
        "request_id": "REQ-2025-001",
        "employee_id": "EMP-456",
        "employee_name": "John Doe",
        "current_role": "Developer",
        "new_role": "Senior Developer",
        "new_salary": 120000,
        "manager_id": "MGR-123",
        "request_type": "role_change",
        "reason": "Performance review"
    }
    
    Returns:
    {
        "workflow_id": "wf_550e8400...",
        "status": "PENDING_APPROVAL",
        "approvers": ["Finance", "HR"]
    }
    """
    try:
        data = request.get_json()
        
        # Submit request through workflow manager
        workflow_id = workflow_manager.submit_request(data)
        
        # Determine approval path
        approval_path = approval_router.determine_approval_path(data)
        
        logger.info(f"Request submitted: {workflow_id} with approvers: {approval_path['levels']}")
        
        return jsonify({
            'workflow_id': workflow_id,
            'status': 'PENDING_APPROVAL',
            'approvers': [level['level'] for level in approval_path['levels']],
            'message': 'Request submitted successfully'
        }), 201
        
    except Exception as e:
        logger.error(f"Error submitting request: {str(e)}")
        return jsonify({'error': str(e)}), 400


@app.route('/api/requests/<workflow_id>', methods=['GET'])
def get_request(workflow_id):
    """Get workflow details."""
    try:
        status = workflow_manager.check_workflow_status(workflow_id)
        return jsonify(status), 200
    except Exception as e:
        logger.error(f"Error retrieving workflow: {str(e)}")
        return jsonify({'error': str(e)}), 404


# ============================================================================
# STAGE 2: APPROVAL ROUTING
# ============================================================================

@app.route('/api/requests/<workflow_id>/approve', methods=['PUT'])
def approve_request(workflow_id):
    """
    Submit approval for a workflow request.
    
    Expected JSON:
    {
        "approved_by": "finance@company.com",
        "approved": true,
        "comments": "Approved for budget"
    }
    """
    try:
        data = request.get_json()
        
        # Record approval
        result = approval_router.submit_approval(
            workflow_id,
            data.get('approved', False),
            data.get('comments')
        )
        
        # Check if all approvals are complete
        approval_status = approval_router.check_approval_status(workflow_id)
        
        logger.info(f"Approval recorded for {workflow_id}")
        
        return jsonify({
            'workflow_id': workflow_id,
            'approval_recorded': result,
            'all_approved': approval_status['all_approved'],
            'pending_approvals': approval_status.get('pending', [])
        }), 200
        
    except Exception as e:
        logger.error(f"Error submitting approval: {str(e)}")
        return jsonify({'error': str(e)}), 400


@app.route('/api/requests/<workflow_id>/approvals', methods=['GET'])
def get_approval_status(workflow_id):
    """Get current approval status for a workflow."""
    try:
        status = approval_router.check_approval_status(workflow_id)
        return jsonify(status), 200
    except Exception as e:
        logger.error(f"Error retrieving approval status: {str(e)}")
        return jsonify({'error': str(e)}), 404


# ============================================================================
# STAGE 3: DOCUMENT GENERATION
# ============================================================================

@app.route('/api/requests/<workflow_id>/documents', methods=['POST'])
def generate_document(workflow_id):
    """
    Generate document for approved workflow.
    
    Expected JSON:
    {
        "template_type": "role_change",
        "employee_name": "John Doe",
        "new_role": "Senior Developer"
    }
    """
    try:
        data = request.get_json()
        
        # Generate document
        doc_id = document_generator.generate_document(
            data.get('template_type'),
            workflow_id,
            data
        )
        
        logger.info(f"Document generated: {doc_id} for workflow {workflow_id}")
        
        return jsonify({
            'document_id': doc_id,
            'status': 'READY_FOR_SIGNATURE',
            'message': 'Document generated successfully'
        }), 201
        
    except Exception as e:
        logger.error(f"Error generating document: {str(e)}")
        return jsonify({'error': str(e)}), 400


@app.route('/api/requests/<workflow_id>/documents/<doc_id>', methods=['GET'])
def get_document(workflow_id, doc_id):
    """Get document details."""
    try:
        doc_info = document_generator.get_document_info(doc_id)
        return jsonify(doc_info), 200
    except Exception as e:
        logger.error(f"Error retrieving document: {str(e)}")
        return jsonify({'error': str(e)}), 404


# ============================================================================
# STAGE 4: SYSTEM SYNCHRONIZATION
# ============================================================================

@app.route('/api/permissions/sync', methods=['POST'])
def sync_permissions():
    """
    Sync approved changes to downstream systems.
    
    Expected JSON:
    {
        "workflow_id": "wf_550e8400...",
        "employee_id": "EMP-456",
        "new_role": "Senior Developer",
        "new_salary": 120000,
        "systems": ["adp", "active_directory", "access_control"]
    }
    """
    try:
        data = request.get_json()
        
        # Sync to all systems
        results = api_integration.sync_permissions(
            data.get('workflow_id'),
            data
        )
        
        logger.info(f"Systems synchronized for workflow: {data.get('workflow_id')}")
        
        return jsonify({
            'sync_id': results.get('sync_id'),
            'status': 'COMPLETE',
            'results': results.get('results', {}),
            'timestamp': results.get('timestamp')
        }), 200
        
    except Exception as e:
        logger.error(f"Error syncing permissions: {str(e)}")
        return jsonify({'error': str(e)}), 400


# ============================================================================
# AUDIT & LOGGING
# ============================================================================

@app.route('/api/audit/log', methods=['POST'])
def log_audit_event():
    """
    Log an audit event.
    
    Expected JSON:
    {
        "event_type": "ROLE_CHANGE",
        "workflow_id": "wf_550e8400...",
        "user_id": "EMP-456",
        "action": "approved",
        "details": { }
    }
    """
    try:
        data = request.get_json()
        
        # Log event
        api_integration.log_audit_event(data)
        
        logger.info(f"Audit event logged: {data.get('event_type')}")
        
        return jsonify({
            'status': 'logged',
            'message': 'Audit event recorded'
        }), 201
        
    except Exception as e:
        logger.error(f"Error logging audit event: {str(e)}")
        return jsonify({'error': str(e)}), 400


@app.route('/api/requests/<workflow_id>/history', methods=['GET'])
def get_workflow_history(workflow_id):
    """Get complete history of a workflow."""
    try:
        history = approval_router.get_approval_history(workflow_id)
        return jsonify({
            'workflow_id': workflow_id,
            'history': history
        }), 200
    except Exception as e:
        logger.error(f"Error retrieving history: {str(e)}")
        return jsonify({'error': str(e)}), 404


# ============================================================================
# WEBHOOKS
# ============================================================================

@app.route('/webhooks/docusign', methods=['POST'])
def docusign_webhook():
    """
    Handle DocuSign webhook callbacks.
    
    Called when envelope is completed (all signatures collected).
    """
    try:
        data = request.get_json()
        
        # Handle webhook
        result = api_integration.handle_webhook('docusign', data)
        
        logger.info(f"DocuSign webhook processed: {data.get('envelopeId')}")
        
        return jsonify({'status': 'received'}), 200
        
    except Exception as e:
        logger.error(f"Error processing DocuSign webhook: {str(e)}")
        return jsonify({'error': str(e)}), 400


@app.route('/webhooks/external-system', methods=['POST'])
def external_system_webhook():
    """
    Handle callbacks from external systems (ADP, AD, etc).
    """
    try:
        data = request.get_json()
        
        # Handle webhook
        result = api_integration.handle_webhook('external', data)
        
        logger.info(f"External system webhook processed")
        
        return jsonify({'status': 'received'}), 200
        
    except Exception as e:
        logger.error(f"Error processing external webhook: {str(e)}")
        return jsonify({'error': str(e)}), 400


# ============================================================================
# HEALTH CHECK & STATUS
# ============================================================================

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'version': '1.0.0',
        'timestamp': __import__('datetime').datetime.utcnow().isoformat()
    }), 200


@app.route('/api/status', methods=['GET'])
def api_status():
    """Get API status and statistics."""
    return jsonify({
        'api_version': '1.0.0',
        'status': 'operational',
        'endpoints': {
            'requests': '/api/requests',
            'approvals': '/api/requests/<id>/approvals',
            'documents': '/api/requests/<id>/documents',
            'sync': '/api/permissions/sync',
            'audit': '/api/audit/log'
        }
    }), 200


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({'error': 'Not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    logger.error(f"Internal server error: {str(error)}")
    return jsonify({'error': 'Internal server error'}), 500


# ============================================================================
# APPLICATION ENTRY POINT
# ============================================================================

if __name__ == '__main__':
    logger.info("Starting HR Automation Workflow API...")
    
    # Development settings
    debug_mode = os.getenv('FLASK_ENV', 'development') == 'development'
    
    app.run(
        host='0.0.0.0',
        port=int(os.getenv('FLASK_PORT', 5000)),
        debug=debug_mode
    )
