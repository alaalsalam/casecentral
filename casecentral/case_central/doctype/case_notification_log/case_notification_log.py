# Copyright (c) 2026, CaseCentral Contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import now_datetime


class CaseNotificationLog(Document):
	def validate(self):
		self.set_defaults()

	def set_defaults(self):
		if not self.triggered_on:
			self.triggered_on = now_datetime()

		if not self.event_stage:
			self.event_stage = "Primary"

		if not self.status:
			self.status = "Created"

		if not self.log_title:
			self.log_title = _("{0} - {1}").format(self.event_type or _("Notification"), self.reference_name or "")
