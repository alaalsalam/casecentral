# Copyright (c) 2023, 4C Solutions and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from casecentral.legal_documents.doctype.legal_document.legal_document import (
	sync_legal_document_registry,
)

class PostalOrder(Document):
	def after_insert(self):
		self.sync_registry_record()

	def on_update(self):
		self.sync_registry_record()

	def sync_registry_record(self):
		matter = None
		case = None
		if self.legal_document_type == "Legal Notice" and self.legal_document:
			matter = frappe.db.get_value("Legal Notice", self.legal_document, "matter")
		elif self.legal_document_type == "Legal Document" and self.legal_document:
			linked_doc = frappe.db.get_value(
				"Legal Document",
				self.legal_document,
				["matter", "case"],
				as_dict=True,
			)
			if linked_doc:
				matter = linked_doc.matter
				case = linked_doc.case

		registry_name = sync_legal_document_registry(
			source_doctype=self.doctype,
			source_name=self.name,
			document_title=f"Postal Order - {self.name}",
			document_category="Postal Correspondence",
			matter=matter,
			case=case,
			document_status=map_postal_status(self.status),
			document_date=self.date,
			external_reference=self.rk_no or self.ivr_no,
		)
		if registry_name and self.legal_document_registry != registry_name:
			self.db_set("legal_document_registry", registry_name, update_modified=False)

@frappe.whitelist()
def create_postal_orders(doctype, docname):
	legal_document = frappe.get_doc(doctype, docname)
	addressees = legal_document.get("addressee")

	message = []
	if addressees:
		for addressee in addressees:
			if not frappe.db.exists("Postal Order", {"legal_document": docname, "to": addressee.get_address()}):
				postal_order = frappe.new_doc("Postal Order")
				postal_order.to = addressee.get_address()
				postal_order.legal_document_type = doctype
				postal_order.legal_document = docname
				postal_order.save()
				message.append(postal_order.name)
		return message
	else:
		frappe.msgprint(_("No Addressees found."))


def map_postal_status(status):
	if status in ("Delivered RPAD", "Delivered"):
		return "Sent"
	if status == "Posted":
		return "Filed"
	if status == "Undelivered":
		return "Under Review"
	return "Draft"
