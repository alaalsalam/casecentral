# Copyright (c) 2026, CaseCentral Contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import today


class FeeAgreement(Document):
	def validate(self):
		self.set_agreement_defaults()
		self.validate_context()
		self.sync_title()

	def set_agreement_defaults(self):
		if self.matter:
			matter_details = frappe.db.get_value(
				"Matter",
				self.matter,
				["customer", "customer_name", "company", "responsible_lawyer"],
				as_dict=True,
			)
			if matter_details:
				if not self.customer:
					self.customer = matter_details.customer
				if not self.customer_name:
					self.customer_name = matter_details.customer_name
				if not self.company:
					self.company = matter_details.company
				if not self.responsible_lawyer:
					self.responsible_lawyer = matter_details.responsible_lawyer
				if not self.currency and matter_details.company:
					self.currency = frappe.db.get_value("Company", matter_details.company, "default_currency")

		if self.legal_track and not self.matter:
			self.matter = frappe.db.get_value("Legal Track", self.legal_track, "matter")

		if not self.agreement_status:
			self.agreement_status = "Draft"

		if not self.pricing_model:
			self.pricing_model = "Hourly"

		if self.default_billable is None:
			self.default_billable = 1

		if not self.start_date:
			self.start_date = today()

	def validate_context(self):
		if self.legal_track and self.matter:
			track_matter = frappe.db.get_value("Legal Track", self.legal_track, "matter")
			if track_matter and track_matter != self.matter:
				frappe.throw(_("The agreement must be linked to the same matter as the related legal track."))

	def sync_title(self):
		if self.agreement_title:
			return

		context = self.customer_name or self.customer or self.matter or _("Fee Agreement")
		self.agreement_title = _("{0} - {1}").format(self.pricing_model or _("Fees"), context)


def get_active_fee_agreement(matter=None, legal_track=None):
	filters = {"agreement_status": ["in", ["Active", "Draft"]]}
	if legal_track:
		filters["legal_track"] = legal_track
		active_track = frappe.db.get_value("Fee Agreement", filters, "name")
		if active_track:
			return active_track

	if matter:
		filters.pop("legal_track", None)
		filters["matter"] = matter
		return frappe.db.get_value("Fee Agreement", filters, "name")

	return None
