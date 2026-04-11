import frappe
from frappe import _
from frappe.utils import add_days, cint, flt, getdate, now_datetime, today


PARTNER_ROLES = {"System Manager", "Full Firm Access", "الشريك الإداري", "الشريك المهني", "مدير المكتب"}
FINANCE_ROLES = {"Finance Scoped Access", "Accounts Manager", "Accounts User", "مسؤول الفوترة", "المحاسب"}
SECRETARY_ROLES = {"السكرتير القضائي"}
LAWYER_ROLES = {"Projects Manager", "Projects User", "Team Scoped Access", "Matter Scoped Access", "المحامي", "المحامي المتدرب", "مدير الجودة"}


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
		"title": "لوحة المحامي",
		"subtitle": "متابعة ملفاتي وجلساتي والمهام العاجلة بشكل مباشر.",
		"cards": [
			card("ملفاتي المفتوحة", count_docs("Matter", open_matter_filters), "الملفات القانونية المفتوحة للمحامي المسؤول.", list_route("Matter", open_matter_filters)),
			card("جلسات هذا الأسبوع", count_docs("Hearing", {"hearing_date": ["between", [today(), add_days(today(), 6)]], "hearing_status": ["in", ["مجدولة", "مؤجلة", "بانتظار التأكيد"]]}), "كل الجلسات القادمة خلال الأيام السبعة المقبلة.", list_route("Hearing", {"hearing_date": ["between", [today(), add_days(today(), 6)]], "hearing_status": ["in", ["مجدولة", "مؤجلة", "بانتظار التأكيد"]]})),
			card("مهامي المتأخرة", count_docs("Task", {"owner": user, "status": ["not in", ["Completed", "Cancelled"]], "exp_end_date": ["<", today()]}), "المهام التي تجاوزت تاريخها المتوقع وتحتاج متابعة.", list_route("Task", {"owner": user, "status": ["not in", ["Completed", "Cancelled"]], "exp_end_date": ["<", today()]})),
			card("خدمات غير مفوترة", count_docs("Legal Service Entry", {"billable": 1, "invoiced": 0}), "الخدمات القانونية القابلة للفوترة ولم تُربط بعد بفواتير.", list_route("Legal Service Entry", {"billable": 1, "invoiced": 0})),
			card("إشعاراتي الحديثة", count_recent_notifications(user), "إشعارات العمل الحديثة التي خُصصت لك.", list_route("Case Notification Log", {"recipient_user": user})),
		],
		"tables": [
			table("الجلسات القادمة", ["التاريخ", "الحالة", "القضية"], get_upcoming_hearings(limit=5)),
			table("المهام المتأخرة", ["الاستحقاق", "الحالة"], get_overdue_tasks(user=user, limit=5)),
			table("آخر الإشعارات", ["المرحلة", "الوقت"], get_recent_notification_rows(user=user, limit=5)),
		],
		"actions": lawyer_actions(),
		"fallbacks": [],
	}


def build_partner_dashboard(user):
	fallbacks = []
	cards = [
		card("الملفات المفتوحة", count_docs("Matter", {"status": ["not in", ["Completed", "Cancelled"]]}), "إجمالي الملفات القانونية المفتوحة ضمن نطاق صلاحياتك.", list_route("Matter", {"status": ["not in", ["Completed", "Cancelled"]]})),
		card("الملفات الحرجة", count_docs("Matter", {"status": ["not in", ["Completed", "Cancelled"]], "priority": ["in", ["عاجل", "حرج"]]}), "الملفات التي تتطلب متابعة إدارية أو قرارًا مهنيًا قريبًا.", list_route("Matter", {"status": ["not in", ["Completed", "Cancelled"]], "priority": ["in", ["عاجل", "حرج"]]})),
		card("جلسات هذا الأسبوع", count_docs("Hearing", {"hearing_date": ["between", [today(), add_days(today(), 6)]], "hearing_status": ["in", ["مجدولة", "مؤجلة", "بانتظار التأكيد"]]}), "الجلسات القادمة هذا الأسبوع ضمن الملفات المرئية لك.", list_route("Hearing", {"hearing_date": ["between", [today(), add_days(today(), 6)]], "hearing_status": ["in", ["مجدولة", "مؤجلة", "بانتظار التأكيد"]]})),
		card("تنبيهات حرجة", count_docs("Case Notification Log", {"event_stage": "تصعيد"}), "التصعيدات التشغيلية التي تستحق قرارًا إداريًا أو مهنيًا.", list_route("Case Notification Log", {"event_stage": "تصعيد"})),
	]

	if frappe.has_permission("Sales Invoice", "read"):
		cards.append(
			card(
				"الفواتير المتأخرة",
				count_docs("Sales Invoice", overdue_invoice_filters()),
				"عدد الفواتير المتأخرة غير المسددة ضمن نطاق صلاحياتك المالية.",
				list_route("Sales Invoice", overdue_invoice_filters()),
			)
		)
	else:
		fallbacks.append("بطاقة الفواتير المتأخرة غير معروضة لأن صلاحية قراءة الفواتير غير متاحة لهذا الدور في النظام الحالي.")

	return {
		"dashboard_key": "partner",
		"title": "لوحة الشريك ومدير المكتب",
		"subtitle": "رؤية مختصرة للملفات الحرجة والتصعيدات والإشارات التشغيلية.",
		"cards": cards,
		"tables": [
			table("ملفات تحتاج قرار", ["الحالة", "الأولوية", "الجلسة القادمة"], get_critical_matters(limit=5)),
			table("أداء المحامين", ["ملفات مفتوحة"], get_lawyer_load(limit=5)),
			table("آخر التصعيدات", ["المستلم", "الوقت"], get_escalation_rows(limit=5)),
		],
		"actions": partner_actions(),
		"fallbacks": fallbacks,
	}


def build_secretary_dashboard(user):
	prep_filters = {
		"hearing_date": ["between", [today(), add_days(today(), 6)]],
		"hearing_status": ["in", ["مجدولة", "مؤجلة", "بانتظار التأكيد"]],
		"preparation_status": ["!=", "مكتمل"],
	}
	return {
		"dashboard_key": "secretary",
		"title": "لوحة السكرتير القضائي",
		"subtitle": "تركيز على الجلسات القريبة والتحضير والتنبيهات اليومية.",
		"cards": [
			card("جلسات اليوم", count_docs("Hearing", {"hearing_date": today(), "hearing_status": ["in", ["مجدولة", "مؤجلة", "بانتظار التأكيد"]]}), "عدد الجلسات المجدولة لليوم.", list_route("Hearing", {"hearing_date": today(), "hearing_status": ["in", ["مجدولة", "مؤجلة", "بانتظار التأكيد"]]})),
			card("جلسات تحتاج تحضير", count_docs("Hearing", prep_filters), "الجلسات القريبة التي لم يكتمل تحضيرها بعد.", list_route("Hearing", prep_filters)),
			card("جلسات هذا الأسبوع", count_docs("Hearing", {"hearing_date": ["between", [today(), add_days(today(), 6)]], "hearing_status": ["in", ["مجدولة", "مؤجلة", "بانتظار التأكيد"]]}), "الرزنامة التشغيلية الأساسية لهذا الأسبوع.", list_route("Hearing", {"hearing_date": ["between", [today(), add_days(today(), 6)]], "hearing_status": ["in", ["مجدولة", "مؤجلة", "بانتظار التأكيد"]]})),
			card("إشعاراتي الحديثة", count_recent_notifications(user), "الإشعارات الحديثة المرتبطة بالجلسات والمتابعة.", list_route("Case Notification Log", {"recipient_user": user})),
		],
		"tables": [
			table("رزنامة الجلسات", ["التاريخ", "الحالة", "القضية"], get_upcoming_hearings(limit=6)),
			table("جلسات تحتاج تحضير", ["التاريخ", "حالة التحضير"], get_preparation_hearings(limit=5)),
			table("آخر الإشعارات", ["المرحلة", "الوقت"], get_recent_notification_rows(user=user, limit=5)),
		],
		"actions": secretary_actions(),
		"fallbacks": ["بطاقة الملفات الناقصة مستندات مؤجلة حتى تتوفر قواعد اكتمال المستندات بشكل صريح."],
	}


def build_finance_dashboard(user):
	fallbacks = []
	cards = [
		card("فواتير مستحقة", count_docs("Sales Invoice", due_invoice_filters()), "الفواتير غير المسددة التي حل أجلها أو يقترب هذا الأسبوع.", list_route("Sales Invoice", due_invoice_filters())),
		card("فواتير متأخرة", count_docs("Sales Invoice", overdue_invoice_filters()), "الفواتير التي تجاوزت تاريخ الاستحقاق وما زالت غير مسددة.", list_route("Sales Invoice", overdue_invoice_filters())),
		card("إجمالي غير محصل", format_currency(sum_field("Sales Invoice", overdue_or_open_invoice_filters(), "outstanding_amount")), "إجمالي الرصيد القائم في الفواتير غير المحصلة.", list_route("Sales Invoice", overdue_or_open_invoice_filters()), numeric=False),
	]

	if frappe.has_permission("Legal Service Entry", "read"):
		cards.append(
			card("خدمات غير مفوترة", count_docs("Legal Service Entry", {"billable": 1, "invoiced": 0}), "خدمات قانونية جاهزة للفوترة ولم تُربط بعد بمبيعات.", list_route("Legal Service Entry", {"billable": 1, "invoiced": 0}))
		)
	else:
		fallbacks.append("بطاقة الخدمات غير المفوترة غير معروضة لعدم توفر صلاحية قراءة Legal Service Entry.")

	cards.append(card("تنبيهات مالية", count_recent_notifications(user, event_type="فاتورة متأخرة"), "تنبيهات حديثة مرتبطة بالفواتير والتحصيل.", list_route("Case Notification Log", {"recipient_user": user, "event_type": "فاتورة متأخرة"})))

	return {
		"dashboard_key": "finance",
		"title": "لوحة المحاسب ومسؤول الفوترة",
		"subtitle": "متابعة الاستحقاقات والتحصيل والخدمات الجاهزة للفوترة.",
		"cards": cards,
		"tables": [
			table("أقدم الفواتير المتأخرة", ["العميل", "الاستحقاق", "المتبقي"], get_overdue_invoice_rows(limit=5)),
			table("الخدمات غير المفوترة", ["الملف", "التاريخ", "القيمة"], get_uninvoiced_service_rows(limit=5)),
			table("آخر التنبيهات المالية", ["المرحلة", "الوقت"], get_recent_notification_rows(user=user, limit=5, event_type="فاتورة متأخرة")),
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
		"hearing_status": ["in", ["مجدولة", "مؤجلة", "بانتظار التأكيد"]],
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
			"hearing_status": ["in", ["مجدولة", "مؤجلة", "بانتظار التأكيد"]],
			"preparation_status": ["!=", "مكتمل"],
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
		filters={"status": ["not in", ["Completed", "Cancelled"]], "priority": ["in", ["عاجل", "حرج"]]},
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
		filters={"event_stage": "تصعيد"},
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
		action("فتح ملف جديد", ["Form", "Matter", "new-matter-1"]),
		action("إضافة جلسة", ["Form", "Hearing", "new-hearing-1"]),
		action("إضافة خدمة قانونية", ["Form", "Legal Service Entry", "new-legal-service-entry-1"]),
		action("رفع مستند", ["Form", "Legal Document", "new-legal-document-1"]),
	]


def partner_actions():
	return [
		action("عرض الملفات الحرجة", ["List", "Matter", "List"], {"priority": ["in", ["عاجل", "حرج"]]}),
		action("عرض التصعيدات", ["List", "Case Notification Log", "List"], {"event_stage": "تصعيد"}),
		action("عرض الجلسات", ["List", "Hearing", "List"]),
	]


def secretary_actions():
	return [
		action("إضافة جلسة", ["Form", "Hearing", "new-hearing-1"]),
		action("عرض الجلسات", ["List", "Hearing", "List"]),
		action("عرض الإشعارات", ["List", "Case Notification Log", "List"]),
	]


def finance_actions():
	return [
		action("عرض الفواتير", ["List", "Sales Invoice", "List"]),
		action("تسجيل دفعة", ["Form", "Payment Entry", "new-payment-entry-1"]),
		action("عرض الخدمات", ["List", "Legal Service Entry", "List"]),
	]


def action(label, route, route_options=None):
	return {"label": label, "route": route, "route_options": route_options or {}}
