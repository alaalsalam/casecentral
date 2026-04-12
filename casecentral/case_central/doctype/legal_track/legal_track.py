# Copyright (c) 2026, CaseCentral Contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import today

DEFAULT_TRACK_TYPE = "Litigation"
DEFAULT_TRACK_STATUS = "Active"


class LegalTrack(Document):
	def validate(self):
		self.set_track_defaults()
		self.validate_parent_track()

	def set_track_defaults(self):
		if not self.track_type:
			self.track_type = DEFAULT_TRACK_TYPE

		if not self.track_status:
			self.track_status = DEFAULT_TRACK_STATUS

		if not self.opened_on:
			self.opened_on = today()

		if self.matter:
			matter_details = frappe.db.get_value(
				"Matter",
				self.matter,
				["customer", "customer_name", "responsible_lawyer", "matter_title"],
				as_dict=True,
			)
			if matter_details:
				if not self.customer:
					self.customer = matter_details.customer
				if not self.customer_name:
					self.customer_name = matter_details.customer_name
				if not self.responsible_lawyer:
					self.responsible_lawyer = matter_details.responsible_lawyer

				if not self.track_title:
					self.track_title = build_default_track_title(
						matter_details.matter_title or self.matter, self.track_type
					)

		if not self.track_title:
			self.track_title = build_default_track_title(self.matter or _("Legal Matter"), self.track_type)

	def validate_parent_track(self):
		if self.parent_legal_track and self.parent_legal_track == self.name:
			frappe.throw(_("A legal track cannot reference itself as parent track."))


def build_default_track_title(matter_title, track_type=None):
	track_type = track_type or DEFAULT_TRACK_TYPE
	return _("{0} - {1}").format(track_type, matter_title)


def get_or_create_default_legal_track(matter_name, track_type=DEFAULT_TRACK_TYPE):
	if not matter_name:
		return None

	existing_track = frappe.db.get_value(
		"Legal Track",
		{"matter": matter_name, "track_type": track_type},
		"name",
	)
	if existing_track:
		return existing_track

	track = frappe.get_doc(
		{
			"doctype": "Legal Track",
			"matter": matter_name,
			"track_type": track_type,
			"track_status": DEFAULT_TRACK_STATUS,
		}
	)
	track.insert(ignore_permissions=True)
	return track.name
