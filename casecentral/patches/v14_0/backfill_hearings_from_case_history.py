import frappe
from frappe.utils import getdate, today


def execute():
	if not frappe.db.exists("DocType", "Hearing"):
		return

	frappe.reload_doc("case_central", "doctype", "procedural_event")
	frappe.reload_doc("case_central", "doctype", "hearing")
	frappe.reload_doc("case_central", "doctype", "case")

	cases = frappe.get_all(
		"Case",
		fields=["name", "matter", "legal_track", "court_number_and_judge", "next_hearing_date"],
		order_by="modified asc",
	)

	for case_row in cases:
		history_rows = frappe.get_all(
			"Case History",
			filters={"parent": case_row.name},
			fields=[
				"name",
				"judge",
				"business_on_date",
				"purpose_of_hearing",
				"business_details",
				"hearing_date",
				"idx",
			],
			order_by="idx asc",
		)

		for index, history_row in enumerate(history_rows):
			if frappe.db.exists("Hearing", {"legacy_case_history_row": history_row.name}):
				continue

			if not history_row.hearing_date:
				continue

			next_row = history_rows[index + 1] if index + 1 < len(history_rows) else None
			hearing_doc = frappe.get_doc(
				{
					"doctype": "Hearing",
					"matter": case_row.matter,
					"legal_track": case_row.legal_track,
					"case": case_row.name,
					"hearing_date": history_row.hearing_date,
					"court_name": case_row.court_number_and_judge or "Not Set",
					"judge_bench": history_row.judge or case_row.court_number_and_judge,
					"hearing_type": "Review",
					"hearing_purpose": history_row.purpose_of_hearing,
					"hearing_notes": history_row.business_details,
					"outcome_details": history_row.business_details,
					"next_hearing_date": next_row.hearing_date if next_row and next_row.hearing_date else case_row.next_hearing_date,
					"hearing_status": get_hearing_status(history_row.hearing_date, next_row),
					"legacy_case_history_row": history_row.name,
				}
			)
			hearing_doc.insert(ignore_permissions=True)


def get_hearing_status(hearing_date, next_row):
	hearing_date = getdate(hearing_date)
	if hearing_date >= getdate(today()):
		return "Scheduled"

	if next_row and next_row.hearing_date:
		return "Adjourned"

	return "Held"
