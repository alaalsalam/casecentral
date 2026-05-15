import json

import frappe


INTERNAL_ROLES = [
	"System Manager",
	"الشريك الإداري",
	"الشريك المهني",
	"مدير المكتب",
	"المحامي",
	"المحامي المتدرب",
	"السكرتير القضائي",
	"مسؤول الفوترة",
	"المحاسب",
	"مدير الجودة",
	"المسؤول التقني",
]

MANAGEMENT_ROLES = [
	"System Manager",
	"الشريك الإداري",
	"الشريك المهني",
	"مدير المكتب",
]

FINANCE_ROLES = [
	"System Manager",
	"مسؤول الفوترة",
	"المحاسب",
	"Accounts Manager",
	"Accounts User",
]

PORTAL_ROLES = [
	"System Manager",
	"الشريك الإداري",
	"الشريك المهني",
	"مدير المكتب",
	"المحامي",
	"المحامي المتدرب",
	"مسؤول الفوترة",
	"المحاسب",
	"مدير الجودة",
	"المسؤول التقني",
]


def _content(blocks):
	return json.dumps(blocks, ensure_ascii=False)


def get_workspace_upgrade_specs():
	return {
		"Legal Operations": {
			"module": "Case Central",
			"icon": "briefcase",
			"sequence_id": 1,
			"public": 1,
			"is_hidden": 0,
			"label": "Legal Operations",
			"title": "Legal Operations",
			"roles": INTERNAL_ROLES,
			"shortcuts": [
				{"label": "Matter", "link_to": "Matter", "type": "DocType", "doc_view": "List", "color": "Green", "stats_filter": "[]"},
				{"label": "Hearing", "link_to": "Hearing", "type": "DocType", "doc_view": "List", "color": "Orange", "stats_filter": "[]"},
				{"label": "Task", "link_to": "Task", "type": "DocType", "doc_view": "List", "color": "Blue", "stats_filter": "[]"},
				{"label": "Legal Document", "link_to": "Legal Document", "type": "DocType", "doc_view": "List", "color": "Purple", "stats_filter": "[]"},
				{"label": "Operations Dashboards", "link_to": "legal-operations-dashboard", "type": "Page", "color": "Dark Grey"},
			],
			"links": [
				{"type": "Card Break", "label": "Core Legal Records", "hidden": 0, "is_query_report": 0, "onboard": 0, "link_count": 5},
				{"type": "Link", "label": "Matter", "link_type": "DocType", "link_to": "Matter", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Link", "label": "Legal Track", "link_type": "DocType", "link_to": "Legal Track", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Link", "label": "Court Case", "link_type": "DocType", "link_to": "Case", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Link", "label": "Hearing", "link_type": "DocType", "link_to": "Hearing", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Link", "label": "Legal Document", "link_type": "DocType", "link_to": "Legal Document", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Card Break", "label": "Follow-up & Alerts", "hidden": 0, "is_query_report": 0, "onboard": 0, "link_count": 4},
				{"type": "Link", "label": "Procedural Event", "link_type": "DocType", "link_to": "Procedural Event", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Link", "label": "Task", "link_type": "DocType", "link_to": "Task", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Link", "label": "Reminder Rule", "link_type": "DocType", "link_to": "Reminder Rule", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Link", "label": "Notification Log", "link_type": "DocType", "link_to": "Case Notification Log", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Card Break", "label": "Publishing & Finance", "hidden": 0, "is_query_report": 0, "onboard": 0, "link_count": 4},
				{"type": "Link", "label": "Portal Share", "link_type": "DocType", "link_to": "Portal Share", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Link", "label": "Fee Agreement", "link_type": "DocType", "link_to": "Fee Agreement", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Link", "label": "Legal Service Entry", "link_type": "DocType", "link_to": "Legal Service Entry", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Link", "label": "Sales Invoice", "link_type": "DocType", "link_to": "Sales Invoice", "hidden": 0, "is_query_report": 0, "onboard": 0},
			],
			"content": _content(
				[
					{"id": "header-legal-operations", "type": "header", "data": {"text": '<span class="h4">Legal Operations</span>', "col": 12}},
					{
						"id": "para-legal-operations",
						"type": "paragraph",
						"data": {
							"text": "Start from the matter, then move into track, court case, hearing, and follow-up queues.",
							"col": 12,
						},
					},
					{"id": "shortcut-1", "type": "shortcut", "data": {"shortcut_name": "Matter", "col": 3}},
					{"id": "shortcut-2", "type": "shortcut", "data": {"shortcut_name": "Hearing", "col": 3}},
					{"id": "shortcut-3", "type": "shortcut", "data": {"shortcut_name": "Task", "col": 3}},
					{"id": "shortcut-4", "type": "shortcut", "data": {"shortcut_name": "Legal Document", "col": 3}},
					{"id": "shortcut-5", "type": "shortcut", "data": {"shortcut_name": "Operations Dashboards", "col": 3}},
					{"id": "spacer-legal-operations", "type": "spacer", "data": {"col": 12}},
					{"id": "card-1", "type": "card", "data": {"card_name": "Core Legal Records", "col": 4}},
					{"id": "card-2", "type": "card", "data": {"card_name": "Follow-up & Alerts", "col": 4}},
					{"id": "card-3", "type": "card", "data": {"card_name": "Publishing & Finance", "col": 4}},
				]
			),
		},
		"Management Workspace": {
			"module": "Case Central",
			"icon": "organization",
			"sequence_id": 2,
			"public": 1,
			"is_hidden": 0,
			"label": "Management & Follow-up",
			"title": "Management & Follow-up",
			"roles": MANAGEMENT_ROLES,
			"shortcuts": [
				{"label": "Operations Dashboards", "link_to": "legal-operations-dashboard", "type": "Page", "color": "Dark Grey"},
				{"label": "Matter", "link_to": "Matter", "type": "DocType", "doc_view": "List", "color": "Green", "stats_filter": "[]"},
				{"label": "Notification Log", "link_to": "Case Notification Log", "type": "DocType", "doc_view": "List", "color": "Red", "stats_filter": "[]"},
				{"label": "Sales Invoice", "link_to": "Sales Invoice", "type": "DocType", "doc_view": "List", "color": "Orange", "stats_filter": "[]"},
				{"label": "Hearing", "link_to": "Hearing", "type": "DocType", "doc_view": "List", "color": "Blue", "stats_filter": "[]"},
			],
			"links": [
				{"type": "Card Break", "label": "Oversight", "hidden": 0, "is_query_report": 0, "onboard": 0, "link_count": 4},
				{"type": "Link", "label": "Operations Dashboards", "link_type": "Page", "link_to": "legal-operations-dashboard", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Link", "label": "Matter", "link_type": "DocType", "link_to": "Matter", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Link", "label": "Hearing", "link_type": "DocType", "link_to": "Hearing", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Link", "label": "Legal Document", "link_type": "DocType", "link_to": "Legal Document", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Card Break", "label": "Critical Follow-up", "hidden": 0, "is_query_report": 0, "onboard": 0, "link_count": 3},
				{"type": "Link", "label": "Notification Log", "link_type": "DocType", "link_to": "Case Notification Log", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Link", "label": "Procedural Event", "link_type": "DocType", "link_to": "Procedural Event", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Link", "label": "Task", "link_type": "DocType", "link_to": "Task", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Card Break", "label": "Finance Snapshot", "hidden": 0, "is_query_report": 0, "onboard": 0, "link_count": 4},
				{"type": "Link", "label": "Fee Agreement", "link_type": "DocType", "link_to": "Fee Agreement", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Link", "label": "Legal Service Entry", "link_type": "DocType", "link_to": "Legal Service Entry", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Link", "label": "Sales Invoice", "link_type": "DocType", "link_to": "Sales Invoice", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Link", "label": "Payment Entry", "link_type": "DocType", "link_to": "Payment Entry", "hidden": 0, "is_query_report": 0, "onboard": 0},
			],
			"content": _content(
				[
					{"id": "header-management", "type": "header", "data": {"text": '<span class="h4">Management &amp; Follow-up</span>', "col": 12}},
					{
						"id": "para-management",
						"type": "paragraph",
						"data": {
							"text": "Use this space to review critical matters, escalations, hearings, and finance signals before daily decisions.",
							"col": 12,
						},
					},
					{"id": "shortcut-1", "type": "shortcut", "data": {"shortcut_name": "Operations Dashboards", "col": 3}},
					{"id": "shortcut-2", "type": "shortcut", "data": {"shortcut_name": "Matter", "col": 3}},
					{"id": "shortcut-3", "type": "shortcut", "data": {"shortcut_name": "Notification Log", "col": 3}},
					{"id": "shortcut-4", "type": "shortcut", "data": {"shortcut_name": "Sales Invoice", "col": 3}},
					{"id": "shortcut-5", "type": "shortcut", "data": {"shortcut_name": "Hearing", "col": 3}},
					{"id": "spacer-management", "type": "spacer", "data": {"col": 12}},
					{"id": "card-1", "type": "card", "data": {"card_name": "Oversight", "col": 4}},
					{"id": "card-2", "type": "card", "data": {"card_name": "Critical Follow-up", "col": 4}},
					{"id": "card-3", "type": "card", "data": {"card_name": "Finance Snapshot", "col": 4}},
				]
			),
		},
		"Billing Workspace": {
			"module": "Case Central",
			"icon": "money-coins",
			"sequence_id": 3,
			"public": 1,
			"is_hidden": 0,
			"label": "Billing & Finance",
			"title": "Billing & Finance",
			"roles": FINANCE_ROLES,
			"shortcuts": [
				{"label": "Fee Agreement", "link_to": "Fee Agreement", "type": "DocType", "doc_view": "List", "color": "Blue", "stats_filter": "[]"},
				{"label": "Legal Service Entry", "link_to": "Legal Service Entry", "type": "DocType", "doc_view": "List", "color": "Orange", "stats_filter": "[]"},
				{"label": "Sales Invoice", "link_to": "Sales Invoice", "type": "DocType", "doc_view": "List", "color": "Red", "stats_filter": "[]"},
				{"label": "Payment Entry", "link_to": "Payment Entry", "type": "DocType", "doc_view": "List", "color": "Green", "stats_filter": "[]"},
				{"label": "Operations Dashboards", "link_to": "legal-operations-dashboard", "type": "Page", "color": "Dark Grey"},
			],
			"links": [
				{"type": "Card Break", "label": "Fee Planning", "hidden": 0, "is_query_report": 0, "onboard": 0, "link_count": 3},
				{"type": "Link", "label": "Fee Agreement", "link_type": "DocType", "link_to": "Fee Agreement", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Link", "label": "Legal Service Entry", "link_type": "DocType", "link_to": "Legal Service Entry", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Link", "label": "Matter", "link_type": "DocType", "link_to": "Matter", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Card Break", "label": "Billing Operations", "hidden": 0, "is_query_report": 0, "onboard": 0, "link_count": 3},
				{"type": "Link", "label": "Sales Invoice", "link_type": "DocType", "link_to": "Sales Invoice", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Link", "label": "Payment Entry", "link_type": "DocType", "link_to": "Payment Entry", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Link", "label": "Notification Log", "link_type": "DocType", "link_to": "Case Notification Log", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Card Break", "label": "Collection Monitoring", "hidden": 0, "is_query_report": 0, "onboard": 0, "link_count": 2},
				{"type": "Link", "label": "Operations Dashboards", "link_type": "Page", "link_to": "legal-operations-dashboard", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Link", "label": "Portal Notification Log", "link_type": "DocType", "link_to": "Portal Notification Log", "hidden": 0, "is_query_report": 0, "onboard": 0},
			],
			"content": _content(
				[
					{"id": "header-billing", "type": "header", "data": {"text": '<span class="h4">Billing &amp; Finance</span>', "col": 12}},
					{
						"id": "para-billing",
						"type": "paragraph",
						"data": {
							"text": "Move from fee agreement to service entry, invoice, payment, and collection follow-up in one place.",
							"col": 12,
						},
					},
					{"id": "shortcut-1", "type": "shortcut", "data": {"shortcut_name": "Fee Agreement", "col": 3}},
					{"id": "shortcut-2", "type": "shortcut", "data": {"shortcut_name": "Legal Service Entry", "col": 3}},
					{"id": "shortcut-3", "type": "shortcut", "data": {"shortcut_name": "Sales Invoice", "col": 3}},
					{"id": "shortcut-4", "type": "shortcut", "data": {"shortcut_name": "Payment Entry", "col": 3}},
					{"id": "shortcut-5", "type": "shortcut", "data": {"shortcut_name": "Operations Dashboards", "col": 3}},
					{"id": "spacer-billing", "type": "spacer", "data": {"col": 12}},
					{"id": "card-1", "type": "card", "data": {"card_name": "Fee Planning", "col": 4}},
					{"id": "card-2", "type": "card", "data": {"card_name": "Billing Operations", "col": 4}},
					{"id": "card-3", "type": "card", "data": {"card_name": "Collection Monitoring", "col": 4}},
				]
			),
		},
		"Legal Documents": {
			"module": "Legal Documents",
			"icon": "file",
			"sequence_id": 4,
			"public": 1,
			"is_hidden": 0,
			"label": "Legal Document Registry",
			"title": "Legal Document Registry",
			"roles": INTERNAL_ROLES,
			"shortcuts": [
				{"label": "Legal Document", "link_to": "Legal Document", "type": "DocType", "doc_view": "List", "color": "Purple", "stats_filter": "[]"},
				{"label": "Legal Notice", "link_to": "Legal Notice", "type": "DocType", "doc_view": "List", "color": "Blue", "stats_filter": "[]"},
				{"label": "Postal Order", "link_to": "Postal Order", "type": "DocType", "doc_view": "List", "color": "Orange", "stats_filter": "[]"},
				{"label": "Document Outward", "link_to": "Document Outward", "type": "DocType", "doc_view": "List", "color": "Green", "stats_filter": "[]"},
				{"label": "Portal Share", "link_to": "Portal Share", "type": "DocType", "doc_view": "List", "color": "Dark Grey", "stats_filter": "[]"},
			],
			"links": [
				{"type": "Card Break", "label": "Registry Operations", "hidden": 0, "is_query_report": 0, "onboard": 0, "link_count": 4},
				{"type": "Link", "label": "Legal Document", "link_type": "DocType", "link_to": "Legal Document", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Link", "label": "Legal Notice", "link_type": "DocType", "link_to": "Legal Notice", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Link", "label": "Portal Share", "link_type": "DocType", "link_to": "Portal Share", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Link", "label": "Document Category", "link_type": "DocType", "link_to": "Document Category", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Card Break", "label": "Inbound & Outbound", "hidden": 0, "is_query_report": 0, "onboard": 0, "link_count": 2},
				{"type": "Link", "label": "Postal Order", "link_type": "DocType", "link_to": "Postal Order", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Link", "label": "Document Outward", "link_type": "DocType", "link_to": "Document Outward", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Card Break", "label": "Publication & Templates", "hidden": 0, "is_query_report": 0, "onboard": 0, "link_count": 2},
				{"type": "Link", "label": "Portal Notification Log", "link_type": "DocType", "link_to": "Portal Notification Log", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Link", "label": "Legal Templates", "link_type": "DocType", "link_to": "Legal Templates", "hidden": 0, "is_query_report": 0, "onboard": 0},
			],
			"content": _content(
				[
					{"id": "header-legal-documents", "type": "header", "data": {"text": '<span class="h4">Legal Document Registry</span>', "col": 12}},
					{
						"id": "para-legal-documents",
						"type": "paragraph",
						"data": {
							"text": "Manage registry records, publication control, and document movement without leaving the legal context.",
							"col": 12,
						},
					},
					{"id": "shortcut-1", "type": "shortcut", "data": {"shortcut_name": "Legal Document", "col": 3}},
					{"id": "shortcut-2", "type": "shortcut", "data": {"shortcut_name": "Legal Notice", "col": 3}},
					{"id": "shortcut-3", "type": "shortcut", "data": {"shortcut_name": "Postal Order", "col": 3}},
					{"id": "shortcut-4", "type": "shortcut", "data": {"shortcut_name": "Document Outward", "col": 3}},
					{"id": "shortcut-5", "type": "shortcut", "data": {"shortcut_name": "Portal Share", "col": 3}},
					{"id": "spacer-legal-documents", "type": "spacer", "data": {"col": 12}},
					{"id": "card-1", "type": "card", "data": {"card_name": "Registry Operations", "col": 4}},
					{"id": "card-2", "type": "card", "data": {"card_name": "Inbound & Outbound", "col": 4}},
					{"id": "card-3", "type": "card", "data": {"card_name": "Publication & Templates", "col": 4}},
				]
			),
		},
		"Portal Workspace": {
			"module": "Case Central",
			"icon": "share",
			"sequence_id": 5,
			"public": 1,
			"is_hidden": 0,
			"label": "Portal & Publishing",
			"title": "Portal & Publishing",
			"roles": PORTAL_ROLES,
			"shortcuts": [
				{"label": "Portal Share", "link_to": "Portal Share", "type": "DocType", "doc_view": "List", "color": "Blue", "stats_filter": "[]"},
				{"label": "Portal Notification Log", "link_to": "Portal Notification Log", "type": "DocType", "doc_view": "List", "color": "Green", "stats_filter": "[]"},
				{"label": "Matter", "link_to": "Matter", "type": "DocType", "doc_view": "List", "color": "Orange", "stats_filter": "[]"},
				{"label": "Legal Document", "link_to": "Legal Document", "type": "DocType", "doc_view": "List", "color": "Purple", "stats_filter": "[]"},
				{"label": "Sales Invoice", "link_to": "Sales Invoice", "type": "DocType", "doc_view": "List", "color": "Red", "stats_filter": "[]"},
			],
			"links": [
				{"type": "Card Break", "label": "Publishing Control", "hidden": 0, "is_query_report": 0, "onboard": 0, "link_count": 3},
				{"type": "Link", "label": "Portal Share", "link_type": "DocType", "link_to": "Portal Share", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Link", "label": "Portal Notification Log", "link_type": "DocType", "link_to": "Portal Notification Log", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Link", "label": "Operations Dashboards", "link_type": "Page", "link_to": "legal-operations-dashboard", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Card Break", "label": "Client-ready Records", "hidden": 0, "is_query_report": 0, "onboard": 0, "link_count": 4},
				{"type": "Link", "label": "Matter", "link_type": "DocType", "link_to": "Matter", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Link", "label": "Legal Document", "link_type": "DocType", "link_to": "Legal Document", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Link", "label": "Sales Invoice", "link_type": "DocType", "link_to": "Sales Invoice", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Link", "label": "Fee Agreement", "link_type": "DocType", "link_to": "Fee Agreement", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Card Break", "label": "Reference & Access", "hidden": 0, "is_query_report": 0, "onboard": 0, "link_count": 2},
				{"type": "Link", "label": "Customer", "link_type": "DocType", "link_to": "Customer", "hidden": 0, "is_query_report": 0, "onboard": 0},
				{"type": "Link", "label": "Contact", "link_type": "DocType", "link_to": "Contact", "hidden": 0, "is_query_report": 0, "onboard": 0},
			],
			"content": _content(
				[
					{"id": "header-portal", "type": "header", "data": {"text": '<span class="h4">Portal &amp; Publishing</span>', "col": 12}},
					{
						"id": "para-portal",
						"type": "paragraph",
						"data": {
							"text": "Control what is published to clients, monitor portal notifications, and review client-facing records safely.",
							"col": 12,
						},
					},
					{"id": "shortcut-1", "type": "shortcut", "data": {"shortcut_name": "Portal Share", "col": 3}},
					{"id": "shortcut-2", "type": "shortcut", "data": {"shortcut_name": "Portal Notification Log", "col": 3}},
					{"id": "shortcut-3", "type": "shortcut", "data": {"shortcut_name": "Matter", "col": 3}},
					{"id": "shortcut-4", "type": "shortcut", "data": {"shortcut_name": "Legal Document", "col": 3}},
					{"id": "shortcut-5", "type": "shortcut", "data": {"shortcut_name": "Sales Invoice", "col": 3}},
					{"id": "spacer-portal", "type": "spacer", "data": {"col": 12}},
					{"id": "card-1", "type": "card", "data": {"card_name": "Publishing Control", "col": 4}},
					{"id": "card-2", "type": "card", "data": {"card_name": "Client-ready Records", "col": 4}},
					{"id": "card-3", "type": "card", "data": {"card_name": "Reference & Access", "col": 4}},
				]
			),
		},
	}


def _set_children(doc, fieldname, rows):
	doc.set(fieldname, [])
	for row in rows:
		doc.append(fieldname, row)


def apply_workspace_experience_upgrade():
	for name in ["Case Central", "Lawyer Workspace", "Court Secretary Workspace"]:
		if frappe.db.exists("Workspace", name):
			doc = frappe.get_doc("Workspace", name)
			doc.is_hidden = 1
			doc.save(ignore_permissions=True)

	for name, spec in get_workspace_upgrade_specs().items():
		if frappe.db.exists("Workspace", name):
			doc = frappe.get_doc("Workspace", name)
		else:
			doc = frappe.new_doc("Workspace")
			doc.title = name

		doc.module = spec["module"]
		doc.title = spec["title"]
		doc.label = spec["label"]
		doc.icon = spec["icon"]
		doc.sequence_id = spec["sequence_id"]
		doc.public = spec["public"]
		doc.is_hidden = spec["is_hidden"]
		doc.parent_page = ""
		doc.for_user = ""
		doc.content = spec["content"]
		_set_children(doc, "links", spec["links"])
		_set_children(doc, "shortcuts", spec["shortcuts"])
		_set_children(doc, "roles", [{"role": role} for role in spec["roles"]])
		doc.set("quick_lists", [])
		doc.set("charts", [])
		doc.set("number_cards", [])
		doc.set("custom_blocks", [])
		doc.save(ignore_permissions=True)

	page = frappe.get_doc("Page", "legal-operations-dashboard")
	page.title = "Operations Dashboards"
	page.save(ignore_permissions=True)
	frappe.db.commit()
	return "ok"
