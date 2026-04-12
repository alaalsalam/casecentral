# Copyright (c) 2023, 4C Solutions and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document

from casecentral.case_central.doctype.legal_track.legal_track import get_or_create_default_legal_track


COURT_CASE_ROLE_MAP = {
	"الدعوى الأصلية": "Primary Claim",
	"استئناف": "Appeal",
	"اعتراض": "Objection",
	"نقض": "Cassation",
	"تنفيذ قضائي": "Judicial Enforcement",
	"دعوى فرعية": "Sub Claim",
	"طلب عارض": "Incidental Request",
	"أخرى": "Other",
}
from casecentral.case_central.doctype.hearing.hearing import get_case_next_hearing_date

class Case(Document):
	def validate(self):
		self.set_case_defaults()
		self.validate_case_relationships()
		self.set_next_hearing_date()

	def on_update(self):
		self.set_next_hearing_date(update_db=True)

	def set_case_defaults(self):
		if self.court_case_role in COURT_CASE_ROLE_MAP:
			self.court_case_role = COURT_CASE_ROLE_MAP[self.court_case_role]

		if self.parent_court_case:
			parent_case = frappe.db.get_value(
				"Case",
				self.parent_court_case,
				["matter", "legal_track"],
				as_dict=True,
			)
			if parent_case:
				if not self.matter:
					self.matter = parent_case.matter
				if not self.legal_track:
					self.legal_track = parent_case.legal_track

		if self.legal_track and not self.matter:
			self.matter = frappe.db.get_value("Legal Track", self.legal_track, "matter")

		if self.matter and not self.legal_track:
			self.legal_track = get_or_create_default_legal_track(self.matter)

		if not self.court_case_role:
			self.court_case_role = "Primary Claim"

		if not self.case_title:
			self.case_title = self.build_case_title()

	def validate_case_relationships(self):
		if self.parent_court_case and self.parent_court_case == self.name:
			frappe.throw(_("A court case cannot be linked to itself as a parent case."))

		if self.parent_court_case:
			parent_case = frappe.db.get_value(
				"Case",
				self.parent_court_case,
				["matter", "legal_track"],
				as_dict=True,
			)
			if parent_case and self.matter and parent_case.matter and self.matter != parent_case.matter:
				frappe.throw(_("The court case and parent case must belong to the same matter."))

			if parent_case and self.legal_track and parent_case.legal_track and self.legal_track != parent_case.legal_track:
				frappe.throw(_("The court case must be under the same legal track as the parent case."))

	def set_next_hearing_date(self, update_db=False):
		self.next_hearing_date = get_case_next_hearing_date(self.name, fallback_case_history=True)

		if update_db and self.name and self.next_hearing_date != frappe.db.get_value(self.doctype, self.name, "next_hearing_date"):
			frappe.db.set_value(self.doctype, self.name, "next_hearing_date", self.next_hearing_date)

	def build_case_title(self):
		if self.petitioner and self.respondent:
			return _("{0} vs {1}").format(self.petitioner, self.respondent)

		if self.petitioner:
			return self.petitioner

		if self.respondent:
			return self.respondent

		return _("New Court Case")

@frappe.whitelist()
def get_events(start, end, filters=None):
	"""Returns events for Gantt / Calendar view rendering.

	:param start: Start date-time.
	:param end: End date-time.
	:param filters: Filters (JSON).
	"""
	from frappe.desk.calendar import get_event_conditions

	conditions = get_event_conditions("Case", filters)

	data = frappe.db.sql(
		"""
		select
			name, concat(name, CHAR(13), registration_number) as title, status, next_hearing_date
		from
			`tabCase`
		where status="InProgress"
			and (next_hearing_date between %(start)s and %(end)s)
			{conditions}
		""".format(
			conditions=conditions
		),
		{"start": start, "end": end},
		as_dict=True
	)
	return data
