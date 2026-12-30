---
name: operations-insights-db
description: Schema for Operations Insights database tracking departmental workflows, audits, and routing gaps
---

# Operations Insights Database

## Tables Overview

### 1. Department
**Columns:**
- DepartmentID (INTEGER, PRIMARY KEY)
- Name (TEXT, NOT NULL)

**Purpose:** Maps department names to unique identifiers.

**All Department Names (MUST match exactly - case sensitive):**
- Claims Processing Unit
- Compliance & Risk Management
- Customer Support Operations
- Finance Operations
- Human Resources
- IT Operations & Infrastructure
- Legal & Contract Management
- Marketing Operations
- Procurement & Vendor Mgmt
- Sales Operations

**Row Count:** 10 departments

---

### 2. Workflow
**Columns:**
- WorkflowID (INTEGER, PRIMARY KEY)
- Name (TEXT, NOT NULL)
- DepartmentID (INTEGER, FOREIGN KEY references Department.DepartmentID)

**Purpose:** Business processes associated with specific departments.

**All Workflow Names by Department:**

**Claims Processing Unit:**
- Claims Approval
- Claims Investigation
- Claims Settlement

**Compliance & Risk Management:**
- Audit Coordination
- Risk Assessment

**Customer Support Operations:**
- Customer Escalation Handling
- Customer Feedback Processing
- Ticket Routing

**Finance Operations:**
- Budget Allocation
- Expense Reimbursement
- Invoice Processing

**Human Resources:**
- Employee Onboarding
- Performance Review Workflow

**IT Operations & Infrastructure:**
- Change Request Processing
- Incident Management

**Legal & Contract Management:**
- Compliance Review
- Contract Review
- Legal Documentation

**Marketing Operations:**
- Campaign Approval
- Content Review

**Procurement & Vendor Mgmt:**
- Purchase Order Approval
- Supplier Performance Review
- Vendor Onboarding

**Sales Operations:**
- Deal Approval
- Lead Qualification

**Row Count:** 25 workflows

**Relationship:** Each workflow belongs to exactly one department. Each department has 2-3 workflows.

---

### 3. AuditLog
**Columns:**
- AuditID (TEXT, PRIMARY KEY)
- WorkflowID (INTEGER, FOREIGN KEY references Workflow.WorkflowID)
- Quarter (TEXT)
- Issue (TEXT)
- RootCause (TEXT)
- Recommendation (TEXT)

**Purpose:** Historical record of SLA failures and operational issues discovered during audits, including root cause analysis and recommended fixes.

**Quarter Values (MUST match exactly):**
- Q1-2024
- Q2-2024

**Row Count:** 25 audit entries

**Relationship:** Each audit entry is linked to one workflow. Each workflow can have multiple audit entries.

---

### 4. RoutingGap
**Columns:**
- GapID (TEXT, PRIMARY KEY)
- WorkflowID (INTEGER, FOREIGN KEY references Workflow.WorkflowID)
- Description (TEXT)
- AgeHours (INTEGER)
- Severity (TEXT)
- Status (TEXT)

**Purpose:** Current unresolved operational issues and routing problems in workflows. Tracks how long issues have been open and their severity.

**Severity Levels (MUST use exactly):**
- Critical (6 gaps)
- High (13 gaps - most common)
- Medium (8 gaps)
- Low (3 gaps)

**Status Values (MUST use exactly):**
- Open (23 gaps - most common, 77% of all gaps)
- In Progress (3 gaps)
- Resolved (4 gaps)

**AgeHours Details:**
- Range: 2 to 168 hours (7 days)
- Average: 64.5 hours (~2.7 days)
- Issues older than 48 hours are concerning
- Critical issues older than 24 hours need immediate attention

**Row Count:** 30 routing gaps

**Relationship:** Each gap is associated with one workflow. Each workflow can have multiple routing gaps.

---

### 5. FollowUpAction
**Columns:**
- ActionID (TEXT, PRIMARY KEY)
- GapID (TEXT, FOREIGN KEY references RoutingGap.GapID)
- DepartmentID (INTEGER, FOREIGN KEY references Department.DepartmentID)
- AssignedTo (TEXT)
- ActionDescription (TEXT)
- DueDate (TEXT)
- Status (TEXT)

**Purpose:** Remediation tasks assigned to fix routing gaps. Tracks who is responsible and when actions are due.

**Status Values (MUST use exactly):**
- Pending (23 actions - most common, 77% of all actions)
- In Progress (3 actions)
- Completed (4 actions)

**DueDate Format:** YYYY-MM-DD (e.g., 2024-07-25, 2024-08-01)
**DueDate Range:** 2024-07-10 to 2024-08-12

**AssignedTo Format:** Email addresses (e.g., finance_ops@company.com, cfo@company.com)

**Row Count:** 30 follow-up actions

**Relationships:** 
- Each action is linked to one routing gap (many actions can address the same gap)
- Each action is assigned to one department for accountability

---

## Table Relationships Explained

**Department to Workflow:**
- Type: One-to-Many
- A department can have multiple workflows (2-3 typically)
- Each workflow belongs to exactly one department
- Join condition: Workflow.DepartmentID = Department.DepartmentID

**Workflow to AuditLog:**
- Type: One-to-Many
- A workflow can have multiple historical audit entries
- Each audit entry relates to one workflow
- Join condition: AuditLog.WorkflowID = Workflow.WorkflowID

**Workflow to RoutingGap:**
- Type: One-to-Many
- A workflow can have multiple current routing gaps
- Each gap relates to one workflow
- Join condition: RoutingGap.WorkflowID = Workflow.WorkflowID

**RoutingGap to FollowUpAction:**
- Type: One-to-Many
- A routing gap can have multiple follow-up actions assigned to fix it
- Each action addresses one specific gap
- Join condition: FollowUpAction.GapID = RoutingGap.GapID

**Department to FollowUpAction:**
- Type: One-to-Many (Direct link)
- A department can be assigned multiple follow-up actions
- Each action is assigned to one department
- Join condition: FollowUpAction.DepartmentID = Department.DepartmentID
- Note: This creates a direct accountability link separate from the Workflow relationship

**Complete Chain:**
To trace from Department to all related data: Department → Workflow → (AuditLog OR RoutingGap → FollowUpAction)

---

## Important Notes

### Exact String Matching Required
1. **Department Names:** Must match exactly including spaces, capitalization, and ampersands
   - Correct: 'Finance Operations'
   - Correct: 'Procurement & Vendor Mgmt'
   - Wrong: 'finance operations' (lowercase will return zero results)
   - Wrong: 'Procurement and Vendor Mgmt' (must use &)

2. **Quarter Format:** Must include hyphen
   - Correct: 'Q1-2024'
   - Wrong: 'Q12024', 'Q1 2024'

3. **Severity and Status:** Must use exact capitalization
   - Correct: 'Critical', 'High', 'Medium', 'Low'
   - Correct: 'Open', 'In Progress', 'Resolved', 'Pending', 'Completed'
   - Wrong: 'critical', 'CRITICAL', 'in progress'

### Business Rules

1. **Aging Thresholds:**
   - AgeHours > 48: Issue is concerning and should be prioritized
   - AgeHours > 24 AND Severity = 'Critical': Needs immediate attention
   - Average age is 64.5 hours, so issues above this are older than typical

2. **Status Interpretation:**
   - 77% of RoutingGaps have Status = 'Open' (unaddressed issues)
   - 77% of FollowUpActions have Status = 'Pending' (not yet started)
   - This parallel suggests many identified gaps don't have active remediation yet

3. **Severity Distribution:**
   - 'High' severity is most common (43% of gaps)
   - 'Critical' represents 20% of gaps but requires urgent attention
   - When filtering by priority, use: WHERE Severity IN ('Critical', 'High')

4. **Date Handling:**
   - DueDate is stored as TEXT in YYYY-MM-DD format
   - Compare as strings: WHERE DueDate < '2024-08-01'
   - For overdue actions: WHERE Status != 'Completed' AND DueDate < date('now')

5. **Department Naming Convention:**
   - Some departments use full names (Finance Operations)
   - Some use abbreviations with & (Procurement & Vendor Mgmt)
   - Always query the Department table first if unsure of exact name

### Common Query Patterns

**Pattern 1: Get data for a specific department**
When joining from Department to get workflow-related data:
```
FROM [WorkflowRelatedTable]
JOIN Workflow W ON [condition]
JOIN Department D ON W.DepartmentID = D.DepartmentID
WHERE D.Name = '[Exact Department Name]'
```

**Pattern 2: Get data with multiple table chain**
When traversing the full relationship chain:
```
FROM FollowUpAction FA
JOIN RoutingGap RG ON FA.GapID = RG.GapID
JOIN Workflow W ON RG.WorkflowID = W.WorkflowID
JOIN Department D ON W.DepartmentID = D.DepartmentID
```

**Pattern 3: Filtering by severity and status**
For high-priority open issues:
```
WHERE Status = 'Open' AND Severity IN ('Critical', 'High')
```

**Pattern 4: Aggregating by department**
Use Department name in GROUP BY:
```
GROUP BY D.Name
ORDER BY COUNT(*) DESC
```

---

## Example Queries

### Get audit issues for Finance department in Q1
```sql
SELECT Issue, RootCause, Recommendation
FROM AuditLog A
JOIN Workflow W ON A.WorkflowID = W.WorkflowID
JOIN Department D ON W.DepartmentID = D.DepartmentID
WHERE D.Name = 'Finance Operations' AND A.Quarter = 'Q1-2024'
LIMIT 10
```

### Count unresolved issues by department
```sql
SELECT D.Name, COUNT(*) as IssueCount
FROM RoutingGap RG
JOIN Workflow W ON RG.WorkflowID = W.WorkflowID
JOIN Department D ON W.DepartmentID = D.DepartmentID
WHERE RG.Status = 'Open'
GROUP BY D.Name
ORDER BY IssueCount DESC
LIMIT 10
```

### Find critical gaps with their assigned actions
```sql
SELECT RG.Description, RG.AgeHours, FA.ActionDescription, FA.AssignedTo, FA.Status
FROM RoutingGap RG
JOIN FollowUpAction FA ON RG.GapID = FA.GapID
WHERE RG.Severity = 'Critical' AND RG.Status = 'Open'
ORDER BY RG.AgeHours DESC
LIMIT 10
```

### Get workflows with most audit issues
```sql
SELECT W.Name, D.Name as Department, COUNT(*) as AuditCount
FROM AuditLog A
JOIN Workflow W ON A.WorkflowID = W.WorkflowID
JOIN Department D ON W.DepartmentID = D.DepartmentID
GROUP BY W.Name, D.Name
ORDER BY AuditCount DESC
LIMIT 10
```
