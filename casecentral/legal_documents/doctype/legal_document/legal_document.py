# Copyright (c) 2026, CaseCentral Contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import today


DEFAULT_DOCUMENT_STATUS = "Draft"
DEFAULT_CONFIDENTIALITY = "Matter Team Only"
DEFAULT_DOCUMENT_CATEGORIES = {
	"Legal Notice": {"category_scope": "Correspondence", "default_confidentiality": "Matter Team Only"},
	"Postal Correspondence": {"category_scope": "Correspondence", "default_confidentiality": "Matter Team Only"},
	"Document Handover": {"category_scope": "Administrative", "default_confidentiality": "Matter Team Only"},
	"Memo": {"category_scope": "Litigation", "default_confidentiality": "Matter Team Only"},
	"Judgment": {"category_scope": "Litigation", "default_confidentiality": "Matter Team Only"},
	"Contract": {"category_scope": "Contractual", "default_confidentiality": "Matter Team Only"},
	# Legacy Arabic category names kept for compatibility.
	"إنذار قانوني": {"category_scope": "Correspondence", "default_confidentiality": "Matter Team Only"},
	"مراسلة بريدية": {"category_scope": "Correspondence", "default_confidentiality": "Matter Team Only"},
	"تسليم أو استلام مستند": {"category_scope": "Administrative", "default_confidentiality": "Matter Team Only"},
	"مذكرة": {"category_scope": "Litigation", "default_confidentiality": "Matter Team Only"},
	"حكم": {"category_scope": "Litigation", "default_confidentiality": "Matter Team Only"},
	"عقد": {"category_scope": "Contractual", "default_confidentiality": "Matter Team Only"},
}


class LegalDocument(Document):
	def validate(self):
		self.set_document_defaults()
		self.validate_context()
		self.sync_document_title()

	def set_document_defaults(self):
		if self.procedural_event and not self.case:
			self.case = frappe.db.get_value("Procedural Event", self.procedural_event, "case")

		if self.hearing and not self.case:
			self.case = frappe.db.get_value("Hearing", self.hearing, "case")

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

		if self.hearing and not self.matter:
			hearing_details = frappe.db.get_value(
				"Hearing",
				self.hearing,
				["matter", "legal_track", "case"],
				as_dict=True,
			)
			if hearing_details:
				self.matter = hearing_details.matter or self.matter
				self.legal_track = hearing_details.legal_track or self.legal_track
				self.case = hearing_details.case or self.case

		if self.procedural_event and not self.matter:
			event_details = frappe.db.get_value(
				"Procedural Event",
				self.procedural_event,
				["matter", "legal_track", "case"],
				as_dict=True,
			)
			if event_details:
				self.matter = event_details.matter or self.matter
				self.legal_track = event_details.legal_track or self.legal_track
				self.case = event_details.case or self.case

		if self.legal_track and not self.matter:
			self.matter = frappe.db.get_value("Legal Track", self.legal_track, "matter")

		if not self.document_status:
			self.document_status = DEFAULT_DOCUMENT_STATUS

		if not self.confidentiality_level:
			self.confidentiality_level = get_default_confidentiality(self.document_category)

		if not self.document_date:
			self.document_date = today()

		if not self.version_no:
			self.version_no = 1

		if self.is_current_version is None:
			self.is_current_version = 1

	def validate_context(self):
		if self.case and self.matter:
			case_matter = frappe.db.get_value("Case", self.case, "matter")
			if case_matter and case_matter != self.matter:
				frappe.throw(_("Document matter must match the linked court case matter."))

		if self.hearing and self.case:
			hearing_case = frappe.db.get_value("Hearing", self.hearing, "case")
			if hearing_case and hearing_case != self.case:
				frappe.throw(_("Hearing must match the linked court case on this document."))

	def sync_document_title(self):
		if self.document_title:
			return

		context = self.matter or self.case or _("Legal Document")
		category = self.document_category or _("Document")
		self.document_title = _("{0} - {1}").format(category, context)


def get_default_confidentiality(category_name):
	ensure_document_category(category_name)
	if category_name:
		confidentiality = frappe.db.get_value(
			"Document Category",
			category_name,
			"default_confidentiality",
		)
		if confidentiality:
			return confidentiality
	return DEFAULT_CONFIDENTIALITY


def ensure_document_category(category_name):
	if not category_name or frappe.db.exists("Document Category", category_name):
		return

	settings = DEFAULT_DOCUMENT_CATEGORIES.get(
		category_name,
		{"category_scope": "General", "default_confidentiality": DEFAULT_CONFIDENTIALITY},
	)
	doc = frappe.get_doc(
		{
			"doctype": "Document Category",
			"category_name": category_name,
			"category_scope": settings["category_scope"],
			"default_confidentiality": settings["default_confidentiality"],
			"is_active": 1,
		}
	)
	doc.insert(ignore_permissions=True)


def sync_legal_document_registry(
	*,
	source_doctype,
	source_name,
	document_title,
	document_category,
	matter=None,
	legal_track=None,
	case=None,
	hearing=None,
	procedural_event=None,
	document_status=None,
	confidentiality_level=None,
	document_date=None,
	template_name=None,
	primary_file=None,
	external_reference=None,
):
	ensure_document_category(document_category)
	existing_name = frappe.db.get_value(
		"Legal Document",
		{"source_doctype": source_doctype, "source_name": source_name},
		"name",
	)

	values = {
		"document_title": document_title,
		"document_category": document_category,
		"matter": matter,
		"legal_track": legal_track,
		"case": case,
		"hearing": hearing,
		"procedural_event": procedural_event,
		"document_status": document_status or DEFAULT_DOCUMENT_STATUS,
		"confidentiality_level": confidentiality_level or get_default_confidentiality(document_category),
		"document_date": document_date or today(),
		"source_doctype": source_doctype,
		"source_name": source_name,
		"template_name": template_name,
		"primary_file": primary_file,
		"external_reference": external_reference,
	}

	if existing_name:
		doc = frappe.get_doc("Legal Document", existing_name)
		doc.update(values)
		doc.save(ignore_permissions=True)
		return doc.name

	doc = frappe.get_doc({"doctype": "Legal Document", **values})
	doc.insert(ignore_permissions=True)
	return doc.name
