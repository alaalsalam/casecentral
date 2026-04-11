import frappe


DEFAULT_RULES = [
	{
		"rule_title": "تذكير جلسة قبل 72 ساعة",
		"description": "يرسل تنبيهًا مبكرًا للجلسات القادمة إلى المحامي المسؤول والسكرتير القضائي.",
		"event_type": "جلسة قادمة",
		"trigger_timing": "قبل الموعد",
		"offset_value": 72,
		"offset_unit": "ساعة",
		"recipient_policy": "المحامي المسؤول + السكرتير القضائي",
		"send_in_app": 1,
		"email_ready": 1,
		"cooldown_hours": 24,
		"is_system_rule": 1,
	},
	{
		"rule_title": "تصعيد جلسة قريبة غير مكتملة التحضير",
		"description": "يراقب الجلسات القريبة التي لم يكتمل تحضيرها ويصعدها للشريك المهني.",
		"event_type": "جلسة قريبة والتحضير غير مكتمل",
		"trigger_timing": "قبل الموعد",
		"offset_value": 24,
		"offset_unit": "ساعة",
		"recipient_policy": "المحامي المسؤول",
		"send_in_app": 1,
		"email_ready": 1,
		"cooldown_hours": 12,
		"escalation_after_hours": 0,
		"escalate_to_role": "الشريك المهني",
		"is_system_rule": 1,
	},
	{
		"rule_title": "تنبيه مهمة متأخرة بعد 48 ساعة",
		"description": "ينبه مالك المهمة عند استمرار التأخير لتقليل تراكم العمل.",
		"event_type": "مهمة متأخرة",
		"trigger_timing": "بعد الموعد",
		"offset_value": 48,
		"offset_unit": "ساعة",
		"recipient_policy": "مالك السجل",
		"send_in_app": 1,
		"email_ready": 0,
		"cooldown_hours": 24,
		"is_system_rule": 1,
	},
	{
		"rule_title": "تنبيه فاتورة متأخرة بعد 7 أيام",
		"description": "ينبه مسؤول الفوترة أو المحاسب بالفواتير المتأخرة مع جاهزية بريد لاحقة.",
		"event_type": "فاتورة متأخرة",
		"trigger_timing": "بعد الموعد",
		"offset_value": 7,
		"offset_unit": "يوم",
		"recipient_policy": "مسؤول الفوترة / المحاسب",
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
