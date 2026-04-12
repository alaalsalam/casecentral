# Copyright (c) 2026, CaseCentral Contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import now_datetime


CLIENT_SHAREABLE_VALUES = {"Client Shareable", "قابل للمشاركة مع العميل"}
BLOCKED_CONFIDENTIALITY = {"Strictly Internal", "Partners Only", "Finance Only", "غير قابل للمشاركة مطلقًا", "للشركاء فقط", "للمحاسبة فقط"}
ACTIVE_PUBLICATION_STATUSES = {"Draft", "Published", "مسودة", "منشور"}
ALLOWED_SHARE_DOCTYPES = {"Matter", "Legal Document", "Hearing", "Sales Invoice", "Fee Agreement"}
SHARE_SCOPE_MAP = {
	"Matter": "Matter",
	"Legal Document": "Document",
	"Hearing": "Hearing",
	"Sales Invoice": "Invoice",
	"Fee Agreement": "Fee Agreement",
}


class PortalShare(Document):
	def validate(self):
		self.validate_share_doctype()
		self.sync_reference_context()
		self.validate_portal_user()
		self.validate_customer_mapping()
		self.validate_publication_eligibility()
		self.ensure_no_duplicate_active_share()
		self.set_publication_defaults()
		self.sync_share_title()

	def after_insert(self):
		from casecentral.portal_notifications import handle_portal_share_change

		handle_portal_share_change(self, method="after_insert")

	def on_update(self):
		from casecentral.portal_notifications import handle_portal_share_change

		handle_portal_share_change(self, method="on_update")

	def validate_share_doctype(self):
		if self.share_doctype not in ALLOWED_SHARE_DOCTYPES:
			frappe.throw(_("The selected published DocType is not supported in this phase."))

	def sync_reference_context(self):
		context = get_portal_share_context(self.share_doctype, self.share_name)
		if not context:
			frappe.throw(_("Unable to load context for the selected published record."))

		self.share_scope = SHARE_SCOPE_MAP.get(self.share_doctype)
		self.matter = context.get("matter")
		self.legal_track = context.get("legal_track")
		self.case = context.get("case")

		if not self.customer:
			self.customer = context.get("customer")

		if not self.client_visible_title:
			self.client_visible_title = context.get("default_title")

	def validate_portal_user(self):
		if not self.portal_user:
			return

		user_type = frappe.db.get_value("User", self.portal_user, "user_type")
		if user_type != "Website User":
			frappe.throw(_("Portal user must be a Website User."))

	def validate_customer_mapping(self):
		context = get_portal_share_context(self.share_doctype, self.share_name)
		reference_customer = context.get("customer")
		if reference_customer and self.customer and self.customer != reference_customer:
			frappe.throw(_("Selected client must match the client of the reference record."))

	def validate_publication_eligibility(self):
		context = get_portal_share_context(self.share_doctype, self.share_name)
		matter_confidentiality = context.get("matter_confidentiality")
		if matter_confidentiality in BLOCKED_CONFIDENTIALITY:
			frappe.throw(_("Cannot publish item because linked matter confidentiality blocks client publication."))

		if self.share_doctype == "Matter" and matter_confidentiality not in CLIENT_SHAREABLE_VALUES:
			frappe.throw(_("Matter must be client-shareable before explicit portal publication."))

		if self.share_doctype == "Legal Document":
			if context.get("document_confidentiality") not in CLIENT_SHAREABLE_VALUES:
				frappe.throw(_("Document must be client-shareable before portal publication."))

	def ensure_no_duplicate_active_share(self):
		if self.publication_status not in ACTIVE_PUBLICATION_STATUSES:
			return

		filters = {
			"name": ["!=", self.name],
			"customer": self.customer,
			"share_doctype": self.share_doctype,
			"share_name": self.share_name,
			"publication_status": ["in", list(ACTIVE_PUBLICATION_STATUSES)],
		}
		if self.portal_user:
			filters["portal_user"] = self.portal_user

		if frappe.db.exists("Portal Share", filters):
			frappe.throw(_("An active portal share already exists for this client and reference record."))

	def set_publication_defaults(self):
		if self.publication_status in {"Published", "منشور"} and not self.published_on:
			self.published_on = now_datetime()
			self.published_by = frappe.session.user

		if self.publication_status not in {"Published", "منشور"}:
			self.published_on = None
			self.published_by = None

	def sync_share_title(self):
		if self.share_title:
			return

		title = self.client_visible_title or self.share_name
		scope = self.share_scope or _("Published Item")
		self.share_title = _("{0} - {1}").format(scope, title)


def get_portal_share_context(doctype, name):
	if not doctype or not name or not frappe.db.exists(doctype, name):
		return {}

	if doctype == "Matter":
		row = frappe.db.get_value(
			"Matter",
			name,
			["customer", "matter_title", "confidentiality_level"],
			as_dict=True,
		)
		return {
			"customer": row.customer if row else None,
			"matter": name,
			"default_title": row.matter_title if row else name,
			"matter_confidentiality": row.confidentiality_level if row else None,
		}

	if doctype == "Legal Document":
		row = frappe.db.get_value(
			"Legal Document",
			name,
			["matter", "legal_track", "case", "document_title", "confidentiality_level"],
			as_dict=True,
		)
		customer = frappe.db.get_value("Matter", row.matter, "customer") if row and row.matter else None
		matter_confidentiality = frappe.db.get_value("Matter", row.matter, "confidentiality_level") if row and row.matter else None
		return {
			"customer": customer,
			"matter": row.matter if row else None,
			"legal_track": row.legal_track if row else None,
			"case": row.case if row else None,
			"default_title": row.document_title if row else name,
			"document_confidentiality": row.confidentiality_level if row else None,
			"matter_confidentiality": matter_confidentiality,
		}

	if doctype == "Hearing":
		row = frappe.db.get_value(
			"Hearing",
			name,
			["matter", "legal_track", "case", "hearing_title"],
			as_dict=True,
		)
		customer = frappe.db.get_value("Matter", row.matter, "customer") if row and row.matter else None
		matter_confidentiality = frappe.db.get_value("Matter", row.matter, "confidentiality_level") if row and row.matter else None
		return {
			"customer": customer,
			"matter": row.matter if row else None,
			"legal_track": row.legal_track if row else None,
			"case": row.case if row else None,
			"default_title": row.hearing_title if row else name,
			"matter_confidentiality": matter_confidentiality,
		}

	if doctype == "Sales Invoice":
		row = frappe.db.get_value(
			"Sales Invoice",
			name,
			["customer", "matter"],
			as_dict=True,
		)
		matter_confidentiality = frappe.db.get_value("Matter", row.matter, "confidentiality_level") if row and row.matter else None
		return {
			"customer": row.customer if row else None,
			"matter": row.matter if row else None,
			"default_title": name,
			"matter_confidentiality": matter_confidentiality,
		}

	if doctype == "Fee Agreement":
		row = frappe.db.get_value(
			"Fee Agreement",
			name,
			["customer", "matter", "legal_track", "agreement_title"],
			as_dict=True,
		)
		matter_confidentiality = frappe.db.get_value("Matter", row.matter, "confidentiality_level") if row and row.matter else None
		return {
			"customer": row.customer if row else None,
			"matter": row.matter if row else None,
			"legal_track": row.legal_track if row else None,
			"default_title": row.agreement_title if row else name,
			"matter_confidentiality": matter_confidentiality,
		}

	return {}
