import frappe
from frappe import _
from frappe.utils import now_datetime


SUPPORTED_PORTAL_DOCTYPES = {"Matter", "Legal Document", "Hearing", "Sales Invoice", "Fee Agreement"}


@frappe.whitelist()
def get_portal_publication_summary():
	user = frappe.session.user
	validate_portal_user(user)

	shares = get_published_shares_for_user(user)
	grouped = {doctype: [] for doctype in SUPPORTED_PORTAL_DOCTYPES}
	for share in shares:
		grouped.setdefault(share.share_doctype, []).append(serialize_share(share))

	return {
		"user": user,
		"generated_at": now_datetime(),
		"customer_names": get_portal_customer_names(user),
		"counts": {doctype: len(items) for doctype, items in grouped.items()},
		"items": grouped,
	}


@frappe.whitelist()
def publish_reference(reference_doctype, reference_name, customer=None, portal_user=None, client_visible_title=None, client_summary=None):
	if frappe.db.get_value("User", frappe.session.user, "user_type") == "Website User":
		frappe.throw(_("لا يمكن تنفيذ النشر من حساب بوابة."), frappe.PermissionError)

	doc = frappe.get_doc(
		{
			"doctype": "Portal Share",
			"share_doctype": reference_doctype,
			"share_name": reference_name,
			"customer": customer,
			"portal_user": portal_user,
			"client_visible_title": client_visible_title,
			"client_summary": client_summary,
			"publication_status": "منشور",
		}
	)
	doc.insert()
	return {"name": doc.name, "publication_status": doc.publication_status}


@frappe.whitelist()
def revoke_publication(portal_share_name):
	if frappe.db.get_value("User", frappe.session.user, "user_type") == "Website User":
		frappe.throw(_("لا يمكن إلغاء النشر من حساب بوابة."), frappe.PermissionError)

	doc = frappe.get_doc("Portal Share", portal_share_name)
	doc.publication_status = "ملغى"
	doc.save()
	return {"name": doc.name, "publication_status": doc.publication_status}


def get_published_shares_for_user(user, share_doctype=None):
	validate_portal_user(user)
	customer_names = get_portal_customer_names(user)
	filters = {
		"publication_status": "منشور",
		"share_doctype": ["in", list(SUPPORTED_PORTAL_DOCTYPES)],
	}
	if share_doctype:
		filters["share_doctype"] = share_doctype

	shares = frappe.get_all(
		"Portal Share",
		filters=filters,
		fields=[
			"name",
			"customer",
			"portal_user",
			"share_doctype",
			"share_name",
			"share_scope",
			"matter",
			"legal_track",
			"case",
			"client_visible_title",
			"client_summary",
			"allow_download",
			"allow_client_reply",
			"visible_until",
			"published_on",
		],
		order_by="published_on desc",
	)

	return [
		frappe._dict(share)
		for share in shares
		if portal_share_matches_user(share, user, customer_names) and portal_share_is_current(share)
	]


def portal_share_matches_user(share, user, customer_names):
	if share.portal_user and share.portal_user == user:
		return True
	return share.customer in customer_names


def portal_share_is_current(share):
	return not share.visible_until or share.visible_until >= now_datetime()


def get_portal_customer_names(user):
	contact_names = frappe.get_all(
		"Contact",
		filters={"user": user},
		pluck="name",
	)
	if not contact_names:
		return []

	customer_links = frappe.get_all(
		"Dynamic Link",
		filters={
			"parenttype": "Contact",
			"parent": ["in", contact_names],
			"link_doctype": "Customer",
		},
		pluck="link_name",
	)
	return sorted(set(customer_links))


def validate_portal_user(user):
	user_type = frappe.db.get_value("User", user, "user_type")
	if user_type != "Website User":
		frappe.throw(_("هذه الواجهة مخصصة لمستخدمي البوابة فقط."), frappe.PermissionError)


def serialize_share(share):
	return {
		"name": share.name,
		"share_doctype": share.share_doctype,
		"share_name": share.share_name,
		"share_scope": share.share_scope,
		"title": share.client_visible_title or share.share_name,
		"summary": share.client_summary,
		"matter": share.matter,
		"legal_track": share.legal_track,
		"case": share.case,
		"allow_download": share.allow_download,
		"allow_client_reply": share.allow_client_reply,
		"published_on": share.published_on,
		"visible_until": share.visible_until,
	}
