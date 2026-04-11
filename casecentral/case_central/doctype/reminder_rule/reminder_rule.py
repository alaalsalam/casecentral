# Copyright (c) 2026, CaseCentral Contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document


EVENT_DOCTYPE_MAP = {
	"جلسة قادمة": "Hearing",
	"جلسة قريبة والتحضير غير مكتمل": "Hearing",
	"مهمة متأخرة": "Task",
	"فاتورة متأخرة": "Sales Invoice",
}


class ReminderRule(Document):
	def validate(self):
		self.set_defaults()
		self.validate_offsets()

	def set_defaults(self):
		self.reference_doctype = EVENT_DOCTYPE_MAP.get(self.event_type)

		if self.is_active is None:
			self.is_active = 1

		if not self.trigger_timing:
			self.trigger_timing = "قبل الموعد"

		if self.offset_value is None:
			self.offset_value = 0

		if not self.offset_unit:
			self.offset_unit = "ساعة"

		if not self.cooldown_hours:
			self.cooldown_hours = 24

	def validate_offsets(self):
		if self.offset_value is not None and self.offset_value < 0:
			frappe.throw(_("قيمة الإزاحة يجب أن تكون صفرًا أو رقمًا موجبًا."))

		if self.cooldown_hours is not None and self.cooldown_hours < 0:
			frappe.throw(_("فاصل التكرار يجب أن يكون صفرًا أو رقمًا موجبًا."))

		if self.escalation_after_hours is not None and self.escalation_after_hours < 0:
			frappe.throw(_("قيمة التصعيد يجب أن تكون صفرًا أو رقمًا موجبًا."))
