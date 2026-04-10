import frappe

from casecentral.case_central.doctype.legal_service_entry.legal_service_entry import (
	sync_legal_service_entry_invoice_state,
)


def execute():
	if not frappe.db.exists("DocType", "Legal Service Entry"):
		return

	frappe.reload_doc("case_central", "doctype", "fee_agreement")
	frappe.reload_doc("case_central", "doctype", "legal_service")
	frappe.reload_doc("case_central", "doctype", "legal_service_entry")

	for row in frappe.get_all(
		"Legal Service Entry",
		fields=["name", "matter", "case", "legal_service", "qty", "rate", "billable", "fee_agreement"],
		order_by="modified asc",
	):
		updates = {}

		if row.case:
			case_details = frappe.db.get_value("Case", row.case, ["matter", "legal_track"], as_dict=True)
			if case_details:
				if not row.matter and case_details.matter:
					updates["matter"] = case_details.matter
				if case_details.legal_track:
					updates["legal_track"] = case_details.legal_track

		matter_name = updates.get("matter") or row.matter
		track_name = updates.get("legal_track")

		if not row.fee_agreement and matter_name:
			fee_agreement = frappe.db.get_value(
				"Fee Agreement",
				{"matter": matter_name, "agreement_status": ["in", ["مسودة", "نشطة"]]},
				"name",
			)
			if fee_agreement:
				updates["fee_agreement"] = fee_agreement

		service_details = frappe.db.get_value(
			"Legal Service",
			row.legal_service,
			["billing_model", "default_billable", "rate", "item", "item_code"],
			as_dict=True,
		) if row.legal_service else None
		if service_details:
			updates["billing_model"] = service_details.billing_model or "بالساعة"
			if row.billable is None:
				updates["billable"] = service_details.default_billable if service_details.default_billable is not None else 1
			updates["item_code"] = service_details.item or service_details.item_code

			service_rate = row.rate or service_details.rate or 0
			if updates.get("fee_agreement") or row.fee_agreement:
				agreement_name = updates.get("fee_agreement") or row.fee_agreement
				agreement_rate = frappe.db.get_value(
					"Legal Service Rate",
					{"parenttype": "Fee Agreement", "parent": agreement_name, "legal_service": row.legal_service},
					"rate",
				)
				if agreement_rate is not None:
					service_rate = agreement_rate

			updates["rate"] = service_rate
			qty = row.qty or 1
			billable = updates.get("billable")
			if billable is None:
				billable = row.billable if row.billable is not None else 1
			updates["amount"] = qty * service_rate if billable else 0

		if updates:
			frappe.db.set_value("Legal Service Entry", row.name, updates, update_modified=False)

		sync_legal_service_entry_invoice_state(row.name)
