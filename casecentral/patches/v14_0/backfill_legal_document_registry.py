import frappe

from casecentral.legal_documents.doctype.legal_document.legal_document import (
	DEFAULT_DOCUMENT_CATEGORIES,
	ensure_document_category,
	sync_legal_document_registry,
)


def execute():
	if not frappe.db.exists("DocType", "Legal Document"):
		return

	frappe.reload_doc("legal_documents", "doctype", "document_category")
	frappe.reload_doc("legal_documents", "doctype", "legal_document")

	for category_name in DEFAULT_DOCUMENT_CATEGORIES:
		ensure_document_category(category_name)

	backfill_legal_notices()
	backfill_document_outward()
	backfill_postal_orders()


def backfill_legal_notices():
	for row in frappe.get_all(
		"Legal Notice",
		fields=["name", "matter", "date", "docstatus", "legal_document_registry"],
	):
		registry_name = sync_legal_document_registry(
			source_doctype="Legal Notice",
			source_name=row.name,
			document_title=f"إنذار قانوني - {row.name}",
			document_category="إنذار قانوني",
			matter=row.matter,
			document_status="معتمد" if row.docstatus == 1 else "مسودة",
			document_date=row.date,
		)
		if registry_name and row.legal_document_registry != registry_name:
			frappe.db.set_value("Legal Notice", row.name, "legal_document_registry", registry_name, update_modified=False)


def backfill_document_outward():
	for row in frappe.get_all(
		"Document Outward",
		fields=["name", "matter", "case", "date", "document_no", "legal_document_registry"],
	):
		legal_track = frappe.db.get_value("Case", row.case, "legal_track") if row.case else None
		registry_name = sync_legal_document_registry(
			source_doctype="Document Outward",
			source_name=row.name,
			document_title=f"تسليم مستند - {row.name}",
			document_category="تسليم أو استلام مستند",
			matter=row.matter,
			legal_track=legal_track,
			case=row.case,
			document_status="مُرسل",
			document_date=row.date,
			external_reference=row.document_no,
		)
		if registry_name and row.legal_document_registry != registry_name:
			frappe.db.set_value("Document Outward", row.name, "legal_document_registry", registry_name, update_modified=False)


def backfill_postal_orders():
	for row in frappe.get_all(
		"Postal Order",
		fields=[
			"name",
			"legal_document_type",
			"legal_document",
			"date",
			"status",
			"rk_no",
			"ivr_no",
			"legal_document_registry",
		],
	):
		matter = None
		case = None
		if row.legal_document_type == "Legal Notice" and row.legal_document:
			matter = frappe.db.get_value("Legal Notice", row.legal_document, "matter")
		elif row.legal_document_type == "Legal Document" and row.legal_document:
			linked_doc = frappe.db.get_value("Legal Document", row.legal_document, ["matter", "case"], as_dict=True)
			if linked_doc:
				matter = linked_doc.matter
				case = linked_doc.case

		status_map = {
			"Posted": "مُودع",
			"Delivered RPAD": "مُرسل",
			"Delivered": "مُرسل",
			"Undelivered": "قيد المراجعة",
		}
		registry_name = sync_legal_document_registry(
			source_doctype="Postal Order",
			source_name=row.name,
			document_title=f"أمر بريدي - {row.name}",
			document_category="مراسلة بريدية",
			matter=matter,
			case=case,
			document_status=status_map.get(row.status, "مسودة"),
			document_date=row.date,
			external_reference=row.rk_no or row.ivr_no,
		)
		if registry_name and row.legal_document_registry != registry_name:
			frappe.db.set_value("Postal Order", row.name, "legal_document_registry", registry_name, update_modified=False)
