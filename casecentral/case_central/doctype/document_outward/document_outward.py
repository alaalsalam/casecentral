# Copyright (c) 2023, 4C Solutions and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from casecentral.legal_documents.doctype.legal_document.legal_document import (
	sync_legal_document_registry,
)

class DocumentOutward(Document):
	def after_insert(self):
		self.sync_registry_record()

	def on_update(self):
		self.sync_registry_record()

	def sync_registry_record(self):
		legal_track = frappe.db.get_value("Case", self.case, "legal_track") if self.case else None
		registry_name = sync_legal_document_registry(
			source_doctype=self.doctype,
			source_name=self.name,
			document_title=f"Document Handover - {self.name}",
			document_category="Document Handover",
			matter=self.matter,
			legal_track=legal_track,
			case=self.case,
			document_status="Sent" if self.docstatus == 1 else "Draft",
			document_date=self.date,
			external_reference=self.document_no,
		)
		if registry_name and self.legal_document_registry != registry_name:
			self.db_set("legal_document_registry", registry_name, update_modified=False)
