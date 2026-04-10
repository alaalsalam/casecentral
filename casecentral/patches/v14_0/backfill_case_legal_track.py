import frappe

from casecentral.case_central.doctype.legal_track.legal_track import (
	DEFAULT_TRACK_TYPE,
	get_or_create_default_legal_track,
)


def execute():
	if not frappe.db.exists("DocType", "Legal Track"):
		return

	frappe.reload_doc("case_central", "doctype", "legal_track")
	frappe.reload_doc("case_central", "doctype", "case")

	cases = frappe.get_all(
		"Case",
		fields=["name", "matter", "legal_track", "court_case_role", "case_title", "petitioner", "respondent"],
		order_by="modified asc",
	)

	for case_row in cases:
		if not case_row.matter:
			continue

		updates = {}
		if not case_row.legal_track:
			updates["legal_track"] = get_or_create_default_legal_track(case_row.matter, DEFAULT_TRACK_TYPE)

		if not case_row.court_case_role:
			updates["court_case_role"] = "الدعوى الأصلية"

		if not case_row.case_title:
			updates["case_title"] = build_case_title(case_row.petitioner, case_row.respondent)

		if updates:
			frappe.db.set_value("Case", case_row.name, updates, update_modified=False)


def build_case_title(petitioner, respondent):
	if petitioner and respondent:
		return f"{petitioner} ضد {respondent}"

	return petitioner or respondent or "قضية قضائية"
