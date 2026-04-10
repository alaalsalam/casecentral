# Copyright (c) 2023, 4C Solutions and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document

from casecentral.case_central.doctype.legal_track.legal_track import get_or_create_default_legal_track

class Case(Document):
	def validate(self):
		self.set_case_defaults()
		self.validate_case_relationships()
		self.set_next_hearing_date()

	def on_update(self):
		self.set_next_hearing_date(update_db=True)

	def set_case_defaults(self):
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
			self.court_case_role = "الدعوى الأصلية"

		if not self.case_title:
			self.case_title = self.build_case_title()

	def validate_case_relationships(self):
		if self.parent_court_case and self.parent_court_case == self.name:
			frappe.throw(_("لا يمكن ربط القضية القضائية بنفسها كقضية أصل."))

		if self.parent_court_case:
			parent_case = frappe.db.get_value(
				"Case",
				self.parent_court_case,
				["matter", "legal_track"],
				as_dict=True,
			)
			if parent_case and self.matter and parent_case.matter and self.matter != parent_case.matter:
				frappe.throw(_("يجب أن ترتبط القضية القضائية والقضية الأصل بنفس الملف القانوني."))

			if parent_case and self.legal_track and parent_case.legal_track and self.legal_track != parent_case.legal_track:
				frappe.throw(_("يجب أن تكون القضية القضائية ضمن نفس المسار القانوني للقضية الأصل."))

	def set_next_hearing_date(self, update_db=False):
		hearing_dates = [row.hearing_date for row in self.case_history if row.hearing_date]
		next_hearing_date = max(hearing_dates) if hearing_dates else None
		self.next_hearing_date = next_hearing_date

		if update_db and self.name and self.next_hearing_date != frappe.db.get_value(self.doctype, self.name, "next_hearing_date"):
			frappe.db.set_value(self.doctype, self.name, "next_hearing_date", self.next_hearing_date)

	def build_case_title(self):
		if self.petitioner and self.respondent:
			return _("{0} ضد {1}").format(self.petitioner, self.respondent)

		if self.petitioner:
			return self.petitioner

		if self.respondent:
			return self.respondent

		return _("قضية قضائية جديدة")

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
