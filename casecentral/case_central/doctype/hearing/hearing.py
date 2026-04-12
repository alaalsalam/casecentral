# Copyright (c) 2026, CaseCentral Contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import today

from casecentral.case_central.doctype.procedural_event.procedural_event import (
	create_or_update_linked_event,
	delete_linked_event,
)
from casecentral.notification_engine import process_document_event


ACTIVE_HEARING_STATUSES = ("Scheduled", "Adjourned", "Pending Confirmation")


class Hearing(Document):
	def validate(self):
		self.set_hearing_defaults()
		self.validate_case_context()
		self.sync_hearing_title()

	def after_insert(self):
		self.sync_procedural_event()
		update_case_next_hearing(self.case)
		process_document_event("Hearing", self.name, event_types=["Upcoming Hearing", "Upcoming Hearing With Incomplete Preparation"])

	def on_update(self):
		self.sync_procedural_event()
		update_case_next_hearing(self.case)
		process_document_event("Hearing", self.name, event_types=["Upcoming Hearing", "Upcoming Hearing With Incomplete Preparation"])

	def on_trash(self):
		procedural_event = self.procedural_event
		if procedural_event:
			delete_linked_event(procedural_event)

	def after_delete(self):
		update_case_next_hearing(self.case)

	def set_hearing_defaults(self):
		if self.case:
			case_details = frappe.db.get_value(
				"Case",
				self.case,
				["matter", "legal_track", "court_number_and_judge"],
				as_dict=True,
			)
			if case_details:
				if not self.matter:
					self.matter = case_details.matter
				if not self.legal_track:
					self.legal_track = case_details.legal_track
				if not self.judge_bench and case_details.court_number_and_judge:
					self.judge_bench = case_details.court_number_and_judge

		if self.legal_track and not self.matter:
			self.matter = frappe.db.get_value("Legal Track", self.legal_track, "matter")

		if not self.hearing_type:
			self.hearing_type = "Review"

		if not self.hearing_status:
			self.hearing_status = "Scheduled"

		if not self.hearing_date:
			self.hearing_date = today()

		if self.next_hearing_date and self.hearing_status == "Scheduled":
			self.hearing_status = "Adjourned"

	def validate_case_context(self):
		if self.case and self.matter:
			case_details = frappe.db.get_value(
				"Case",
				self.case,
				["matter", "legal_track"],
				as_dict=True,
			)
			if case_details and case_details.matter and case_details.matter != self.matter:
				frappe.throw(_("The hearing must be linked to the same matter as the related court case."))
			if case_details and self.legal_track and case_details.legal_track and case_details.legal_track != self.legal_track:
				frappe.throw(_("The hearing must be linked to the same legal track as the related court case."))

	def sync_hearing_title(self):
		if self.hearing_title:
			return

		context = self.case or self.matter or _("Legal Hearing")
		self.hearing_title = _("{0} - {1}").format(self.hearing_type or _("Hearing"), context)

	def sync_procedural_event(self):
		event_name = create_or_update_linked_event(self)
		if event_name and self.procedural_event != event_name:
			self.db_set("procedural_event", event_name, update_modified=False)


def get_case_next_hearing_date(case_name, fallback_case_history=False):
	if not case_name:
		return None

	upcoming_hearings = frappe.get_all(
		"Hearing",
		filters={
			"case": case_name,
			"hearing_status": ["in", ACTIVE_HEARING_STATUSES],
			"hearing_date": [">=", today()],
		},
		fields=["hearing_date"],
		order_by="hearing_date asc",
		limit=1,
	)
	if upcoming_hearings:
		return upcoming_hearings[0].hearing_date

	latest_hearing_with_next = frappe.get_all(
		"Hearing",
		filters={"case": case_name, "next_hearing_date": ["is", "set"]},
		fields=["next_hearing_date", "modified"],
		order_by="modified desc",
		limit=1,
	)
	if latest_hearing_with_next and latest_hearing_with_next[0].next_hearing_date:
		return latest_hearing_with_next[0].next_hearing_date

	if fallback_case_history:
		case_history_dates = frappe.get_all(
			"Case History",
			filters={"parent": case_name, "hearing_date": ["is", "set"]},
			fields=["hearing_date"],
			order_by="hearing_date desc",
			limit=1,
		)
		if case_history_dates:
			return case_history_dates[0].hearing_date

	return None


def get_matter_next_hearing_date(matter_name):
	if not matter_name:
		return None

	upcoming_hearings = frappe.get_all(
		"Hearing",
		filters={
			"matter": matter_name,
			"hearing_status": ["in", ACTIVE_HEARING_STATUSES],
			"hearing_date": [">=", today()],
		},
		fields=["hearing_date"],
		order_by="hearing_date asc",
		limit=1,
	)
	if upcoming_hearings:
		return upcoming_hearings[0].hearing_date

	latest_case = frappe.get_all(
		"Case",
		filters={"matter": matter_name, "next_hearing_date": ["is", "set"]},
		fields=["next_hearing_date"],
		order_by="next_hearing_date asc",
		limit=1,
	)
	return latest_case[0].next_hearing_date if latest_case else None


def update_case_next_hearing(case_name):
	if not case_name or not frappe.db.exists("Case", case_name):
		return

	next_hearing_date = get_case_next_hearing_date(case_name, fallback_case_history=True)
	frappe.db.set_value("Case", case_name, "next_hearing_date", next_hearing_date, update_modified=False)


@frappe.whitelist()
def get_events(start, end, filters=None):
	from frappe.desk.calendar import get_event_conditions

	conditions = get_event_conditions("Hearing", filters)

	data = frappe.db.sql(
		"""
		select
			name,
			hearing_title as title,
			hearing_status as status,
			timestamp(hearing_date, coalesce(hearing_time, '00:00:00')) as start,
			timestamp(coalesce(next_hearing_date, hearing_date), coalesce(hearing_time, '00:00:00')) as end
		from
			`tabHearing`
		where
			hearing_date between %(start)s and %(end)s
			{conditions}
		""".format(conditions=conditions),
		{"start": start, "end": end},
		as_dict=True,
	)

	return data
