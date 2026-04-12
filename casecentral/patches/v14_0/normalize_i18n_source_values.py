import frappe


VALUE_MAPPINGS = {
	("Matter", "priority"): {
		"عادي": "Normal",
		"مهم": "Important",
		"عاجل": "Urgent",
		"حرج": "Critical",
	},
	("Matter", "confidentiality_level"): {
		"عام داخل المكتب": "Internal Office",
		"لفريق الملف فقط": "Matter Team Only",
		"للشركاء فقط": "Partners Only",
		"للمحاسبة فقط": "Finance Only",
		"قابل للمشاركة مع العميل": "Client Shareable",
		"غير قابل للمشاركة مطلقًا": "Strictly Internal",
	},
	("Legal Track", "track_type"): {
		"نزاع قضائي": "Litigation",
		"تنفيذ": "Enforcement",
		"استشارة": "Advisory",
		"عقد": "Contract",
		"تحصيل": "Collection",
		"استئناف": "Appeal",
		"صلح وتسوية": "Settlement",
		"أخرى": "Other",
	},
	("Legal Track", "track_status"): {
		"نشط": "Active",
		"معلق": "On Hold",
		"مغلق": "Closed",
	},
	("Hearing", "hearing_type"): {
		"نظر": "Review",
		"مرافعة": "Pleading",
		"تقديم مذكرة": "Memo Submission",
		"نطق بالحكم": "Judgment Pronouncement",
		"إثبات حضور": "Attendance Confirmation",
		"استجواب": "Examination",
		"تنفيذ": "Enforcement",
		"أخرى": "Other",
	},
	("Hearing", "preparation_status"): {
		"غير مكتمل": "Not Started",
		"قيد التحضير": "In Preparation",
		"مكتمل": "Complete",
	},
	("Hearing", "hearing_status"): {
		"مجدولة": "Scheduled",
		"مؤجلة": "Adjourned",
		"منعقدة": "Held",
		"ملغاة": "Cancelled",
		"بانتظار التأكيد": "Pending Confirmation",
	},
	("Legal Document", "document_status"): {
		"مسودة": "Draft",
		"قيد المراجعة": "Under Review",
		"معتمد": "Approved",
		"مُودع": "Filed",
		"مُرسل": "Sent",
		"مُشارك": "Shared",
		"مؤرشف": "Archived",
	},
	("Legal Document", "confidentiality_level"): {
		"عام داخل المكتب": "Internal Office",
		"لفريق الملف فقط": "Matter Team Only",
		"للشركاء فقط": "Partners Only",
		"قابل للمشاركة مع العميل": "Client Shareable",
		"غير قابل للمشاركة مطلقًا": "Strictly Internal",
	},
	("Reminder Rule", "event_type"): {
		"جلسة قادمة": "Upcoming Hearing",
		"جلسة قريبة والتحضير غير مكتمل": "Upcoming Hearing With Incomplete Preparation",
		"مهمة متأخرة": "Overdue Task",
		"فاتورة متأخرة": "Overdue Invoice",
	},
	("Reminder Rule", "trigger_timing"): {
		"قبل الموعد": "Before Due Time",
		"عند الموعد": "At Due Time",
		"بعد الموعد": "After Due Time",
	},
	("Reminder Rule", "offset_unit"): {
		"ساعة": "Hour",
		"يوم": "Day",
	},
	("Reminder Rule", "recipient_policy"): {
		"المحامي المسؤول": "Responsible Lawyer",
		"المحامي المسؤول + السكرتير القضائي": "Responsible Lawyer + Court Secretary",
		"مالك السجل": "Record Owner",
		"مسؤول الفوترة / المحاسب": "Billing Officer / Accountant",
	},
	("Case Notification Log", "event_stage"): {
		"أساسي": "Primary",
		"تصعيد": "Escalation",
	},
	("Case Notification Log", "channel"): {
		"داخل النظام": "In App",
		"بريد إلكتروني": "Email",
	},
	("Case Notification Log", "status"): {
		"تم الإنشاء": "Created",
		"جاهز للإرسال": "Ready to Send",
		"تم التخطي": "Skipped",
		"فشل": "Failed",
	},
	("Case Notification Log", "event_type"): {
		"جلسة قادمة": "Upcoming Hearing",
		"جلسة قريبة والتحضير غير مكتمل": "Upcoming Hearing With Incomplete Preparation",
		"مهمة متأخرة": "Overdue Task",
		"فاتورة متأخرة": "Overdue Invoice",
	},
	("Portal Share", "publication_status"): {
		"مسودة": "Draft",
		"منشور": "Published",
		"ملغى": "Revoked",
		"منتهي": "Expired",
	},
	("Portal Share", "share_scope"): {
		"ملف": "Matter",
		"مستند": "Document",
		"جلسة": "Hearing",
		"فاتورة": "Invoice",
		"اتفاقية أتعاب": "Fee Agreement",
	},
	("Portal Notification Log", "notification_type"): {
		"نشر عنصر للعميل": "Item Published to Client",
	},
	("Portal Notification Log", "status"): {
		"نشط": "Active",
		"مقروء": "Read",
		"ملغي": "Revoked",
		"منتهي": "Expired",
	},
	("Fee Agreement", "agreement_status"): {
		"مسودة": "Draft",
		"نشطة": "Active",
		"معلقة": "On Hold",
		"منتهية": "Expired",
		"مغلقة": "Closed",
	},
	("Fee Agreement", "pricing_model"): {
		"مبلغ ثابت": "Fixed Fee",
		"بالساعة": "Hourly",
		"دوري": "Periodic",
		"مرحلي": "Stage-Based",
		"نجاح مشروط": "Success Fee",
	},
}


WORKSPACE_RENAMES = {
	"الإدارة والشركاء": "Management Workspace",
	"المحامي": "Lawyer Workspace",
	"السكرتير القضائي": "Court Secretary Workspace",
	"الفوترة والمحاسبة": "Billing Workspace",
}


WORKSPACE_TITLES = {
	"Case Central": "Legal Operations",
	"Legal Documents": "Legal Document Registry",
	"Management Workspace": "Management & Partners",
	"Lawyer Workspace": "Lawyer Workspace",
	"Court Secretary Workspace": "Court Secretary Workspace",
	"Billing Workspace": "Billing Workspace",
}


def execute():
	for (doctype, fieldname), mapping in VALUE_MAPPINGS.items():
		if not frappe.db.exists("DocType", doctype):
			continue
		for old_value, new_value in mapping.items():
			frappe.db.sql(
				f"""update `tab{doctype}`
				set `{fieldname}`=%s
				where `{fieldname}`=%s""",
				(new_value, old_value),
			)

	rename_workspaces()
	update_workspace_titles()
	frappe.db.commit()


def rename_workspaces():
	if not frappe.db.exists("DocType", "Workspace"):
		return

	for old_name, new_name in WORKSPACE_RENAMES.items():
		if not frappe.db.exists("Workspace", old_name):
			continue
		if frappe.db.exists("Workspace", new_name):
			frappe.delete_doc("Workspace", old_name, ignore_permissions=True, force=1)
			continue
		frappe.rename_doc("Workspace", old_name, new_name, force=True, ignore_permissions=True)


def update_workspace_titles():
	if not frappe.db.exists("DocType", "Workspace"):
		return

	for name, title in WORKSPACE_TITLES.items():
		if not frappe.db.exists("Workspace", name):
			continue
		frappe.db.set_value("Workspace", name, "title", title, update_modified=False)
		if name in {"Case Central", "Legal Documents"}:
			frappe.db.set_value("Workspace", name, "label", name, update_modified=False)
		else:
			frappe.db.set_value("Workspace", name, "label", title, update_modified=False)
