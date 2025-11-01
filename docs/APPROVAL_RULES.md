# Approval Rules Guide

## Overview

This document explains the approval rules engine that determines approval requirements for workflow requests. Rules are configured in `config/approval_rules.yaml`.

## Request Types

### 1. Role Change

**Description:** Employee role/position change

**Standard Approval Path:**
1. Manager approval (required)
2. Compliance review (if sensitive role)
3. Executive approval (if executive level)

**Sensitive Roles Requiring Compliance Review:**
- Security Admin
- System Administrator
- Database Administrator
- IT Director
- VP Engineering
- Chief Officer

**Example:**
```yaml
role_change:
  require_manager_approval: true
  manager_timeout_hours: 48
  require_compliance_for_roles:
    - "Security Admin"
    - "System Administrator"
```

### 2. Access Request

**Description:** System or database access grant/revoke

**Approval by Access Level:**

| Level | Manager Approval | Compliance Review | Executive Approval |
|-------|------------------|------------------|--------------------|
| Viewer | No | No | No |
| Editor | Yes | No | No |
| Admin | Yes | Yes | No |
| Superuser | Yes | Yes | Yes |

**Systems Requiring Compliance Review:**
- Production Database
- Active Directory
- Security Tools
- Financial Systems
- Email Archive

**Example:**
```yaml
access_request:
  require_manager_approval: true
  require_compliance_for_systems:
    - "Production Database"
    - "Active Directory"
```

### 3. Permission Update

**Description:** Modify existing permissions

**Risk-Based Approval:**

| Risk Level | Approval Required | Compliance | Executive |
|-----------|------------------|-----------|-----------|
| Low | Manager | No | No |
| Medium | Manager | No | No |
| High | Manager | Yes | Maybe |
| Critical | Manager | Yes | Yes |

**High-Risk Operations:**
- Granting admin access
- Multi-system access changes
- Production environment changes
- Security role modifications

## Approval Levels

### Level 1: Manager Review

**Who:** Direct manager of employee

**Responsibilities:**
- Verify business need
- Check employee readiness
- Approve/reject request
- Provide comments

**Time Limit:** 48 hours (configurable)

**Auto-Escalation:** If not completed within timeframe

**Rejection Criteria:**
- Employee performance issues
- Timing concerns
- Resource limitations
- Skill gaps

### Level 2: Compliance Review

**Who:** Compliance/Security team

**Triggered For:**
- Security roles
- Admin access
- Sensitive systems
- High-risk changes

**Responsibilities:**
- Verify compliance requirements
- Check segregation of duties
- Ensure least privilege principle
- Document security implications

**Time Limit:** 72 hours (configurable)

**Rejection Criteria:**
- Compliance violations
- Security risks
- Regulatory issues
- Access conflicts

### Level 3: Executive Review

**Who:** Department VP or C-Level

**Triggered For:**
- Executive positions
- Department changes
- Large scope changes
- Budget implications

**Responsibilities:**
- Strategic alignment
- Resource approval
- Final authorization
- Budget verification

**Time Limit:** 24 hours (configurable)

**Rejection Criteria:**
- Strategic misalignment
- Budget constraints
- Organizational changes
- Priority conflicts

## Escalation Rules

### Auto-Escalation Triggers

1. **Approval Timeout**
   ```yaml
   condition: "approval_timeout"
   days: 5
   escalate_to: "compliance_team"
   ```
   - After 5 days without approval
   - Automatically escalates to next level
   - Sends escalation notification

2. **High-Risk Change**
   ```yaml
   condition: "high_risk_change"
   escalate_to: "executive_team"
   ```
   - Security access changes
   - Admin role grants
   - System critical changes

3. **Conflicting Roles**
   ```yaml
   condition: "role_conflict"
   escalate_to: "compliance_team"
   ```
   - Segregation of duties violation
   - Conflicting access detected

### Manual Escalation

Approvers can manually escalate:
```bash
curl -X POST /api/requests/{id}/escalate \
  -H "X-API-Key: key" \
  -d '{
    "reason": "Requires executive decision",
    "escalate_to": "executive_team"
  }'
```

## Denial Rules

### Auto-Denial Conditions

```yaml
auto_deny_on:
  - condition: "no_manager"
    message: "Employee has no active manager"
  
  - condition: "employee_exit"
    message: "Employee termination pending"
  
  - condition: "access_conflict"
    message: "Proposed access creates conflict"
  
  - condition: "policy_violation"
    message: "Request violates company policy"
```

## Business Rules

### Validation Rules

Every request must pass validation:

```python
VALIDATION_RULES = {
    'role_change': [
        'employee_exists',
        'manager_is_valid',
        'new_role_available',
        'effective_date_valid',
        'no_conflicting_pending_request'
    ],
    'access_request': [
        'employee_exists',
        'systems_available',
        'access_level_valid',
        'no_access_conflict'
    ]
}
```

### Segregation of Duties

Prevent conflicting roles:
```yaml
segregation_rules:
  - cannot_have_both:
      - "Approver"
      - "Preparer"
  - cannot_have_both:
      - "Access Approver"
      - "Access Administrator"
```

### Least Privilege Principle

Grant minimum necessary access:
```yaml
least_privilege:
  default_access_level: "viewer"
  max_access_level_by_role:
    "Developer": "editor"
    "Manager": "admin"
    "Director": "superuser"
```

## Custom Rules

### Define Custom Rules

Create custom approval rules by extending base rules:

```yaml
custom_rules:
  high_salary_band_change:
    description: "Role change to salary band 7 or higher"
    require_manager: true
    require_compliance: false
    require_executive: true
    require_finance_approval: true
    
  international_access:
    description: "Access from outside home country"
    require_manager: true
    require_compliance: true
    require_security_approval: true
```

## Time-Based Rules

### Business Hours Enforcement

```yaml
time_rules:
  approval_window: "9am-5pm"
  timezone: "America/New_York"
  skip_weekends: true
  skip_holidays: true
```

### SLA Times

```yaml
sla_times:
  manager_review: 48 hours
  compliance_review: 72 hours
  executive_review: 24 hours
  total_completion: 10 business days
```

## Conditional Approval Rules

### Role-Based Conditions

```yaml
conditions:
  if_role_is_security_admin:
    - require_compliance_approval: true
    - require_audit_trail: true
    - require_additional_verification: true
  
  if_employee_is_executive:
    - require_board_approval: false  # Already has mandate
    - require_finance_approval: true
    - notify_ceo: true
```

### Department-Based Rules

```yaml
by_department:
  finance:
    require_audit: true
    require_soc2_compliance: true
    require_segregation_of_duties: true
  
  engineering:
    require_lead_approval: true
    require_security_review: true
  
  legal:
    require_compliance_review: true
    require_audit_trail: true
```

## Notification Rules

### When to Notify

```yaml
notifications:
  on_pending_approval:
    recipient: "manager"
    template: "pending_approval"
    repeat_after_hours: 24
  
  on_escalation:
    recipient: "escalation_team,original_manager"
    template: "escalation_notice"
    priority: "high"
  
  on_approval:
    recipient: "employee,manager,hr"
    template: "approval_notice"
```

## Exception Handling

### Override Approval

In urgent cases, override standard approval:

```bash
curl -X POST /api/requests/{id}/override \
  -H "X-API-Key: key" \
  -d '{
    "override_reason": "Critical business need",
    "approved_by": "EXEC-001",
    "approvals_to_skip": ["compliance_review"],
    "audit_note": "Exception approval for critical access"
  }'
```

Requires:
- Executive or Director level access
- Documented business reason
- Audit trail entry
- Compliance notification

## Audit and Compliance

### Audit Trail

Every approval decision is logged:
- Who approved/rejected
- When (timestamp)
- Comments/reason
- System information
- IP address

### Compliance Reports

Generate compliance reports:
```bash
curl -X GET /api/audit/compliance-report \
  -H "X-API-Key: key" \
  -H "start_date=2025-01-01" \
  -H "end_date=2025-01-31"
```

Reports include:
- Approval statistics
- Escalations and overrides
- Approval times
- Exception cases
- Compliance violations

## Example Workflows

### Standard Role Change

```
Employee → Manager Review (48h) → Document Gen → Completed
                ↓
          Rejected → Closed
                ↓
          Escalate → Compliance (72h) → Completed
```

### Security Admin Access

```
Employee → Manager (48h) → Compliance (72h) → Document Gen → Completed
            ↓                  ↓
         Reject           Reject → Closed
                ↓
           Escalate → Executive (24h) → Completed
```

### Executive Role Change

```
Employee → Manager (48h) → Compliance (72h) → Executive (24h) → Completed
            ↓                  ↓                    ↓
         Reject            Reject                Reject → Closed
```

## Configuration Best Practices

1. **Document Rules** - Keep approval rules documented and accessible
2. **Test Rules** - Test rule logic before deploying to production
3. **Monitor SLA** - Track approval times and identify bottlenecks
4. **Review Escalations** - Regularly review escalated requests
5. **Update Rules** - Review and update rules based on policy changes
6. **Exception Tracking** - Monitor and audit all exceptions/overrides
7. **Training** - Ensure approvers understand all rules

## Maintenance

### Review Frequency

- Monthly: Review approval metrics and SLA compliance
- Quarterly: Review and update approval rules
- Annually: Comprehensive audit of all rules and processes

### Troubleshooting

**Requests always rejected:**
- Check validation rules
- Verify employee/manager data
- Review segregation of duty rules

**Approvals taking too long:**
- Check notification delivery
- Monitor for stuck approvals
- Verify escalation rules

**Unexpected denials:**
- Review custom rules
- Check conditional rules
- Verify business rule validation

---

**Last Updated:** January 2025
**Rules Version:** 1.0.0
