# Copyright (c) 2026, CaseCentral Contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import today


HEARING_TO_EVENT_STATUS = {
	"Scheduled": "Scheduled",
	"Adjourned": "Adjourned",
	"Held": "Completed",
	"Cancelled": "Cancelled",
	"Pending Confirmation": "Awaiting Next Action",
	"مجدولة": "Scheduled",
	"مؤجلة": "Adjourned",
	"منعقدة": "Completed",
	"ملغاة": "Cancelled",
	"بانتظار التأكيد": "Awaiting Next Action",
}


class ProceduralEvent(Document):
	def validate(self):
		self.set_event_defaults()
		self.validate_case_context()
		self.sync_title()

	def set_event_defaults(self):
		if self.court_case and not self.case:
			self.case = self.court_case

		if self.case:
			case_details = frappe.db.get_value(
				"Case",
				self.case,
				["matter", "legal_track"],
				as_dict=True,
			)
			if case_details:
				if not self.matter:
					self.matter = case_details.matter
				if not self.legal_track:
					self.legal_track = case_details.legal_track

		if self.legal_track and not self.matter:
			self.matter = frappe.db.get_value("Legal Track", self.legal_track, "matter")

		if not self.event_type:
			self.event_type = "Hearing"

		if not self.event_status:
			self.event_status = "Scheduled"

		if not self.event_date:
			self.event_date = today()

	def validate_case_context(self):
		if self.case and self.matter:
			case_matter = frappe.db.get_value("Case", self.case, "matter")
			if case_matter and case_matter != self.matter:
				frappe.throw(_("Procedural event matter must match the linked court case matter."))

		if self.case and self.legal_track:
			case_track = frappe.db.get_value("Case", self.case, "legal_track")
			if case_track and case_track != self.legal_track:
				frappe.throw(_("Procedural event legal track must match the linked court case legal track."))

	def sync_title(self):
		if self.event_title:
			return

		context = self.case or self.matter or _("Legal Event")
		self.event_title = _("{0} - {1}").format(self.event_type or _("Event"), context)


def create_or_update_linked_event(hearing_doc):
	if not hearing_doc:
		return None

	values = {
		"matter": hearing_doc.matter,
		"legal_track": hearing_doc.legal_track,
		"case": hearing_doc.case,
		"court_case": hearing_doc.case,
		"event_type": "Hearing",
		"event_title": hearing_doc.hearing_title,
		"event_date": hearing_doc.hearing_date,
		"event_time": hearing_doc.hearing_time,
		"event_status": HEARING_TO_EVENT_STATUS.get(hearing_doc.hearing_status, "Scheduled"),
		"summary": hearing_doc.hearing_purpose,
		"details": hearing_doc.outcome_details or hearing_doc.hearing_notes,
		"responsible_user": hearing_doc.follow_up_responsible,
		"source_doctype": "Hearing",
		"source_reference": hearing_doc.name,
		"source_type": "Synced From Hearing",
	}

	if hearing_doc.procedural_event:
		event_doc = frappe.get_doc("Procedural Event", hearing_doc.procedural_event)
		event_doc.update(values)
		event_doc.save(ignore_permissions=True)
		return event_doc.name

	event_doc = frappe.get_doc(
		{
			"doctype": "Procedural Event",
			**values,
		}
	)
	event_doc.insert(ignore_permissions=True)
	return event_doc.name


def delete_linked_event(event_name):
	if not event_name or not frappe.db.exists("Procedural Event", event_name):
		return

	frappe.delete_doc("Procedural Event", event_name, ignore_permissions=True)
