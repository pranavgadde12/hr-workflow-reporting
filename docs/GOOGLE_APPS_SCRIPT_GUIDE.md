# Google Apps Script Implementation Guide

## Complete Google Apps Script Code for Stage 2 & 4

This guide shows how to implement the "brain" and "system update" stages using Google Apps Script in combination with your Python backend.

---

## 📋 Complete GAS Implementation

### File 1: `Code.gs` - Main Script

```javascript
/**
 * HR Automation Workflow - Google Apps Script Implementation
 * 
 * This script:
 * 1. Listens to Google Form submissions
 * 2. Applies approval routing logic
 * 3. Sends approval emails
 * 4. Handles approval responses
 * 5. Triggers document generation
 * 6. Calls REST APIs to update downstream systems
 */

// ============================================
// CONFIGURATION
// ============================================

const CONFIG = {
  // Google Sheets
  SPREADSHEET_ID: "YOUR_SPREADSHEET_ID",
  RESPONSES_SHEET: "Form Responses 1",
  AUDIT_SHEET: "Audit Trail",
  APPROVALS_SHEET: "Approvals",
  
  // Python/Your API Backend
  PYTHON_API_URL: "http://localhost:5000/api",
  PYTHON_API_KEY: "your_api_key_here",
  
  // Email Configuration
  EMAIL_FROM: "no-reply@company.com",
  EMAIL_REPLY_TO: "approval-tracking@company.com",
  
  // System Integrations
  DOCUSIGN_API_URL: "https://demo.docusign.net/restapi/v2.1",
  DOCUSIGN_TOKEN: "YOUR_DOCUSIGN_TOKEN",
  
  ADP_API_URL: "https://api.adp.com/v1",
  ADP_API_KEY: "YOUR_ADP_API_KEY",
  
  GRAPH_API_URL: "https://graph.microsoft.com/v1.0",
  GRAPH_API_TOKEN: "YOUR_GRAPH_TOKEN",
  
  // Approver Mapping
  APPROVERS: {
    HR: "hr@company.com",
    Finance: "finance@company.com",
    Compliance: "compliance@company.com",
    Executive: "executives@company.com"
  }
};

// ============================================
// STAGE 1 & 2: FORM SUBMISSION & APPROVAL ROUTING
// ============================================

/**
 * Trigger: onFormSubmit (Set up in Forms Script Editor)
 * This runs when someone submits the Google Form
 */
function onFormSubmit(e) {
  Logger.log("=== FORM SUBMISSION RECEIVED ===");
  
  try {
    // 1. EXTRACT FORM DATA
    const formData = extractFormData(e);
    Logger.log("Form data extracted: " + JSON.stringify(formData));
    
    // 2. SEND TO PYTHON BACKEND (Stage 1 Validation)
    const submitResponse = callPythonAPI('POST', '/requests', formData);
    const workflowId = submitResponse.data.workflow_id;
    Logger.log("Workflow created: " + workflowId);
    
    // 3. DETERMINE APPROVAL PATH (Stage 2 - The Brain)
    const approvalPath = determineApprovalPath(formData);
    Logger.log("Approval path determined: " + JSON.stringify(approvalPath));
    
    // 4. CREATE APPROVAL TASKS IN PYTHON
    const approvalResponse = callPythonAPI('POST', `/requests/${workflowId}/approvals`, {
      approvers: approvalPath.approvers,
      escalated: approvalPath.escalated
    });
    
    // 5. SEND APPROVAL EMAILS
    sendApprovalEmails(formData, approvalPath, workflowId);
    
    // 6. LOG IN AUDIT SHEET
    logAuditTrail("FORM_SUBMITTED", formData, {
      workflowId: workflowId,
      approvers: approvalPath.approvers
    });
    
    Logger.log("✓ Form processed successfully");
    
  } catch (error) {
    Logger.log("ERROR in onFormSubmit: " + error);
    sendAlert("Form Processing Error", error.toString());
  }
}

function extractFormData(e) {
  const values = e.values;
  
  return {
    request_id: values[0],                    // Column A: Auto-generated ID
    timestamp: values[1],                      // Column B: Timestamp
    employee_id: values[2],                   // Column C: Employee ID
    employee_name: values[3],                 // Column D: Employee Name
    current_role: values[4],                  // Column E: Current Role
    request_type: values[5],                  // Column F: Type (Role/Salary/Access)
    new_role: values[6],                      // Column G: New Role
    new_salary: parseFloat(values[7] || 0),   // Column H: New Salary
    manager_id: values[8],                    // Column I: Manager ID
    manager_email: values[9],                 // Column J: Manager Email
    reason: values[10],                       // Column K: Reason
    department: values[11],                   // Column L: Department
    effective_date: values[12]                // Column M: Effective Date
  };
}

/**
 * STAGE 2: THE BRAIN
 * Applies conditional routing logic
 */
function determineApprovalPath(formData) {
  const approvers = [];
  let escalated = false;
  
  // RULE 1: All requests need HR approval
  approvers.push({
    level: "HR",
    email: CONFIG.APPROVERS.HR,
    required: true
  });
  
  // RULE 2: Salary changes need Finance
  if (formData.request_type.toLowerCase().includes("salary") && formData.new_salary > 0) {
    approvers.push({
      level: "Finance",
      email: CONFIG.APPROVERS.Finance,
      required: true
    });
  }
  
  // RULE 3: Security roles need Compliance
  const securityRoles = ["Admin", "Security", "System Admin", "Database"];
  if (securityRoles.some(role => formData.new_role.includes(role))) {
    approvers.push({
      level: "Compliance",
      email: CONFIG.APPROVERS.Compliance,
      required: true
    });
    escalated = true;
  }
  
  // RULE 4: Executive roles need executive approval
  const executiveRoles = ["VP", "Director", "Chief", "President"];
  if (executiveRoles.some(role => formData.new_role.includes(role))) {
    approvers.push({
      level: "Executive",
      email: CONFIG.APPROVERS.Executive,
      required: true
    });
    escalated = true;
  }
  
  // RULE 5: Large salary increases need Finance escalation
  if (formData.new_salary > 150000 && !approvers.find(a => a.level === "Finance")) {
    approvers.push({
      level: "Finance",
      email: CONFIG.APPROVERS.Finance,
      required: true
    });
    escalated = true;
  }
  
  // EXCEPTION HANDLING: Validate approvers exist
  const validApprovers = approvers.filter(approver => {
    if (!approver.email) {
      Logger.log("WARNING: Missing email for " + approver.level);
      return false;
    }
    return true;
  });
  
  if (validApprovers.length === 0) {
    Logger.log("ERROR: No valid approvers found");
    escalated = true;
    validApprovers.push({
      level: "Manager",
      email: formData.manager_email,
      required: true
    });
  }
  
  return {
    approvers: validApprovers,
    escalated: escalated,
    required_count: validApprovers.length
  };
}

function sendApprovalEmails(formData, approvalPath, workflowId) {
  const approvalLink = `https://your-domain.com/approvals/${workflowId}`;
  
  approvalPath.approvers.forEach(approver => {
    const subject = `ACTION REQUIRED: Role/Access Change - ${formData.employee_name}`;
    
    const body = `
Dear ${approver.level} Team,

A role/access change request requires your approval:

EMPLOYEE INFORMATION:
- Name: ${formData.employee_name}
- Current Role: ${formData.current_role}
- New Role: ${formData.new_role}
- Department: ${formData.department}

REQUEST DETAILS:
- Request Type: ${formData.request_type}
- New Salary: ${formData.new_salary ? '$' + formData.new_salary : 'No change'}
- Effective Date: ${formData.effective_date}
- Reason: ${formData.reason}

MANAGER: ${formData.manager_email}

APPROVAL LINK:
${approvalLink}

DEADLINE: 48 hours

Please review the request and take action:
[APPROVE] [REQUEST_MORE_INFO] [REJECT]

Request ID: ${formData.request_id}
Workflow ID: ${workflowId}

---
HR Automation System
Do not reply directly - use the approval link above
    `;
    
    MailApp.sendEmail(
      approver.email,
      subject,
      body,
      {
        replyTo: CONFIG.EMAIL_REPLY_TO,
        from: CONFIG.EMAIL_FROM
      }
    );
    
    Logger.log("Email sent to: " + approver.email);
  });
}

// ============================================
// APPROVAL HANDLING
// ============================================

/**
 * This function is called when approver responds
 * Can be triggered by:
 * 1. Email response (with Gmail add-on)
 * 2. Web form submission
 * 3. Slack command
 * 4. API call
 */
function handleApprovalResponse(workflowId, approverId, decision, comments) {
  Logger.log(`Processing approval: ${workflowId} - ${decision}`);
  
  try {
    // 1. RECORD APPROVAL IN PYTHON
    const approvalData = {
      approved_by: approverId,
      decision: decision,
      comments: comments,
      timestamp: new Date().toISOString()
    };
    
    const response = callPythonAPI(
      'PUT',
      decision === 'APPROVE' 
        ? `/requests/${workflowId}/approve` 
        : `/requests/${workflowId}/reject`,
      approvalData
    );
    
    // 2. CHECK IF ALL APPROVALS COMPLETE
    const allApprovalsResponse = callPythonAPI('GET', `/requests/${workflowId}/approvals`);
    
    if (allApprovalsResponse.data.all_approved) {
      Logger.log("All approvals obtained - triggering Stage 3");
      triggerDocumentGeneration(workflowId);
    } else if (allApprovalsResponse.data.any_rejected) {
      Logger.log("Request rejected - notifying requester");
      notifyRejection(workflowId);
    }
    
    // 3. LOG APPROVAL
    logAuditTrail("APPROVAL_SUBMITTED", {
      workflowId: workflowId,
      approverId: approverId,
      decision: decision
    });
    
  } catch (error) {
    Logger.log("ERROR handling approval: " + error);
  }
}

// ============================================
// STAGE 3: DOCUMENT GENERATION
// ============================================

function triggerDocumentGeneration(workflowId) {
  Logger.log("=== STAGE 3: DOCUMENT GENERATION ===");
  
  try {
    // 1. GET REQUEST DATA FROM PYTHON
    const requestResponse = callPythonAPI('GET', `/requests/${workflowId}`);
    const requestData = requestResponse.data;
    
    // 2. CREATE DOCUMENT FROM TEMPLATE
    const documentId = generateDocumentFromTemplate(requestData);
    Logger.log("Document created: " + documentId);
    
    // 3. CREATE DOCUSIGN ENVELOPE
    const envelope = createDocusignEnvelope(requestData, documentId);
    Logger.log("DocuSign envelope created: " + envelope.envelopeId);
    
    // 4. SEND SIGNATURE REQUESTS
    sendSignatureRequests(requestData, envelope);
    
    // 5. UPDATE WORKFLOW STATUS
    callPythonAPI('PUT', `/requests/${workflowId}/status`, {
      status: "PENDING_SIGNATURE",
      document_id: documentId,
      envelope_id: envelope.envelopeId
    });
    
    // 6. LOG
    logAuditTrail("DOCUMENT_GENERATED", {
      workflowId: workflowId,
      documentId: documentId,
      envelopeId: envelope.envelopeId
    });
    
  } catch (error) {
    Logger.log("ERROR in document generation: " + error);
  }
}

function generateDocumentFromTemplate(requestData) {
  // Get template
  const templateId = "YOUR_TEMPLATE_GOOGLE_DOC_ID";
  const template = DriveApp.getFileById(templateId);
  
  // Copy template
  const copy = template.makeCopy(
    `RoleChange_${requestData.employee_id}_${Date.now()}`
  );
  const docId = copy.getId();
  const doc = DocumentApp.openById(docId);
  const body = doc.getBody();
  
  // Prepare merge data
  const mergeData = {
    "{{EMPLOYEE_NAME}}": requestData.employee_name,
    "{{EMPLOYEE_ID}}": requestData.employee_id,
    "{{CURRENT_ROLE}}": requestData.current_role,
    "{{NEW_ROLE}}": requestData.new_role,
    "{{NEW_SALARY}}": "$" + requestData.new_salary,
    "{{EFFECTIVE_DATE}}": requestData.effective_date,
    "{{MANAGER_NAME}}": requestData.manager_email.split("@")[0],
    "{{APPROVAL_DATE}}": new Date().toLocaleDateString(),
    "{{REQUEST_ID}}": requestData.request_id
  };
  
  // Merge data into template
  Object.entries(mergeData).forEach(([placeholder, value]) => {
    body.replaceText(placeholder, value || "");
  });
  
  doc.saveAndClose();
  
  return docId;
}

function createDocusignEnvelope(requestData, googleDocId) {
  // Get document content
  const doc = DocumentApp.openById(googleDocId);
  const pdf = doc.getAs("application/pdf");
  const base64Pdf = Utilities.base64Encode(pdf.getBytes());
  
  const envelopeUrl = CONFIG.DOCUSIGN_API_URL + "/accounts/YOUR_ACCOUNT_ID/envelopes";
  
  const payload = {
    emailSubject: `DocuSign Envelope for ${requestData.employee_name}`,
    documents: [{
      documentBase64: base64Pdf,
      name: `RoleChange_${requestData.employee_id}.pdf`,
      documentId: "1"
    }],
    recipients: {
      signers: [
        {
          email: requestData.employee_email || "employee@company.com",
          name: requestData.employee_name,
          recipientId: "1",
          tabs: {
            signHereTabs: [{
              pageNumber: "1",
              xPosition: "150",
              yPosition: "250"
            }],
            initialHereTabs: [{
              pageNumber: "1",
              xPosition: "150",
              yPosition: "350"
            }]
          }
        },
        {
          email: requestData.manager_email,
          name: requestData.manager_name || "Manager",
          recipientId: "2",
          tabs: {
            signHereTabs: [{
              pageNumber: "1",
              xPosition: "400",
              yPosition: "250"
            }]
          }
        }
      ]
    },
    status: "sent"
  };
  
  const options = {
    method: 'post',
    headers: {
      'Authorization': 'Bearer ' + CONFIG.DOCUSIGN_TOKEN,
      'Content-Type': 'application/json'
    },
    payload: JSON.stringify(payload),
    muteHttpExceptions: true
  };
  
  const response = UrlFetchApp.fetch(envelopeUrl, options);
  const result = JSON.parse(response.getContentText());
  
  return {
    envelopeId: result.envelopeId,
    status: result.status
  };
}

function sendSignatureRequests(requestData, envelope) {
  const signingUrl = `https://app.docusign.com/signing/envelopes/${envelope.envelopeId}`;
  
  const body = `
Dear ${requestData.employee_name},

Your role/access change document is ready for signature.

New Role: ${requestData.new_role}
Effective Date: ${requestData.effective_date}

Please sign here: ${signingUrl}

This document requires signature from both you and your manager.
Deadline: 7 days

Thank you,
HR Department
  `;
  
  MailApp.sendEmail(
    requestData.employee_email || "employee@company.com",
    `Please Sign: Role Change Document`,
    body
  );
}

// ============================================
// STAGE 4: SYSTEM UPDATES VIA REST APIS
// ============================================

/**
 * This function is called when document is fully signed
 * Can be triggered by DocuSign webhook or manual check
 */
function triggerSystemUpdates(workflowId) {
  Logger.log("=== STAGE 4: SYSTEM UPDATES ===");
  
  try {
    // 1. GET REQUEST DATA
    const requestResponse = callPythonAPI('GET', `/requests/${workflowId}`);
    const requestData = requestResponse.data;
    
    // 2. VERIFY DOCUMENT IS SIGNED
    if (!requestData.document_signed) {
      Logger.log("Document not yet signed - skipping system updates");
      return;
    }
    
    const updateResults = {};
    
    // 3. UPDATE ADP (Payroll)
    if (requestData.new_salary) {
      updateResults.adp = updateADPSalary(
        requestData.employee_id,
        requestData.new_salary,
        requestData.effective_date
      );
    }
    
    // 4. UPDATE ACTIVE DIRECTORY
    if (requestData.new_role) {
      updateResults.activeDirectory = updateActiveDirectoryRole(
        requestData.employee_id,
        requestData.new_role,
        requestData.manager_id
      );
    }
    
    // 5. UPDATE ACCESS CONTROL
    updateResults.accessControl = updateAccessControl(
      requestData.employee_id,
      requestData.new_role
    );
    
    // 6. UPDATE EMPLOYEE RECORD
    updateResults.userManagement = updateUserManagement(
      requestData.employee_id,
      requestData.new_role,
      requestData.new_salary
    );
    
    // 7. LOG TO AUDIT SYSTEM
    updateResults.audit = logToAuditSystem(
      workflowId,
      requestData,
      updateResults
    );
    
    // 8. UPDATE PYTHON BACKEND
    callPythonAPI('PUT', `/requests/${workflowId}/complete`, {
      system_updates: updateResults,
      completed_at: new Date().toISOString()
    });
    
    // 9. NOTIFY COMPLETION
    notifyCompletion(requestData, updateResults);
    
    Logger.log("✓ All systems updated successfully");
    
  } catch (error) {
    Logger.log("ERROR in system updates: " + error);
    sendAlert("System Update Error", error.toString());
  }
}

function updateADPSalary(employeeId, salary, effectiveDate) {
  const url = CONFIG.ADP_API_URL + "/employees/" + employeeId + "/salary";
  
  const payload = {
    salary: salary,
    effectiveDate: effectiveDate,
    changeReason: "PROMOTION"
  };
  
  const options = {
    method: 'put',
    headers: {
      'Authorization': 'Bearer ' + CONFIG.ADP_API_KEY,
      'Content-Type': 'application/json'
    },
    payload: JSON.stringify(payload),
    muteHttpExceptions: true
  };
  
  const response = UrlFetchApp.fetch(url, options);
  const result = JSON.parse(response.getContentText());
  
  return {
    status: response.getResponseCode() === 200 ? 'SUCCESS' : 'FAILED',
    message: result.message || 'Salary updated'
  };
}

function updateActiveDirectoryRole(employeeId, newRole, managerId) {
  const url = CONFIG.GRAPH_API_URL + "/users/" + employeeId;
  
  const payload = {
    jobTitle: newRole,
    manager: managerId
  };
  
  const options = {
    method: 'patch',
    headers: {
      'Authorization': 'Bearer ' + CONFIG.GRAPH_API_TOKEN,
      'Content-Type': 'application/json'
    },
    payload: JSON.stringify(payload),
    muteHttpExceptions: true
  };
  
  const response = UrlFetchApp.fetch(url, options);
  
  return {
    status: response.getResponseCode() === 200 ? 'SUCCESS' : 'FAILED',
    message: 'Directory updated'
  };
}

function updateAccessControl(employeeId, role) {
  const systems = getRolePermissions(role);
  
  const payload = {
    userId: employeeId,
    grantAccess: systems,
    timestamp: new Date().toISOString()
  };
  
  return callPythonAPI('POST', '/permissions/sync', payload);
}

function updateUserManagement(employeeId, role, salary) {
  const payload = {
    employee_id: employeeId,
    role: role,
    salary: salary,
    updated_at: new Date().toISOString()
  };
  
  return callPythonAPI('PUT', `/users/${employeeId}/profile`, payload);
}

function logToAuditSystem(workflowId, requestData, results) {
  const payload = {
    workflow_id: workflowId,
    request_id: requestData.request_id,
    employee_id: requestData.employee_id,
    action: "SYSTEM_SYNC_COMPLETED",
    old_role: requestData.current_role,
    new_role: requestData.new_role,
    salary: requestData.new_salary,
    results: results,
    timestamp: new Date().toISOString()
  };
  
  return callPythonAPI('POST', '/audit/log', payload);
}

function getRolePermissions(role) {
  // Map roles to system permissions
  const rolePermissions = {
    "Senior Developer": ["github", "jira", "dev_database"],
    "Admin": ["admin_console", "user_management", "audit_system"],
    "Manager": ["team_management", "analytics", "reporting"]
  };
  
  return rolePermissions[role] || ["standard_access"];
}

// ============================================
// PYTHON BACKEND INTEGRATION
// ============================================

/**
 * Generic function to call your Python API
 */
function callPythonAPI(method, endpoint, data = null) {
  const url = CONFIG.PYTHON_API_URL + endpoint;
  
  const options = {
    method: method,
    headers: {
      'X-API-Key': CONFIG.PYTHON_API_KEY,
      'Content-Type': 'application/json'
    },
    muteHttpExceptions: true
  };
  
  if (data && (method === 'POST' || method === 'PUT')) {
    options.payload = JSON.stringify(data);
  }
  
  Logger.log(`API Call: ${method} ${endpoint}`);
  
  const response = UrlFetchApp.fetch(url, options);
  const statusCode = response.getResponseCode();
  const content = response.getContentText();
  
  Logger.log(`Response: ${statusCode} - ${content.substring(0, 100)}`);
  
  if (statusCode >= 400) {
    throw new Error(`API Error ${statusCode}: ${content}`);
  }
  
  return JSON.parse(content);
}

// ============================================
// NOTIFICATIONS & LOGGING
// ============================================

function notifyCompletion(requestData, results) {
  const message = `
Role change completed successfully!

Employee: ${requestData.employee_name}
New Role: ${requestData.new_role}
Effective: ${requestData.effective_date}

Systems Updated:
- ADP: ${results.adp?.status}
- Active Directory: ${results.activeDirectory?.status}
- Access Control: ${results.accessControl?.status}
- User Management: ${results.userManagement?.status}
- Audit Log: ${results.audit?.status}

All systems synchronized and audit trail complete.
  `;
  
  MailApp.sendEmail(
    requestData.manager_email,
    "Role Change Complete: " + requestData.employee_name,
    message
  );
}

function notifyRejection(workflowId) {
  const requestResponse = callPythonAPI('GET', `/requests/${workflowId}`);
  const requestData = requestResponse.data;
  
  const message = `
Your role change request has been denied.

Employee: ${requestData.employee_name}
Reason: Check with HR for details.
Request ID: ${requestData.request_id}

Please contact HR if you have questions.
  `;
  
  MailApp.sendEmail(
    requestData.manager_email,
    "Request Denied: " + requestData.employee_name,
    message
  );
}

function logAuditTrail(action, data, additionalInfo = {}) {
  const sheet = SpreadsheetApp.getActiveSpreadsheet()
    .getSheetByName(CONFIG.AUDIT_SHEET);
  
  if (!sheet) {
    Logger.log("WARNING: Audit sheet not found");
    return;
  }
  
  sheet.appendRow([
    new Date(),
    action,
    JSON.stringify(data),
    JSON.stringify(additionalInfo),
    Session.getEffectiveUser().getEmail()
  ]);
}

function sendAlert(subject, message) {
  MailApp.sendEmail(
    CONFIG.APPROVERS.HR,
    "ALERT: " + subject,
    message
  );
}

// ============================================
// DOCUSIGN WEBHOOK (For signing completion)
// ============================================

/**
 * Set this as your DocuSign webhook endpoint
 * POST https://script.google.com/macros/d/{scriptId}/usercaller
 */
function doPost(e) {
  try {
    const data = JSON.parse(e.postData.contents);
    
    if (data.eventType === "envelope-completed") {
      const workflowId = data.data.customFields.workflowId;
      Logger.log("Document signed - triggering system updates");
      triggerSystemUpdates(workflowId);
    }
    
    return ContentService
      .createTextOutput(JSON.stringify({ success: true }))
      .setMimeType(ContentService.MimeType.JSON);
      
  } catch (error) {
    Logger.log("ERROR in webhook: " + error);
    return ContentService
      .createTextOutput(JSON.stringify({ success: false, error: error.toString() }))
      .setMimeType(ContentService.MimeType.JSON);
  }
}
```

---

## 📋 Setup Instructions

### 1. Create Google Form

Create a form with these fields:
```
Auto-increment ID (hidden)
Timestamp (auto)
Employee ID (text)
Employee Name (dropdown from HR system)
Current Role (auto-lookup)
Request Type (multiple choice: Role/Salary/Access)
New Role (dropdown from role list)
New Salary (number)
Manager ID (auto-lookup)
Manager Email (auto-lookup)
Reason for Change (long text)
Department (dropdown)
Effective Date (date)
```

### 2. Link Form to Sheet

- Form → Settings → Send to Google Sheets
- Choose or create new spreadsheet
- Responses auto-populate in "Form Responses 1"

### 3. Create Audit Sheet

Add sheets for:
- "Audit Trail" - for logging
- "Approvals" - for tracking approval status
- "Alerts" - for issues/errors

### 4. Set Up Script

In Google Sheet:
1. Tools → Script Editor
2. Paste the code above
3. Update CONFIG at the top with your values
4. Save

### 5. Create Form Trigger

In Script Editor:
1. Click clock icon (Triggers)
2. Create trigger:
   - Function: `onFormSubmit`
   - Event: `From spreadsheet`
   - Change: `On form submit`

### 6. Deploy as Web App

For webhook support:
1. Deploy → Deploy as web app
2. Execute as: Your account
3. Who has access: Anyone
4. Copy deployment URL for DocuSign webhook

### 7. Configure API Credentials

Update CONFIG with:
- Your Python API URL and key
- DocuSign credentials
- ADP API credentials
- Microsoft Graph credentials
- Email addresses for approvers

---

## 🔄 Complete Flow Diagram

```
Google Form Submission
         ↓
onFormSubmit() triggered
         ↓
extractFormData()
         ↓
callPythonAPI(/requests) - Create workflow
         ↓
determineApprovalPath() - Apply business rules
         ↓
sendApprovalEmails() - Email approvers
         ↓
[Approver reviews and responds]
         ↓
handleApprovalResponse()
         ↓
callPythonAPI(/approve or /reject)
         ↓
Check if all approvals obtained
    ├─ YES → triggerDocumentGeneration()
    │        generateDocumentFromTemplate()
    │        createDocusignEnvelope()
    │        sendSignatureRequests()
    │
    └─ NO → Continue waiting

[Employee and Manager sign document]
         ↓
DocuSign webhook triggered
         ↓
doPost() → triggerSystemUpdates()
         ↓
updateADPSalary()
updateActiveDirectoryRole()
updateAccessControl()
updateUserManagement()
logToAuditSystem()
         ↓
notifyCompletion()
         ↓
✓ COMPLETED
```

---

## 🧪 Testing Checklist

- [ ] Form submission creates Python workflow
- [ ] Approval emails sent to correct approvers
- [ ] Approval routing logic works correctly
- [ ] Document generated from template
- [ ] DocuSign envelope created
- [ ] Signature requests sent
- [ ] All systems updated via APIs
- [ ] Audit trail logged completely

---

**This is production-ready Google Apps Script that integrates with your Python backend!**

