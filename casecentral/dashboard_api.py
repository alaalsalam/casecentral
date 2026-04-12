import frappe
from frappe import _
from frappe.utils import add_days, cint, flt, getdate, now_datetime, today


PARTNER_ROLES = {"System Manager", "Full Firm Access", "الشريك الإداري", "الشريك المهني", "مدير المكتب"}
FINANCE_ROLES = {"Finance Scoped Access", "Accounts Manager", "Accounts User", "مسؤول الفوترة", "المحاسب"}
SECRETARY_ROLES = {"السكرتير القضائي"}
LAWYER_ROLES = {"Projects Manager", "Projects User", "Team Scoped Access", "Matter Scoped Access", "المحامي", "المحامي المتدرب", "مدير الجودة"}
ACTIVE_HEARING_STATUSES = ["Scheduled", "Adjourned", "Pending Confirmation"]
CRITICAL_PRIORITIES = ["Urgent", "Critical"]


@frappe.whitelist()
def get_dashboard_payload():
	user = frappe.session.user
	role_key = resolve_dashboard_role(user)

	builders = {
		"partner": build_partner_dashboard,
		"secretary": build_secretary_dashboard,
		"finance": build_finance_dashboard,
		"lawyer": build_lawyer_dashboard,
	}
	payload = builders.get(role_key, build_lawyer_dashboard)(user)
	payload["generated_at"] = now_datetime()
	return payload


def resolve_dashboard_role(user):
	roles = set(frappe.get_roles(user))
	if roles & PARTNER_ROLES:
		return "partner"
	if roles & FINANCE_ROLES:
		return "finance"
	if roles & SECRETARY_ROLES:
		return "secretary"
	if roles & LAWYER_ROLES:
		return "lawyer"
	return "lawyer"


def build_lawyer_dashboard(user):
	open_matter_filters = {
		"responsible_lawyer": user,
		"status": ["not in", ["Completed", "Cancelled"]],
	}
	return {
		"dashboard_key": "lawyer",
		"title": _("Lawyer Dashboard"),
		"subtitle": _("Direct visibility into my matters, hearings, and urgent tasks."),
		"cards": [
			card(_("Open Matters"), count_docs("Matter", open_matter_filters), _("Open legal matters assigned to the responsible lawyer."), list_route("Matter", open_matter_filters)),
			card(_("Hearings This Week"), count_docs("Hearing", {"hearing_date": ["between", [today(), add_days(today(), 6)]], "hearing_status": ["in", ACTIVE_HEARING_STATUSES]}), _("All upcoming hearings within the next seven days."), list_route("Hearing", {"hearing_date": ["between", [today(), add_days(today(), 6)]], "hearing_status": ["in", ACTIVE_HEARING_STATUSES]})),
			card(_("Overdue Tasks"), count_docs("Task", {"owner": user, "status": ["not in", ["Completed", "Cancelled"]], "exp_end_date": ["<", today()]}), _("Tasks that have passed their expected date and need follow-up."), list_route("Task", {"owner": user, "status": ["not in", ["Completed", "Cancelled"]], "exp_end_date": ["<", today()]})),
			card(_("Unbilled Services"), count_docs("Legal Service Entry", {"billable": 1, "invoiced": 0}), _("Billable legal services that are not linked to invoices yet."), list_route("Legal Service Entry", {"billable": 1, "invoiced": 0})),
			card(_("Recent Notifications"), count_recent_notifications(user), _("Recent work notifications assigned to you."), list_route("Case Notification Log", {"recipient_user": user})),
		],
		"tables": [
			table(_("Upcoming Hearings"), [_("Date"), _("Status"), _("Case")], get_upcoming_hearings(limit=5)),
			table(_("Overdue Tasks"), [_("Due Date"), _("Status")], get_overdue_tasks(user=user, limit=5)),
			table(_("Recent Notifications"), [_("Stage"), _("Time")], get_recent_notification_rows(user=user, limit=5)),
		],
		"actions": lawyer_actions(),
		"fallbacks": [],
	}


def build_partner_dashboard(user):
	fallbacks = []
	cards = [
		card(_("Open Matters"), count_docs("Matter", {"status": ["not in", ["Completed", "Cancelled"]]}), _("Total open legal matters within your visibility scope."), list_route("Matter", {"status": ["not in", ["Completed", "Cancelled"]]})),
		card(_("Critical Matters"), count_docs("Matter", {"status": ["not in", ["Completed", "Cancelled"]], "priority": ["in", CRITICAL_PRIORITIES]}), _("Matters that need management follow-up or a near-term legal decision."), list_route("Matter", {"status": ["not in", ["Completed", "Cancelled"]], "priority": ["in", CRITICAL_PRIORITIES]})),
		card(_("Hearings This Week"), count_docs("Hearing", {"hearing_date": ["between", [today(), add_days(today(), 6)]], "hearing_status": ["in", ACTIVE_HEARING_STATUSES]}), _("Upcoming hearings this week within your permitted scope."), list_route("Hearing", {"hearing_date": ["between", [today(), add_days(today(), 6)]], "hearing_status": ["in", ACTIVE_HEARING_STATUSES]})),
		card(_("Critical Alerts"), count_docs("Case Notification Log", {"event_stage": "Escalation"}), _("Operational escalations that warrant a management or partner decision."), list_route("Case Notification Log", {"event_stage": "Escalation"})),
	]

	if frappe.has_permission("Sales Invoice", "read"):
		cards.append(
			card(
				_("Overdue Invoices"),
				count_docs("Sales Invoice", overdue_invoice_filters()),
				_("Number of unpaid overdue invoices within your finance scope."),
				list_route("Sales Invoice", overdue_invoice_filters()),
			)
		)
	else:
		fallbacks.append(_("The overdue invoices card is hidden because Sales Invoice read access is not available for this role in the current setup."))

	return {
		"dashboard_key": "partner",
		"title": _("Partner & Office Manager Dashboard"),
		"subtitle": _("A concise view of critical matters, escalations, and operational signals."),
		"cards": cards,
		"tables": [
			table(_("Matters Requiring Decision"), [_("Status"), _("Priority"), _("Next Hearing")], get_critical_matters(limit=5)),
			table(_("Lawyer Workload"), [_("Open Matters")], get_lawyer_load(limit=5)),
			table(_("Recent Escalations"), [_("Recipient"), _("Time")], get_escalation_rows(limit=5)),
		],
		"actions": partner_actions(),
		"fallbacks": fallbacks,
	}


def build_secretary_dashboard(user):
	prep_filters = {
		"hearing_date": ["between", [today(), add_days(today(), 6)]],
		"hearing_status": ["in", ACTIVE_HEARING_STATUSES],
		"preparation_status": ["!=", "Complete"],
	}
	return {
		"dashboard_key": "secretary",
		"title": _("Court Secretary Dashboard"),
		"subtitle": _("Focused on near-term hearings, preparation, and daily alerts."),
		"cards": [
			card(_("Today's Hearings"), count_docs("Hearing", {"hearing_date": today(), "hearing_status": ["in", ACTIVE_HEARING_STATUSES]}), _("Number of hearings scheduled for today."), list_route("Hearing", {"hearing_date": today(), "hearing_status": ["in", ACTIVE_HEARING_STATUSES]})),
			card(_("Hearings Needing Preparation"), count_docs("Hearing", prep_filters), _("Upcoming hearings whose preparation is not complete yet."), list_route("Hearing", prep_filters)),
			card(_("Hearings This Week"), count_docs("Hearing", {"hearing_date": ["between", [today(), add_days(today(), 6)]], "hearing_status": ["in", ACTIVE_HEARING_STATUSES]}), _("The core operational hearing calendar for this week."), list_route("Hearing", {"hearing_date": ["between", [today(), add_days(today(), 6)]], "hearing_status": ["in", ACTIVE_HEARING_STATUSES]})),
			card(_("Recent Notifications"), count_recent_notifications(user), _("Recent notifications related to hearings and follow-up."), list_route("Case Notification Log", {"recipient_user": user})),
		],
		"tables": [
			table(_("Hearing Calendar"), [_("Date"), _("Status"), _("Case")], get_upcoming_hearings(limit=6)),
			table(_("Hearings Needing Preparation"), [_("Date"), _("Preparation Status")], get_preparation_hearings(limit=5)),
			table(_("Recent Notifications"), [_("Stage"), _("Time")], get_recent_notification_rows(user=user, limit=5)),
		],
		"actions": secretary_actions(),
		"fallbacks": [_("The missing documents card is deferred until explicit document-completeness rules are introduced.")],
	}


def build_finance_dashboard(user):
	fallbacks = []
	cards = [
		card(_("Due Invoices"), count_docs("Sales Invoice", due_invoice_filters()), _("Unpaid invoices that are due now or later this week."), list_route("Sales Invoice", due_invoice_filters())),
		card(_("Overdue Invoices"), count_docs("Sales Invoice", overdue_invoice_filters()), _("Invoices that passed the due date and remain unpaid."), list_route("Sales Invoice", overdue_invoice_filters())),
		card(_("Outstanding Balance"), format_currency(sum_field("Sales Invoice", overdue_or_open_invoice_filters(), "outstanding_amount")), _("Total outstanding balance across unpaid invoices."), list_route("Sales Invoice", overdue_or_open_invoice_filters()), numeric=False),
	]

	if frappe.has_permission("Legal Service Entry", "read"):
		cards.append(
			card(_("Unbilled Services"), count_docs("Legal Service Entry", {"billable": 1, "invoiced": 0}), _("Legal services ready for billing and not linked to sales yet."), list_route("Legal Service Entry", {"billable": 1, "invoiced": 0}))
		)
	else:
		fallbacks.append(_("The unbilled services card is hidden because Legal Service Entry read access is not available."))

	cards.append(card(_("Finance Alerts"), count_recent_notifications(user, event_type="Overdue Invoice"), _("Recent alerts related to invoicing and collection."), list_route("Case Notification Log", {"recipient_user": user, "event_type": "Overdue Invoice"})))

	return {
		"dashboard_key": "finance",
		"title": _("Accountant & Billing Dashboard"),
		"subtitle": _("Track due amounts, collections, and services ready for billing."),
		"cards": cards,
		"tables": [
			table(_("Oldest Overdue Invoices"), [_("Customer"), _("Due Date"), _("Outstanding")], get_overdue_invoice_rows(limit=5)),
			table(_("Unbilled Services"), [_("Matter"), _("Date"), _("Amount")], get_uninvoiced_service_rows(limit=5)),
			table(_("Recent Finance Alerts"), [_("Stage"), _("Time")], get_recent_notification_rows(user=user, limit=5, event_type="Overdue Invoice")),
		],
		"actions": finance_actions(),
		"fallbacks": fallbacks,
	}


def count_recent_notifications(user, event_type=None):
	filters = {"recipient_user": user, "triggered_on": [">=", add_days(today(), -7)]}
	if event_type:
		filters["event_type"] = event_type
	return count_docs("Case Notification Log", filters)


def get_upcoming_hearings(limit=5, extra_filters=None):
	filters = {
		"hearing_date": ["between", [today(), add_days(today(), 7)]],
		"hearing_status": ["in", ACTIVE_HEARING_STATUSES],
	}
	if extra_filters:
		filters.update(extra_filters)

	rows = get_list(
		"Hearing",
		fields=["name", "hearing_title", "hearing_date", "hearing_status", "preparation_status", "case"],
		filters=filters,
		order_by="hearing_date asc",
		limit=limit,
	)
	return [
		row_item(row.hearing_title or row.name, doc_route("Hearing", row.name), [row.hearing_date, row.hearing_status if hasattr(row, "hearing_status") else row.preparation_status, getattr(row, "case", "")])
		for row in rows
	]


def get_preparation_hearings(limit=5):
	rows = get_list(
		"Hearing",
		fields=["name", "hearing_title", "hearing_date", "preparation_status"],
		filters={
			"hearing_date": ["between", [today(), add_days(today(), 7)]],
			"hearing_status": ["in", ACTIVE_HEARING_STATUSES],
			"preparation_status": ["!=", "Complete"],
		},
		order_by="hearing_date asc",
		limit=limit,
	)
	return [row_item(row.hearing_title or row.name, doc_route("Hearing", row.name), [row.hearing_date, row.preparation_status]) for row in rows]


def get_overdue_tasks(user, limit=5):
	rows = get_list(
		"Task",
		fields=["name", "subject", "exp_end_date", "status"],
		filters={"owner": user, "status": ["not in", ["Completed", "Cancelled"]], "exp_end_date": ["<", today()]},
		order_by="exp_end_date asc",
		limit=limit,
	)
	return [row_item(row.subject or row.name, doc_route("Task", row.name), [row.exp_end_date, row.status]) for row in rows]


def get_recent_notification_rows(user=None, limit=5, event_type=None):
	filters = {}
	if user:
		filters["recipient_user"] = user
	if event_type:
		filters["event_type"] = event_type
	rows = get_list(
		"Case Notification Log",
		fields=["name", "subject", "event_stage", "triggered_on", "recipient_user"],
		filters=filters,
		order_by="triggered_on desc",
		limit=limit,
	)
	return [row_item(row.subject or row.name, doc_route("Case Notification Log", row.name), [row.event_stage, row.triggered_on]) for row in rows]


def get_critical_matters(limit=5):
	rows = get_list(
		"Matter",
		fields=["name", "matter_title", "status", "priority", "next_hearing_date"],
		filters={"status": ["not in", ["Completed", "Cancelled"]], "priority": ["in", CRITICAL_PRIORITIES]},
		order_by="modified desc",
		limit=limit,
	)
	return [row_item(row.matter_title or row.name, doc_route("Matter", row.name), [row.status, row.priority, row.next_hearing_date]) for row in rows]


def get_lawyer_load(limit=5):
	if not frappe.has_permission("Matter", "read"):
		return []
	rows = frappe.get_list(
		"Matter",
		fields=["responsible_lawyer", "count(name) as matter_count"],
		filters={"status": ["not in", ["Completed", "Cancelled"]], "responsible_lawyer": ["is", "set"]},
		group_by="responsible_lawyer",
		order_by="matter_count desc",
		limit_page_length=limit,
	)
	return [row_item(row.responsible_lawyer, None, [cint(row.matter_count)]) for row in rows]


def get_escalation_rows(limit=5):
	rows = get_list(
		"Case Notification Log",
		fields=["name", "subject", "recipient_user", "triggered_on"],
		filters={"event_stage": "Escalation"},
		order_by="triggered_on desc",
		limit=limit,
	)
	return [row_item(row.subject or row.name, doc_route("Case Notification Log", row.name), [row.recipient_user, row.triggered_on]) for row in rows]


def get_overdue_invoice_rows(limit=5):
	rows = get_list(
		"Sales Invoice",
		fields=["name", "customer_name", "due_date", "outstanding_amount"],
		filters=overdue_invoice_filters(),
		order_by="due_date asc",
		limit=limit,
	)
	return [row_item(row.name, doc_route("Sales Invoice", row.name), [row.customer_name, row.due_date, format_currency(row.outstanding_amount)]) for row in rows]


def get_uninvoiced_service_rows(limit=5):
	if not frappe.has_permission("Legal Service Entry", "read"):
		return []
	rows = get_list(
		"Legal Service Entry",
		fields=["name", "legal_service", "matter", "posting_date", "amount"],
		filters={"billable": 1, "invoiced": 0},
		order_by="posting_date desc",
		limit=limit,
	)
	return [row_item(row.legal_service or row.name, doc_route("Legal Service Entry", row.name), [row.matter, row.posting_date, format_currency(row.amount)]) for row in rows]


def count_docs(doctype, filters=None):
	if not frappe.has_permission(doctype, "read"):
		return 0
	rows = frappe.get_list(doctype, filters=filters or {}, fields=["count(name) as count"], limit_page_length=1)
	return cint(rows[0].count) if rows else 0


def sum_field(doctype, filters, fieldname):
	if not frappe.has_permission(doctype, "read"):
		return 0
	rows = frappe.get_list(doctype, filters=filters or {}, fields=[f"sum({fieldname}) as total"], limit_page_length=1)
	return flt(rows[0].total) if rows else 0


def get_list(doctype, *, fields, filters=None, order_by=None, limit=5):
	if not frappe.has_permission(doctype, "read"):
		return []
	return frappe.get_list(
		doctype,
		fields=fields,
		filters=filters or {},
		order_by=order_by,
		limit_page_length=limit,
	)


def card(title, value, description, route, numeric=True):
	return {
		"title": title,
		"value": value,
		"description": description,
		"route": route,
		"numeric": numeric,
	}


def table(title, columns, rows):
	return {
		"title": title,
		"columns": columns,
		"rows": rows,
	}


def row_item(title, route, values):
	return {
		"title": title,
		"route": route,
		"values": values,
	}


def doc_route(doctype, name):
	return {"route": ["Form", doctype, name]}


def list_route(doctype, filters=None):
	return {
		"route": ["List", doctype, "List"],
		"route_options": filters or {},
	}


def overdue_invoice_filters():
	return {
		"docstatus": 1,
		"outstanding_amount": [">", 0],
		"due_date": ["<", today()],
		"status": ["not in", ["Cancelled", "Paid", "Credit Note Issued"]],
	}


def due_invoice_filters():
	return {
		"docstatus": 1,
		"outstanding_amount": [">", 0],
		"due_date": ["<=", add_days(today(), 7)],
		"status": ["not in", ["Cancelled", "Paid", "Credit Note Issued"]],
	}


def overdue_or_open_invoice_filters():
	return {
		"docstatus": 1,
		"outstanding_amount": [">", 0],
		"status": ["not in", ["Cancelled", "Paid", "Credit Note Issued"]],
	}


def format_currency(value):
	currency = frappe.defaults.get_global_default("currency") or "USD"
	return frappe.utils.fmt_money(value or 0, currency=currency)


def lawyer_actions():
	return [
		action(_("Create Matter"), ["Form", "Matter", "new-matter-1"]),
		action(_("Add Hearing"), ["Form", "Hearing", "new-hearing-1"]),
		action(_("Add Legal Service Entry"), ["Form", "Legal Service Entry", "new-legal-service-entry-1"]),
		action(_("Upload Legal Document"), ["Form", "Legal Document", "new-legal-document-1"]),
	]


def partner_actions():
	return [
		action(_("View Critical Matters"), ["List", "Matter", "List"], {"priority": ["in", CRITICAL_PRIORITIES]}),
		action(_("View Escalations"), ["List", "Case Notification Log", "List"], {"event_stage": "Escalation"}),
		action(_("View Hearings"), ["List", "Hearing", "List"]),
	]


def secretary_actions():
	return [
		action(_("Add Hearing"), ["Form", "Hearing", "new-hearing-1"]),
		action(_("View Hearings"), ["List", "Hearing", "List"]),
		action(_("View Notifications"), ["List", "Case Notification Log", "List"]),
	]


def finance_actions():
	return [
		action(_("View Invoices"), ["List", "Sales Invoice", "List"]),
		action(_("Record Payment"), ["Form", "Payment Entry", "new-payment-entry-1"]),
		action(_("View Services"), ["List", "Legal Service Entry", "List"]),
	]


def action(label, route, route_options=None):
	return {"label": label, "route": route, "route_options": route_options or {}}
