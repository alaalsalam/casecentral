import frappe
from frappe import _
from frappe.utils import now_datetime

from casecentral.portal_notifications import get_portal_notifications_for_user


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


def get_website_user_home_page(user):
	if frappe.db.get_value("User", user, "user_type") == "Website User":
		return "portal/my_files"
	return None


@frappe.whitelist()
def publish_reference(reference_doctype, reference_name, customer=None, portal_user=None, client_visible_title=None, client_summary=None):
	if frappe.db.get_value("User", frappe.session.user, "user_type") == "Website User":
		frappe.throw(_("Publishing is not allowed from a portal account."), frappe.PermissionError)

	doc = frappe.get_doc(
		{
			"doctype": "Portal Share",
			"share_doctype": reference_doctype,
			"share_name": reference_name,
			"customer": customer,
			"portal_user": portal_user,
			"client_visible_title": client_visible_title,
			"client_summary": client_summary,
			"publication_status": "Published",
		}
	)
	doc.insert()
	return {"name": doc.name, "publication_status": doc.publication_status}


@frappe.whitelist()
def revoke_publication(portal_share_name):
	if frappe.db.get_value("User", frappe.session.user, "user_type") == "Website User":
		frappe.throw(_("Revoking publication is not allowed from a portal account."), frappe.PermissionError)

	doc = frappe.get_doc("Portal Share", portal_share_name)
	doc.publication_status = "Revoked"
	doc.save()
	return {"name": doc.name, "publication_status": doc.publication_status}


def get_published_shares_for_user(user, share_doctype=None):
	validate_portal_user(user)
	customer_names = get_portal_customer_names(user)
	filters = {
		"publication_status": "Published",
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


def get_portal_page_payload(user):
	validate_portal_user(user)
	shares = get_published_shares_for_user(user)
	grouped = build_grouped_share_payload(shares)
	notifications = get_portal_notifications_for_user(user, limit=6)
	return {
		"user": user,
		"customer_names": get_portal_customer_names(user),
		"counts": {doctype: len(items) for doctype, items in grouped.items()},
		"items": grouped,
		"matters": grouped.get("Matter", []),
		"documents": grouped.get("Legal Document", []),
		"hearings": grouped.get("Hearing", []),
		"invoices": grouped.get("Sales Invoice", []),
		"fee_agreements": grouped.get("Fee Agreement", []),
		"notifications": notifications,
		"unread_notifications": sum(1 for row in notifications if not row.get("is_read")),
	}


def get_portal_matter_detail(user, portal_share_name):
	validate_portal_user(user)
	share = get_accessible_portal_share(user, portal_share_name, expected_doctype="Matter")
	matter_doc = frappe.get_doc("Matter", share.share_name)
	all_shares = get_published_shares_for_user(user)
	grouped = build_grouped_share_payload(all_shares)
	related_documents = [item for item in grouped.get("Legal Document", []) if item.get("matter") == matter_doc.name]
	related_hearings = sorted(
		[item for item in grouped.get("Hearing", []) if item.get("matter") == matter_doc.name],
		key=lambda item: (item.get("hearing_date") or "", item.get("hearing_time") or ""),
	)
	related_invoices = [item for item in grouped.get("Sales Invoice", []) if item.get("matter") == matter_doc.name]
	related_fee_agreements = [item for item in grouped.get("Fee Agreement", []) if item.get("matter") == matter_doc.name]
	next_hearing = next((item for item in related_hearings if item.get("hearing_date")), None)
	published_dates = [item.get("published_on") for item in related_documents + related_hearings + related_invoices + related_fee_agreements if item.get("published_on")]

	return {
		"matter_share": share,
		"matter": {
			"name": matter_doc.name,
			"title": share.get("title") or matter_doc.matter_title or matter_doc.name,
			"summary": share.get("summary") or matter_doc.summary,
			"status": matter_doc.status,
			"posting_date": matter_doc.posting_date,
			"next_hearing_date": matter_doc.next_hearing_date,
			"last_action": matter_doc.last_action,
			"responsible_lawyer": get_user_display_name(matter_doc.responsible_lawyer),
			"customer": matter_doc.customer,
			"customer_name": matter_doc.customer_name,
			"published_on": share.get("published_on"),
			"last_published_update": max(published_dates) if published_dates else share.get("published_on"),
		},
		"documents": related_documents,
		"hearings": related_hearings,
		"invoices": related_invoices,
		"fee_agreements": related_fee_agreements,
		"next_hearing": next_hearing,
	}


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
		frappe.throw(_("This interface is available to portal users only."), frappe.PermissionError)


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


def build_grouped_share_payload(shares):
	grouped = {doctype: [] for doctype in SUPPORTED_PORTAL_DOCTYPES}
	for share in shares:
		grouped.setdefault(share.share_doctype, []).append(build_portal_item_payload(share))
	return grouped


def build_portal_item_payload(share):
	item = serialize_share(share)
	if share.share_doctype == "Matter":
		item.update(get_matter_portal_payload(share.share_name))
	elif share.share_doctype == "Legal Document":
		item.update(get_legal_document_portal_payload(share))
	elif share.share_doctype == "Hearing":
		item.update(get_hearing_portal_payload(share.share_name))
	elif share.share_doctype == "Sales Invoice":
		item.update(get_sales_invoice_portal_payload(share.share_name))
	elif share.share_doctype == "Fee Agreement":
		item.update(get_fee_agreement_portal_payload(share.share_name))
	return item


def get_accessible_portal_share(user, portal_share_name, expected_doctype=None):
	for share in get_published_shares_for_user(user):
		if share.name != portal_share_name:
			continue
		if expected_doctype and share.share_doctype != expected_doctype:
			frappe.throw(_("The requested item does not match this page type."), frappe.PermissionError)
		return build_portal_item_payload(share)
	frappe.throw(_("You do not have permission to access this published item."), frappe.PermissionError)


def get_matter_portal_payload(matter_name):
	matter = frappe.db.get_value(
		"Matter",
		matter_name,
		["matter_title", "status", "posting_date", "next_hearing_date", "last_action", "responsible_lawyer", "customer_name"],
		as_dict=True,
	)
	if not matter:
		return {}
	return {
		"matter_title": matter.matter_title,
		"matter_status": matter.status,
		"posting_date": matter.posting_date,
		"next_hearing_date": matter.next_hearing_date,
		"last_action": matter.last_action,
		"responsible_lawyer": get_user_display_name(matter.responsible_lawyer),
		"customer_name": matter.customer_name,
	}


def get_legal_document_portal_payload(share):
	document = frappe.db.get_value(
		"Legal Document",
		share.share_name,
		["document_title", "document_status", "document_date", "document_category", "primary_file"],
		as_dict=True,
	)
	if not document:
		return {}
	return {
		"document_title": document.document_title,
		"document_status": document.document_status,
		"document_date": document.document_date,
		"document_category": document.document_category,
		"file_url": document.primary_file if share.allow_download else None,
		"can_download": bool(share.allow_download and document.primary_file),
	}


def get_hearing_portal_payload(hearing_name):
	hearing = frappe.db.get_value(
		"Hearing",
		hearing_name,
		["hearing_title", "hearing_date", "hearing_time", "court_name", "hearing_status", "hearing_type", "next_hearing_date"],
		as_dict=True,
	)
	if not hearing:
		return {}
	return dict(hearing)


def get_sales_invoice_portal_payload(invoice_name):
	invoice = frappe.db.get_value(
		"Sales Invoice",
		invoice_name,
		["posting_date", "due_date", "status", "currency", "grand_total", "outstanding_amount"],
		as_dict=True,
	)
	if not invoice:
		return {}
	return {
		"invoice_date": invoice.posting_date,
		"due_date": invoice.due_date,
		"invoice_status": invoice.status,
		"currency": invoice.currency,
		"grand_total": invoice.grand_total,
		"outstanding_amount": invoice.outstanding_amount,
	}


def get_fee_agreement_portal_payload(agreement_name):
	agreement = frappe.db.get_value(
		"Fee Agreement",
		agreement_name,
		["agreement_title", "agreement_status", "pricing_model", "fixed_fee_amount", "periodic_amount", "currency", "start_date", "end_date"],
		as_dict=True,
	)
	if not agreement:
		return {}
	return dict(agreement)


def get_user_display_name(user):
	if not user:
		return None
	full_name = frappe.db.get_value("User", user, "full_name")
	return full_name or user
