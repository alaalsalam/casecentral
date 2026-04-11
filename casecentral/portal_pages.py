from urllib.parse import urlencode

import frappe
from frappe import _

from casecentral.portal_access import get_portal_page_payload


def build_portal_page_context(context, title, active_tab, payload_key=None):
	ensure_portal_session()
	context.no_cache = 1
	context.title = title
	context.active_tab = active_tab
	context.portal_nav = [
		{"key": "my-files", "label": "ملفاتي", "route": "/portal/my_files"},
		{"key": "documents", "label": "مستنداتي", "route": "/portal/documents"},
		{"key": "invoices", "label": "فواتيري", "route": "/portal/invoices"},
	]
	if payload_key:
		context[payload_key] = get_portal_page_payload(frappe.session.user)


def ensure_portal_session():
	if frappe.session.user == "Guest":
		redirect_target = frappe.request.path
		if frappe.request.query_string:
			redirect_target = f"{redirect_target}?{frappe.safe_decode(frappe.request.query_string)}"
		params = urlencode({"redirect-to": redirect_target})
		frappe.local.flags.redirect_location = f"/login?{params}"
		raise frappe.Redirect

	if frappe.db.get_value("User", frappe.session.user, "user_type") != "Website User":
		frappe.throw(_("هذه الصفحات مخصصة للعملاء عبر البوابة فقط."), frappe.PermissionError)
