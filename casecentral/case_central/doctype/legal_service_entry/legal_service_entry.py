# Copyright (c) 2023, 4C Solutions and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import flt, today

from casecentral.case_central.doctype.fee_agreement.fee_agreement import get_active_fee_agreement


class LegalServiceEntry(Document):
	def validate(self):
		self.set_service_context()
		self.set_pricing_defaults()
		self.sync_invoice_state()

	def set_service_context(self):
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

		if self.fee_agreement:
			agreement_details = frappe.db.get_value(
				"Fee Agreement",
				self.fee_agreement,
				["matter", "legal_track", "pricing_model", "default_billable"],
				as_dict=True,
			)
			if agreement_details:
				if not self.matter:
					self.matter = agreement_details.matter
				if not self.legal_track:
					self.legal_track = agreement_details.legal_track
				if not self.billing_model:
					self.billing_model = agreement_details.pricing_model
				if self.billable is None:
					self.billable = agreement_details.default_billable

		if not self.fee_agreement:
			self.fee_agreement = get_active_fee_agreement(self.matter, self.legal_track)

		if not self.posting_date:
			self.posting_date = today()

	def set_pricing_defaults(self):
		service_details = (
			frappe.db.get_value(
				"Legal Service",
				self.legal_service,
				["billing_model", "default_billable", "rate", "item", "item_code"],
				as_dict=True,
			)
			if self.legal_service
			else None
		)

		if service_details:
			if not self.billing_model:
				self.billing_model = service_details.billing_model
			if self.billable is None:
				self.billable = service_details.default_billable
			if not self.rate:
				self.rate = self.get_contextual_rate(service_details.rate)
			if not self.item_code:
				self.item_code = service_details.item or service_details.item_code

		if self.billable is None:
			self.billable = 1

		if not self.billing_model:
			self.billing_model = "Hourly"

		if not self.qty:
			self.qty = 1

		if not self.rate:
			self.rate = self.get_contextual_rate(0)

		self.amount = flt(self.qty) * flt(self.rate) if self.billable else 0

	def get_contextual_rate(self, fallback_rate=0):
		rate = get_fee_agreement_rate(self.fee_agreement, self.legal_service)
		return flt(rate if rate is not None else fallback_rate)

	def sync_invoice_state(self):
		invoice_details = get_linked_invoice_details(self.name)
		if not invoice_details:
			self.invoiced = 0
			self.linked_sales_invoice = None
			self.invoice_status = "Not Invoiced"
			self.payment_status = "Not Collected"
			return

		self.linked_sales_invoice = invoice_details.parent
		self.invoice_status = map_invoice_status(invoice_details.status, invoice_details.docstatus)
		self.payment_status = map_payment_status(
			invoice_details.status,
			invoice_details.outstanding_amount,
			invoice_details.grand_total,
		)
		self.invoiced = 1 if invoice_details.docstatus == 1 and invoice_details.status != "Cancelled" else 0


def get_fee_agreement_rate(fee_agreement, legal_service):
	if not fee_agreement or not legal_service:
		return None

	return frappe.db.get_value(
		"Legal Service Rate",
		{"parenttype": "Fee Agreement", "parent": fee_agreement, "legal_service": legal_service},
		"rate",
	)


def get_linked_invoice_details(entry_name):
	if not entry_name:
		return None

	invoice_rows = frappe.db.sql(
		"""
		select
			sii.parent,
			si.status,
			si.docstatus,
			si.outstanding_amount,
			si.grand_total
		from `tabSales Invoice Item` sii
		inner join `tabSales Invoice` si on si.name = sii.parent
		where
			sii.reference_doctype = 'Legal Service Entry'
			and sii.reference_name = %s
		order by si.modified desc
		limit 1
		""",
		entry_name,
		as_dict=True,
	)
	return invoice_rows[0] if invoice_rows else None


def map_invoice_status(status, docstatus):
	if docstatus == 2 or status == "Cancelled":
		return "Cancelled"
	if docstatus == 1:
		return "Issued"
	return "Draft"


def map_payment_status(status, outstanding_amount, grand_total):
	if status == "Paid" or flt(outstanding_amount) <= 0:
		return "Collected in Full"
	if flt(outstanding_amount) < flt(grand_total):
		return "Partially Collected"
	if status == "Overdue":
		return "Collection Due"
	return "Not Collected"


def sync_legal_service_entry_invoice_state(entry_name):
	if not frappe.db.exists("Legal Service Entry", entry_name):
		return

	entry = frappe.get_doc("Legal Service Entry", entry_name)
	entry.sync_invoice_state()
	entry.db_update()
