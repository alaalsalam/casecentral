import frappe
from frappe import _
from frappe.utils import now_datetime


def handle_portal_share_change(doc, method=None):
	if doc.publication_status == "Published":
		create_publication_notification(doc)
	else:
		close_notifications_for_share(doc, "Expired" if doc.publication_status == "Expired" else "Revoked")


def create_publication_notification(portal_share):
	existing_name = frappe.db.get_value("Portal Notification Log", {"unique_key": build_notification_key(portal_share)}, "name")
	if existing_name:
		log = frappe.get_doc("Portal Notification Log", existing_name)
		log.status = "Active"
		log.portal_user = portal_share.portal_user
		log.customer = portal_share.customer
		log.published_on = portal_share.published_on
		log.visible_until = portal_share.visible_until
		log.subject = build_notification_title(portal_share)
		log.notification_title = log.subject
		log.message = build_notification_message(portal_share)
		log.is_read = 0
		log.read_on = None
		log.save(ignore_permissions=True)
		return

	doc = frappe.get_doc(
		{
			"doctype": "Portal Notification Log",
			"notification_title": build_notification_title(portal_share),
			"notification_type": "Item Published to Client",
			"status": "Active",
			"portal_user": portal_share.portal_user,
			"customer": portal_share.customer,
			"portal_share": portal_share.name,
			"reference_doctype": portal_share.share_doctype,
			"reference_name": portal_share.share_name,
			"matter": portal_share.matter,
			"legal_track": portal_share.legal_track,
			"case": portal_share.case,
			"published_on": portal_share.published_on,
			"visible_until": portal_share.visible_until,
			"subject": build_notification_title(portal_share),
			"message": build_notification_message(portal_share),
			"unique_key": build_notification_key(portal_share),
		}
	)
	doc.insert(ignore_permissions=True)


def close_notifications_for_share(portal_share, status):
	if not frappe.db.exists("DocType", "Portal Notification Log"):
		return

	for row in frappe.get_all(
		"Portal Notification Log",
		filters={"portal_share": portal_share.name, "status": ["in", ["Active", "Read"]]},
		fields=["name"],
	):
		log = frappe.get_doc("Portal Notification Log", row.name)
		log.status = status
		log.save(ignore_permissions=True)


def process_expired_portal_shares():
	if not frappe.db.exists("DocType", "Portal Share"):
		return

	now = now_datetime()
	for row in frappe.get_all(
		"Portal Share",
		filters={"publication_status": "Published", "visible_until": ["<", now]},
		fields=["name"],
	):
		doc = frappe.get_doc("Portal Share", row.name)
		doc.db_set("publication_status", "Expired", update_modified=False)
		close_notifications_for_share(doc, "Expired")


def get_portal_notifications_for_user(user, limit=5):
	validate_portal_user(user)
	customer_names = get_portal_customer_names(user)
	rows = frappe.get_all(
		"Portal Notification Log",
		filters={"status": ["in", ["Active", "Read"]]},
		fields=[
			"name",
			"notification_title",
			"notification_type",
			"status",
			"portal_user",
			"customer",
			"portal_share",
			"reference_doctype",
			"reference_name",
			"published_on",
			"visible_until",
			"is_read",
			"read_on",
			"subject",
			"message",
		],
		order_by="published_on desc, creation desc",
		limit_page_length=limit,
	)
	return [
		serialize_portal_notification(row)
		for row in rows
		if portal_notification_matches_user(row, user, customer_names) and portal_notification_is_current(row)
	]


@frappe.whitelist()
def mark_portal_notification_as_read(notification_name):
	user = frappe.session.user
	validate_portal_user(user)
	log = get_accessible_portal_notification(user, notification_name)
	if log.status == "Active":
		log.status = "Read"
		log.is_read = 1
		log.read_on = now_datetime()
		log.save(ignore_permissions=True)
	return {"name": log.name, "status": log.status, "is_read": log.is_read}


def get_accessible_portal_notification(user, notification_name):
	customer_names = get_portal_customer_names(user)
	row = frappe.get_doc("Portal Notification Log", notification_name)
	if not portal_notification_matches_user(row, user, customer_names) or not portal_notification_is_current(row):
		frappe.throw(_("You do not have permission to access this portal notification."), frappe.PermissionError)
	return row


def portal_notification_matches_user(row, user, customer_names):
	if row.portal_user and row.portal_user == user:
		return True
	return row.customer in customer_names


def portal_notification_is_current(row):
	return row.status in {"Active", "Read"} and (not row.visible_until or row.visible_until >= now_datetime())


def serialize_portal_notification(row):
	return {
		"name": row.name,
		"title": row.subject or row.notification_title,
		"message": row.message,
		"status": row.status,
		"is_read": row.is_read,
		"published_on": row.published_on,
		"portal_share": row.portal_share,
		"reference_doctype": row.reference_doctype,
		"reference_name": row.reference_name,
	}


def build_notification_key(portal_share):
	return f"portal-share::{portal_share.name}::{portal_share.publication_status}"


def build_notification_title(portal_share):
	scope = _(portal_share.share_scope) if portal_share.share_scope else _("Published Item")
	title = portal_share.client_visible_title or portal_share.share_name
	return _("{0} is now available to you").format(scope) if not title else _("{0}: {1}").format(scope, title)


def build_notification_message(portal_share):
	scope = _(portal_share.share_scope) if portal_share.share_scope else _("Item")
	title = portal_share.client_visible_title or portal_share.share_name
	if portal_share.client_summary:
		return portal_share.client_summary
	return _("{0} \"{1}\" is now available to you in the portal.").format(scope, title)


def validate_portal_user(user):
	user_type = frappe.db.get_value("User", user, "user_type")
	if user_type != "Website User":
		frappe.throw(_("This interface is available to portal users only."), frappe.PermissionError)


def get_portal_customer_names(user):
	contact_names = frappe.get_all("Contact", filters={"user": user}, pluck="name")
	if not contact_names:
		return []

	customer_links = frappe.get_all(
		"Dynamic Link",
		filters={"parenttype": "Contact", "parent": ["in", contact_names], "link_doctype": "Customer"},
		pluck="link_name",
	)
	return sorted(set(customer_links))
