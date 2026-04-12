import frappe
from frappe import _
from frappe.utils import add_to_date, get_datetime, getdate, now_datetime, today


HEARING_ACTIVE_STATUSES = ("Scheduled", "Adjourned", "Pending Confirmation")
TASK_OPEN_STATUSES = ("Open", "Working", "Pending Review", "Overdue")
INVOICE_OPEN_STATUSES = ("Unpaid", "Overdue", "Partly Paid", "Partially Paid", "Submitted")
FINANCE_ROLES = ("مسؤول الفوترة", "المحاسب", "Accounts Manager", "Accounts User")
SECRETARY_ROLES = ("السكرتير القضائي",)
HEARING_EVENT_TYPES = {"Upcoming Hearing", "Upcoming Hearing With Incomplete Preparation"}


def process_scheduled_rules():
	if not frappe.db.exists("DocType", "Reminder Rule"):
		return

	for rule_name in frappe.get_all(
		"Reminder Rule",
		filters={"is_active": 1},
		pluck="name",
	):
		rule = frappe.get_cached_doc("Reminder Rule", rule_name)
		process_rule(rule)


def process_document_event(reference_doctype, reference_name, event_types=None):
	if not frappe.db.exists("DocType", "Reminder Rule") or not reference_doctype or not reference_name:
		return

	filters = {"is_active": 1, "reference_doctype": reference_doctype}
	if event_types:
		filters["event_type"] = ["in", list(event_types)]

	for rule_name in frappe.get_all("Reminder Rule", filters=filters, pluck="name"):
		rule = frappe.get_cached_doc("Reminder Rule", rule_name)
		process_rule(rule, reference_name=reference_name)


def process_rule(rule, reference_name=None):
	if rule.event_type in HEARING_EVENT_TYPES:
		process_hearing_rule(rule, reference_name=reference_name)
	elif rule.event_type == "Overdue Task":
		process_task_rule(rule, reference_name=reference_name)
	elif rule.event_type == "Overdue Invoice":
		process_invoice_rule(rule, reference_name=reference_name)


def process_hearing_rule(rule, reference_name=None):
	now = now_datetime()
	filters = {
		"hearing_status": ["in", HEARING_ACTIVE_STATUSES],
		"hearing_date": [">=", add_to_date(today(), days=-1)],
	}
	if reference_name:
		filters["name"] = reference_name

	for hearing_row in frappe.get_all(
		"Hearing",
		filters=filters,
		fields=[
			"name",
			"hearing_title",
			"matter",
			"legal_track",
			"case",
			"hearing_date",
			"hearing_time",
			"preparation_status",
		],
	):
		hearing_row.doctype = "Hearing"
		hearing_dt = get_datetime(f"{hearing_row.hearing_date} {hearing_row.hearing_time or '00:00:00'}")
		scheduled_for = add_to_date(hearing_dt, hours=-get_rule_offset_hours(rule), as_datetime=True)
		if now < scheduled_for:
			continue
		if hearing_dt < add_to_date(now, hours=-2):
			continue
		if rule.event_type == "Upcoming Hearing With Incomplete Preparation" and hearing_row.preparation_status == "Complete":
			continue

		recipients = resolve_recipients(rule, hearing_row, escalation=False)
		dispatch_notifications(
			rule=rule,
			doc=hearing_row,
			recipients=recipients,
			scheduled_for=scheduled_for,
			event_stage="Primary",
			subject=build_subject(rule.event_type, hearing_row),
			message=build_hearing_message(rule.event_type, hearing_row),
		)

		if rule.escalate_to_role and should_trigger_escalation(rule, scheduled_for, now):
			dispatch_notifications(
				rule=rule,
				doc=hearing_row,
				recipients=resolve_recipients(rule, hearing_row, escalation=True),
				scheduled_for=scheduled_for,
				event_stage="Escalation",
				subject=build_subject(rule.event_type, hearing_row, escalated=True),
				message=build_hearing_message(rule.event_type, hearing_row, escalated=True),
			)


def process_task_rule(rule, reference_name=None):
	now = now_datetime()
	filters = {"status": ["in", TASK_OPEN_STATUSES], "exp_end_date": ["is", "set"]}
	if reference_name:
		filters["name"] = reference_name

	for task_row in frappe.get_all(
		"Task",
		filters=filters,
		fields=["name", "subject", "owner", "exp_end_date", "status", "matter"],
	):
		task_row.doctype = "Task"
		scheduled_for = get_datetime(
			add_to_date(
			f"{task_row.exp_end_date} 00:00:00",
			hours=get_rule_offset_hours(rule),
			as_datetime=True,
			)
		)
		if now < scheduled_for:
			continue

		dispatch_notifications(
			rule=rule,
			doc=task_row,
			recipients=resolve_recipients(rule, task_row, escalation=False),
			scheduled_for=scheduled_for,
			event_stage="Primary",
			subject=build_subject(rule.event_type, task_row),
			message=build_task_message(task_row),
		)


def process_invoice_rule(rule, reference_name=None):
	now = now_datetime()
	filters = {
		"docstatus": 1,
		"due_date": ["is", "set"],
		"outstanding_amount": [">", 0],
		"status": ["not in", ["Cancelled", "Paid", "Credit Note Issued"]],
	}
	if reference_name:
		filters["name"] = reference_name

	for invoice_row in frappe.get_all(
		"Sales Invoice",
		filters=filters,
		fields=["name", "customer_name", "owner", "due_date", "status", "outstanding_amount", "matter"],
	):
		invoice_row.doctype = "Sales Invoice"
		scheduled_for = get_datetime(
			add_to_date(
				f"{invoice_row.due_date} 00:00:00",
				hours=get_rule_offset_hours(rule),
				as_datetime=True,
			)
		)
		if now < scheduled_for:
			continue

		dispatch_notifications(
			rule=rule,
			doc=invoice_row,
			recipients=resolve_recipients(rule, invoice_row, escalation=False),
			scheduled_for=scheduled_for,
			event_stage="Primary",
			subject=build_subject(rule.event_type, invoice_row),
			message=build_invoice_message(invoice_row),
		)

		if rule.escalate_to_role and should_trigger_escalation(rule, scheduled_for, now):
			dispatch_notifications(
				rule=rule,
				doc=invoice_row,
				recipients=resolve_recipients(rule, invoice_row, escalation=True),
				scheduled_for=scheduled_for,
				event_stage="Escalation",
				subject=build_subject(rule.event_type, invoice_row, escalated=True),
				message=build_invoice_message(invoice_row, escalated=True),
			)


def dispatch_notifications(rule, doc, recipients, scheduled_for, event_stage, subject, message):
	if not recipients:
		return

	context = get_reference_context(doc.doctype if hasattr(doc, "doctype") else None, doc.name)
	if not context["reference_doctype"]:
		context["reference_doctype"] = doc.doctype if hasattr(doc, "doctype") else getattr(doc, "doctype", None)

	for recipient in recipients:
		user = recipient.get("user")
		if not user or not user_can_receive(user):
			continue
		if not has_reference_access(user, context["reference_doctype"], context["reference_name"], context["matter"]):
			continue

		create_notification_records(
			rule=rule,
			context=context,
			recipient_user=user,
			recipient_role=recipient.get("role"),
			scheduled_for=scheduled_for,
			event_stage=event_stage,
			subject=subject,
			message=message,
		)


def create_notification_records(
	rule,
	context,
	recipient_user,
	recipient_role,
	scheduled_for,
	event_stage,
	subject,
	message,
):
	if rule.send_in_app:
		if not should_skip_duplicate(rule, context, recipient_user, "In App", event_stage):
			desk_log = create_desk_notification(
				recipient_user=recipient_user,
				reference_doctype=context["reference_doctype"],
				reference_name=context["reference_name"],
				subject=subject,
				message=message,
			)
			create_case_notification_log(
				rule=rule,
				context=context,
				recipient_user=recipient_user,
				recipient_role=recipient_role,
				channel="In App",
				status="Created",
				scheduled_for=scheduled_for,
				event_stage=event_stage,
				subject=subject,
				message=message,
				desk_notification_log=desk_log,
			)

	if rule.email_ready:
		if not should_skip_duplicate(rule, context, recipient_user, "Email", event_stage):
			create_case_notification_log(
				rule=rule,
				context=context,
				recipient_user=recipient_user,
				recipient_role=recipient_role,
				channel="Email",
				status="Ready to Send",
				scheduled_for=scheduled_for,
				event_stage=event_stage,
				subject=subject,
				message=message,
			)


def create_case_notification_log(
	*,
	rule,
	context,
	recipient_user,
	recipient_role,
	channel,
	status,
	scheduled_for,
	event_stage,
	subject,
	message,
	desk_notification_log=None,
):
	unique_key = build_unique_key(rule.name, event_stage, channel, context["reference_doctype"], context["reference_name"], recipient_user)
	if frappe.db.exists("Case Notification Log", {"unique_key": unique_key}):
		return

	doc = frappe.get_doc(
		{
			"doctype": "Case Notification Log",
			"log_title": f"{rule.rule_title} - {recipient_user}",
			"reminder_rule": rule.name,
			"event_type": rule.event_type,
			"event_stage": event_stage,
			"channel": channel,
			"status": status,
			"recipient_user": recipient_user,
			"recipient_role": recipient_role,
			"scheduled_for": scheduled_for,
			"reference_doctype": context["reference_doctype"],
			"reference_name": context["reference_name"],
			"matter": context["matter"],
			"legal_track": context["legal_track"],
			"case": context["case"],
			"confidentiality_level": context["confidentiality_level"],
			"subject": subject,
			"message": message,
			"unique_key": unique_key,
			"desk_notification_log": desk_notification_log,
		}
	)
	doc.insert(ignore_permissions=True)


def create_desk_notification(*, recipient_user, reference_doctype, reference_name, subject, message):
	doc = frappe.get_doc(
		{
			"doctype": "Notification Log",
			"for_user": recipient_user,
			"type": "Alert",
			"document_type": reference_doctype,
			"document_name": reference_name,
			"subject": subject,
			"email_content": message,
		}
	)
	doc.insert(ignore_permissions=True)
	return doc.name


def resolve_recipients(rule, doc, escalation=False):
	if escalation and rule.escalate_to_role:
		return get_users_for_roles((rule.escalate_to_role,))

	if rule.recipient_policy == "Responsible Lawyer":
		user = get_responsible_lawyer(doc)
		return [{"user": user, "role": "Responsible Lawyer"}] if user else []

	if rule.recipient_policy == "Responsible Lawyer + Court Secretary":
		recipients = []
		lawyer = get_responsible_lawyer(doc)
		if lawyer:
			recipients.append({"user": lawyer, "role": "Responsible Lawyer"})
		recipients.extend(get_users_for_roles(SECRETARY_ROLES))
		return unique_recipients(recipients)

	if rule.recipient_policy == "Record Owner":
		owner = getattr(doc, "owner", None) or frappe.db.get_value(doc.doctype, doc.name, "owner")
		return [{"user": owner, "role": "Record Owner"}] if owner else []

	if rule.recipient_policy == "Billing Officer / Accountant":
		return get_users_for_roles(FINANCE_ROLES)

	return []


def get_responsible_lawyer(doc):
	matter_name = getattr(doc, "matter", None)
	if not matter_name and getattr(doc, "doctype", None) == "Hearing":
		matter_name = frappe.db.get_value("Hearing", doc.name, "matter")

	if matter_name:
		return frappe.db.get_value("Matter", matter_name, "responsible_lawyer")

	if getattr(doc, "doctype", None) == "Task":
		return getattr(doc, "owner", None)

	return None


def get_reference_context(reference_doctype, reference_name):
	context = {
		"reference_doctype": reference_doctype,
		"reference_name": reference_name,
		"matter": None,
		"legal_track": None,
		"case": None,
		"confidentiality_level": None,
	}
	if not reference_doctype or not reference_name or not frappe.db.exists(reference_doctype, reference_name):
		return context

	if reference_doctype == "Hearing":
		values = frappe.db.get_value(
			"Hearing",
			reference_name,
			["matter", "legal_track", "case"],
			as_dict=True,
		)
		if values:
			context.update(values)

	if reference_doctype == "Task":
		context["matter"] = frappe.db.get_value("Task", reference_name, "matter")

	if reference_doctype == "Sales Invoice":
		context["matter"] = frappe.db.get_value("Sales Invoice", reference_name, "matter")

	if context["matter"]:
		context["confidentiality_level"] = frappe.db.get_value("Matter", context["matter"], "confidentiality_level")

	return context


def has_reference_access(user, reference_doctype, reference_name, matter_name=None):
	if not user or user == "Guest":
		return False
	if not frappe.db.exists("User", user):
		return False

	if reference_doctype and reference_name and frappe.db.exists(reference_doctype, reference_name):
		doc = frappe.get_doc(reference_doctype, reference_name)
		return frappe.has_permission(reference_doctype, "read", doc=doc, user=user)

	if matter_name and frappe.db.exists("Matter", matter_name):
		doc = frappe.get_doc("Matter", matter_name)
		return frappe.has_permission("Matter", "read", doc=doc, user=user)

	return False


def get_users_for_roles(role_names):
	users = []
	for role_name in role_names:
		for user in frappe.get_all(
			"Has Role",
			filters={"role": role_name, "parenttype": "User"},
			pluck="parent",
		):
			if user_can_receive(user):
				users.append({"user": user, "role": role_name})
	return unique_recipients(users)


def user_can_receive(user):
	if not user or user in {"Administrator", "Guest"}:
		return user == "Administrator"
	return frappe.db.get_value("User", user, "enabled") == 1


def should_skip_duplicate(rule, context, recipient_user, channel, event_stage):
	if not rule.cooldown_hours:
		return False

	cutoff = add_to_date(now_datetime(), hours=-int(rule.cooldown_hours), as_datetime=True)
	return bool(
		frappe.get_all(
			"Case Notification Log",
			filters={
				"reminder_rule": rule.name,
				"reference_doctype": context["reference_doctype"],
				"reference_name": context["reference_name"],
				"recipient_user": recipient_user,
				"channel": channel,
				"event_stage": event_stage,
				"triggered_on": [">=", cutoff],
			},
			limit=1,
		)
	)


def should_trigger_escalation(rule, scheduled_for, current_time):
	if not rule.escalate_to_role:
		return False
	if rule.escalation_after_hours is None:
		return False
	return current_time >= add_to_date(scheduled_for, hours=int(rule.escalation_after_hours), as_datetime=True)


def build_subject(event_type, doc, escalated=False):
	prefix = _("Escalation") if escalated else _("Alert")
	return _("{0}: {1} - {2}").format(prefix, _(event_type), doc.name)


def build_hearing_message(event_type, hearing_row, escalated=False):
	if event_type == "Upcoming Hearing With Incomplete Preparation":
		return (
			_("The hearing {0} on {1} is still marked as {2}.").format(
				hearing_row.hearing_title or hearing_row.name,
				hearing_row.hearing_date,
				_(hearing_row.preparation_status or "Not Set"),
			)
		)

	lead = _("Urgent follow-up is required.") if escalated else _("Please review preparation and related tasks.")
	return _("There is an upcoming hearing titled {0} on {1}. {2}").format(
		hearing_row.hearing_title or hearing_row.name,
		hearing_row.hearing_date,
		lead,
	)


def build_task_message(task_row):
	return _("The task {0} has been overdue since {1}. Please resolve it or update its status.").format(
		task_row.subject or task_row.name,
		task_row.exp_end_date,
	)


def build_invoice_message(invoice_row, escalated=False):
	lead = _("Management follow-up is required.") if escalated else _("Please follow up on collection.")
	return (
		_("Invoice {0} for customer {1} is overdue with outstanding amount {2}. {3}").format(
			invoice_row.name,
			invoice_row.customer_name or _("Not Set"),
			invoice_row.outstanding_amount,
			lead,
		)
	)


def get_rule_offset_hours(rule):
	value = int(rule.offset_value or 0)
	if rule.offset_unit == "Day":
		return value * 24
	return value


def unique_recipients(recipients):
	seen = set()
	unique = []
	for recipient in recipients:
		key = recipient.get("user")
		if not key or key in seen:
			continue
		seen.add(key)
		unique.append(recipient)
	return unique


def build_unique_key(rule_name, event_stage, channel, reference_doctype, reference_name, recipient_user):
	return "::".join(
		[
			rule_name,
			event_stage,
			channel,
			reference_doctype or "",
			reference_name or "",
			recipient_user or "",
			str(getdate(today())),
		]
	)
