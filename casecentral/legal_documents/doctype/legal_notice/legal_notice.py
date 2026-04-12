# Copyright (c) 2023, 4C Solutions and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import strip_html

from casecentral.legal_documents.doctype.legal_document.legal_document import (
	sync_legal_document_registry,
)

class LegalNotice(Document):
	def after_insert(self):
		self.sync_registry_record()

	def on_update(self):
		self.sync_registry_record()

	def sync_registry_record(self):
		registry_name = sync_legal_document_registry(
			source_doctype=self.doctype,
			source_name=self.name,
			document_title=self.get_registry_title(),
			document_category="Legal Notice",
			matter=self.matter,
			document_status=get_registry_status(self.docstatus),
			document_date=self.date,
		)
		if registry_name and self.legal_document_registry != registry_name:
			self.db_set("legal_document_registry", registry_name, update_modified=False)

	def get_registry_title(self):
		preview = strip_html(self.legal_notice or "").strip()
		preview = preview[:40] if preview else self.name
		return f"Legal Notice - {preview}"


def get_registry_status(docstatus):
	return "Approved" if docstatus == 1 else "Draft"
