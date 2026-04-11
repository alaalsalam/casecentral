import frappe


PARTNER_ONLY = "للشركاء فقط"
FINANCE_ONLY = "للمحاسبة فقط"
TEAM_ONLY_LEVELS = {"لفريق الملف فقط", "غير قابل للمشاركة مطلقًا", "", None}
LEGAL_INTERNAL_LEVELS = ("عام داخل المكتب", "قابل للمشاركة مع العميل")
FINANCE_VISIBLE_LEVELS = ("عام داخل المكتب", "قابل للمشاركة مع العميل", "للمحاسبة فقط")
READ_TYPES = {"read", "select", "print", "report", None}
LEGAL_DOCTYPES = {
	"Matter",
	"Legal Track",
	"Case",
	"Hearing",
	"Procedural Event",
	"Legal Document",
}
FINANCE_DOCTYPES = {
	"Fee Agreement",
	"Legal Service Entry",
}
FULL_FIRM_ROLES = {
	"System Manager",
	"Full Firm Access",
	"الشريك الإداري",
	"الشريك المهني",
	"مدير المكتب",
	"المسؤول التقني",
}
PARTNER_ROLES = {
	"الشريك الإداري",
	"الشريك المهني",
}
LEGAL_ACCESS_ROLES = {
	"Projects Manager",
	"Projects User",
	"Team Scoped Access",
	"Matter Scoped Access",
	"المحامي",
	"المحامي المتدرب",
	"السكرتير القضائي",
	"مدير الجودة",
}
FINANCE_ACCESS_ROLES = {
	"Finance Scoped Access",
	"Accounts Manager",
	"Accounts User",
	"مسؤول الفوترة",
	"المحاسب",
}
PORTAL_ROLES = {
	"Guest",
	"Portal Limited Access",
	"العميل Portal User",
}


def get_permission_query_conditions_for_matter(user=None):
	return _get_matter_query_conditions(user=user, allow_finance=True)


def get_permission_query_conditions_for_legal_track(user=None):
	return _get_linked_query_conditions("Legal Track", user=user)


def get_permission_query_conditions_for_case(user=None):
	return _get_linked_query_conditions("Case", user=user)


def get_permission_query_conditions_for_hearing(user=None):
	return _get_linked_query_conditions("Hearing", user=user)


def get_permission_query_conditions_for_procedural_event(user=None):
	return _get_linked_query_conditions("Procedural Event", user=user)


def get_permission_query_conditions_for_legal_document(user=None):
	user = user or frappe.session.user
	context = _get_access_context(user)
	if context["portal"]:
		return "1=0"
	if context["full_firm"]:
		return None
	if context["finance"] and not context["legal"]:
		return "1=0"

	table = "`tabLegal Document`"
	user_sql = frappe.db.escape(user)
	matter_scope = _build_matter_scope_clause("matter_ref", user, context, allow_finance=False)
	visible_doc_levels = _sql_values(LEGAL_INTERNAL_LEVELS)
	partner_level = frappe.db.escape(PARTNER_ONLY)

	return f"""
	(
		(
			{table}.matter is not null
			and exists(
				select 1
				from `tabMatter` matter_ref
				where matter_ref.name = {table}.matter
					and {matter_scope}
					and (
						coalesce({table}.confidentiality_level, '') in ({visible_doc_levels})
						or {table}.owner = {user_sql}
						or matter_ref.owner = {user_sql}
						or matter_ref.responsible_lawyer = {user_sql}
					)
					and coalesce({table}.confidentiality_level, '') != {partner_level}
			)
		)
		or (
			{table}.matter is null
			and {table}.owner = {user_sql}
			and coalesce({table}.confidentiality_level, '') != {partner_level}
		)
	)
	"""


def get_permission_query_conditions_for_fee_agreement(user=None):
	return _get_linked_query_conditions("Fee Agreement", user=user, allow_finance=True)


def get_permission_query_conditions_for_legal_service_entry(user=None):
	return _get_linked_query_conditions("Legal Service Entry", user=user, allow_finance=True)


def get_permission_query_conditions_for_case_notification_log(user=None):
	user = user or frappe.session.user
	context = _get_access_context(user)
	if context["portal"]:
		return "1=0"
	if context["full_firm"]:
		return None
	if not _has_doctype_permission("Case Notification Log", user, "read"):
		return "1=0"

	user_sql = frappe.db.escape(user)
	matter_scope = _build_matter_scope_clause("matter_ref", user, context, allow_finance=True)
	return f"""
	(
		`tabCase Notification Log`.recipient_user = {user_sql}
		or (
			`tabCase Notification Log`.matter is not null
			and exists(
				select 1
				from `tabMatter` matter_ref
				where matter_ref.name = `tabCase Notification Log`.matter
					and {matter_scope}
			)
		)
	)
	"""


def get_permission_query_conditions_for_portal_notification_log(user=None):
	user = user or frappe.session.user
	context = _get_access_context(user)
	if context["portal"]:
		return "1=0"
	if context["full_firm"]:
		return None
	if not _has_doctype_permission("Portal Notification Log", user, "read"):
		return "1=0"

	user_sql = frappe.db.escape(user)
	matter_scope = _build_matter_scope_clause("matter_ref", user, context, allow_finance=True)
	return f"""
	(
		(
			`tabPortal Notification Log`.matter is not null
			and exists(
				select 1
				from `tabMatter` matter_ref
				where matter_ref.name = `tabPortal Notification Log`.matter
					and {matter_scope}
			)
		)
		or (`tabPortal Notification Log`.matter is null and `tabPortal Notification Log`.owner = {user_sql})
	)
	"""


def get_permission_query_conditions_for_portal_share(user=None):
	user = user or frappe.session.user
	context = _get_access_context(user)
	if context["portal"]:
		return "1=0"
	if context["full_firm"]:
		return None
	if not _has_doctype_permission("Portal Share", user, "read"):
		return "1=0"

	user_sql = frappe.db.escape(user)
	matter_scope = _build_matter_scope_clause("matter_ref", user, context, allow_finance=True)
	return f"""
	(
		(
			`tabPortal Share`.matter is not null
			and exists(
				select 1
				from `tabMatter` matter_ref
				where matter_ref.name = `tabPortal Share`.matter
					and {matter_scope}
			)
		)
		or (`tabPortal Share`.matter is null and `tabPortal Share`.owner = {user_sql})
	)
	"""


def has_permission_for_matter(doc, user=None, permission_type=None):
	return _has_matter_permission(doc, user=user, permission_type=permission_type, allow_finance=True)


def has_permission_for_legal_track(doc, user=None, permission_type=None):
	return _has_linked_permission("Legal Track", doc, user=user, permission_type=permission_type)


def has_permission_for_case(doc, user=None, permission_type=None):
	return _has_linked_permission("Case", doc, user=user, permission_type=permission_type)


def has_permission_for_hearing(doc, user=None, permission_type=None):
	return _has_linked_permission("Hearing", doc, user=user, permission_type=permission_type)


def has_permission_for_procedural_event(doc, user=None, permission_type=None):
	return _has_linked_permission("Procedural Event", doc, user=user, permission_type=permission_type)


def has_permission_for_legal_document(doc, user=None, permission_type=None):
	user = user or frappe.session.user
	document = _coerce_doc("Legal Document", doc) if doc else None
	if not _has_doctype_permission("Legal Document", user, permission_type):
		return False
	if not document:
		return True

	context = _get_access_context(user)
	if context["full_firm"]:
		return True

	matter_details = _get_matter_security_context(document.matter)
	if not matter_details:
		return document.owner == user

	if not _can_access_matter_context(
		user,
		context,
		matter_details.get("owner"),
		matter_details.get("responsible_lawyer"),
		matter_details.get("confidentiality_level"),
		allow_finance=False,
	):
		return False

	document_level = document.confidentiality_level
	if document_level == PARTNER_ONLY:
		return context["partner"]
	if document_level in TEAM_ONLY_LEVELS:
		return document.owner == user or matter_details.get("owner") == user or matter_details.get("responsible_lawyer") == user
	if document_level == FINANCE_ONLY:
		return False
	return True


def has_permission_for_fee_agreement(doc, user=None, permission_type=None):
	return _has_linked_permission("Fee Agreement", doc, user=user, permission_type=permission_type, allow_finance=True)


def has_permission_for_legal_service_entry(doc, user=None, permission_type=None):
	return _has_linked_permission("Legal Service Entry", doc, user=user, permission_type=permission_type, allow_finance=True)


def has_permission_for_case_notification_log(doc, user=None, permission_type=None):
	user = user or frappe.session.user
	document = _coerce_doc("Case Notification Log", doc) if doc else None
	if not _has_doctype_permission("Case Notification Log", user, permission_type):
		return False
	if not document:
		return True

	if document.recipient_user == user:
		return True

	if not document.matter:
		return False

	return has_permission_for_matter(document.matter, user=user, permission_type="read")


def has_permission_for_portal_notification_log(doc, user=None, permission_type=None):
	user = user or frappe.session.user
	document = _coerce_doc("Portal Notification Log", doc) if doc else None
	if not _has_doctype_permission("Portal Notification Log", user, permission_type):
		return False
	if not document:
		return True

	if not document.matter:
		return document.owner == user

	return has_permission_for_matter(document.matter, user=user, permission_type="read")


def has_permission_for_portal_share(doc, user=None, permission_type=None):
	user = user or frappe.session.user
	document = _coerce_doc("Portal Share", doc) if doc else None
	if not _has_doctype_permission("Portal Share", user, permission_type):
		return False
	if not document:
		return True

	if not document.matter:
		return document.owner == user

	return has_permission_for_matter(document.matter, user=user, permission_type="read")


def _get_matter_query_conditions(user=None, allow_finance=False):
	user = user or frappe.session.user
	context = _get_access_context(user)
	if context["portal"]:
		return "1=0"
	if context["full_firm"]:
		return None

	return _build_matter_scope_clause("`tabMatter`", user, context, allow_finance=allow_finance)


def _get_linked_query_conditions(doctype, user=None, allow_finance=False):
	user = user or frappe.session.user
	context = _get_access_context(user)
	if context["portal"]:
		return "1=0"
	if context["full_firm"]:
		return None
	if not _has_doctype_permission(doctype, user, "read"):
		return "1=0"

	table = f"`tab{doctype}`"
	user_sql = frappe.db.escape(user)
	matter_scope = _build_matter_scope_clause("matter_ref", user, context, allow_finance=allow_finance)
	return f"""
	(
		(
			{table}.matter is not null
			and exists(
				select 1
				from `tabMatter` matter_ref
				where matter_ref.name = {table}.matter
					and {matter_scope}
			)
		)
		or ({table}.matter is null and {table}.owner = {user_sql})
	)
	"""


def _has_matter_permission(doc, user=None, permission_type=None, allow_finance=False):
	user = user or frappe.session.user
	document = _coerce_doc("Matter", doc) if doc else None
	if not _has_doctype_permission("Matter", user, permission_type):
		return False
	if not document:
		return True

	context = _get_access_context(user)
	return _can_access_matter_context(
		user,
		context,
		document.owner,
		document.responsible_lawyer,
		document.confidentiality_level,
		allow_finance=allow_finance,
	)


def _has_linked_permission(doctype, doc, user=None, permission_type=None, allow_finance=False):
	user = user or frappe.session.user
	document = _coerce_doc(doctype, doc) if doc else None
	if not _has_doctype_permission(doctype, user, permission_type):
		return False
	if not document:
		return True

	matter_name = getattr(document, "matter", None)
	if not matter_name:
		return document.owner == user

	matter_details = _get_matter_security_context(matter_name)
	if not matter_details:
		return False

	context = _get_access_context(user)
	return _can_access_matter_context(
		user,
		context,
		matter_details.get("owner"),
		matter_details.get("responsible_lawyer"),
		matter_details.get("confidentiality_level"),
		allow_finance=allow_finance,
	)


def _has_doctype_permission(doctype, user, permission_type):
	context = _get_access_context(user)
	if context["portal"]:
		return False
	if context["full_firm"]:
		return True

	if doctype == "Matter":
		if permission_type in READ_TYPES:
			return context["legal"] or context["finance"]
		return context["legal"]

	if doctype in LEGAL_DOCTYPES:
		return context["legal"]

	if doctype in FINANCE_DOCTYPES:
		return context["legal"] or context["finance"]

	if doctype == "Case Notification Log":
		return context["legal"] or context["finance"]

	if doctype == "Portal Notification Log":
		return context["legal"] or context["finance"]

	if doctype == "Portal Share":
		return context["legal"] or context["finance"]

	return False


def _can_access_matter_context(user, context, owner, responsible_lawyer, confidentiality_level, allow_finance=False):
	if context["portal"]:
		return False
	if context["full_firm"]:
		return True
	if owner == user or responsible_lawyer == user:
		return True
	if confidentiality_level == PARTNER_ONLY:
		return context["partner"]
	if confidentiality_level == FINANCE_ONLY:
		return allow_finance and context["finance"]
	if confidentiality_level in TEAM_ONLY_LEVELS:
		return False
	if confidentiality_level in LEGAL_INTERNAL_LEVELS:
		return context["legal"] or (allow_finance and context["finance"])
	return False


def _build_matter_scope_clause(alias, user, context, allow_finance=False):
	user_sql = frappe.db.escape(user)
	clauses = [
		f"{alias}.owner = {user_sql}",
		f"{alias}.responsible_lawyer = {user_sql}",
	]
	if context["legal"]:
		clauses.append(f"coalesce({alias}.confidentiality_level, '') in ({_sql_values(LEGAL_INTERNAL_LEVELS)})")
	if allow_finance and context["finance"]:
		clauses.append(f"coalesce({alias}.confidentiality_level, '') in ({_sql_values(FINANCE_VISIBLE_LEVELS)})")
	return f"({' or '.join(sorted(set(clauses)))})"


def _get_access_context(user):
	roles = set(frappe.get_roles(user))
	is_website_user = user == "Guest"
	if user != "Guest":
		is_website_user = frappe.db.get_value("User", user, "user_type") == "Website User"

	full_firm = user == "Administrator" or bool(roles & FULL_FIRM_ROLES)
	partner = full_firm or bool(roles & PARTNER_ROLES)
	legal = full_firm or bool(roles & LEGAL_ACCESS_ROLES)
	finance = full_firm or bool(roles & FINANCE_ACCESS_ROLES)
	portal = (not full_firm) and (
		user == "Guest" or is_website_user or bool(roles & PORTAL_ROLES) or "Portal User" in roles
	)
	return {
		"roles": roles,
		"full_firm": full_firm,
		"partner": partner,
		"legal": legal,
		"finance": finance,
		"portal": portal,
	}


def _get_matter_security_context(matter_name):
	if not matter_name:
		return None

	return frappe.db.get_value(
		"Matter",
		matter_name,
		["owner", "responsible_lawyer", "confidentiality_level"],
		as_dict=True,
	)


def _coerce_doc(doctype, doc):
	if hasattr(doc, "doctype"):
		return doc
	if isinstance(doc, str):
		return frappe.get_doc(doctype, doc)
	return None


def _sql_values(values):
	return ", ".join(frappe.db.escape(value or "") for value in values)
