import frappe
from frappe import _

from casecentral.portal_pages import build_portal_page_context
from casecentral.portal_access import get_portal_matter_detail


def get_context(context):
	build_portal_page_context(
		context,
		title="تفاصيل الملف",
		active_tab="my-files",
	)
	share_name = frappe.form_dict.get("share")
	if not share_name:
		frappe.throw(_("معرّف الملف المنشور مطلوب."))
	context.matter_payload = get_portal_matter_detail(frappe.session.user, share_name)
