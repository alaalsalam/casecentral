import frappe


DEFAULT_RULES = [
	{
		"rule_title": "Upcoming hearing reminder before 72 hours",
		"description": "Sends an early reminder for upcoming hearings to the responsible lawyer and the court secretary.",
		"event_type": "Upcoming Hearing",
		"trigger_timing": "Before Due Time",
		"offset_value": 72,
		"offset_unit": "Hour",
		"recipient_policy": "Responsible Lawyer + Court Secretary",
		"send_in_app": 1,
		"email_ready": 1,
		"cooldown_hours": 24,
		"is_system_rule": 1,
	},
	{
		"rule_title": "Escalate upcoming hearing with incomplete preparation",
		"description": "Monitors near-term hearings with incomplete preparation and escalates them to the professional partner.",
		"event_type": "Upcoming Hearing With Incomplete Preparation",
		"trigger_timing": "Before Due Time",
		"offset_value": 24,
		"offset_unit": "Hour",
		"recipient_policy": "Responsible Lawyer",
		"send_in_app": 1,
		"email_ready": 1,
		"cooldown_hours": 12,
		"escalation_after_hours": 0,
		"escalate_to_role": "الشريك المهني",
		"is_system_rule": 1,
	},
	{
		"rule_title": "Overdue task alert after 48 hours",
		"description": "Alerts the record owner when a task remains overdue to reduce work accumulation.",
		"event_type": "Overdue Task",
		"trigger_timing": "After Due Time",
		"offset_value": 48,
		"offset_unit": "Hour",
		"recipient_policy": "Record Owner",
		"send_in_app": 1,
		"email_ready": 0,
		"cooldown_hours": 24,
		"is_system_rule": 1,
	},
	{
		"rule_title": "Overdue invoice alert after 7 days",
		"description": "Alerts the billing officer or accountant about overdue invoices while keeping email readiness for later.",
		"event_type": "Overdue Invoice",
		"trigger_timing": "After Due Time",
		"offset_value": 7,
		"offset_unit": "Day",
		"recipient_policy": "Billing Officer / Accountant",
		"send_in_app": 1,
		"email_ready": 1,
		"cooldown_hours": 24,
		"escalation_after_hours": 168,
		"escalate_to_role": "مدير المكتب",
		"is_system_rule": 1,
	},
]


def execute():
	if not frappe.db.exists("DocType", "Reminder Rule"):
		return

	frappe.reload_doc("case_central", "doctype", "reminder_rule")
	frappe.reload_doc("case_central", "doctype", "case_notification_log")

	for values in DEFAULT_RULES:
		existing = frappe.db.get_value("Reminder Rule", {"rule_title": values["rule_title"]}, "name")
		if existing:
			continue

		doc = frappe.get_doc({"doctype": "Reminder Rule", **values})
		doc.insert(ignore_permissions=True)
