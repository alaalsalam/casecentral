from casecentral.portal_pages import build_portal_page_context


def get_context(context):
	build_portal_page_context(
		context,
		title="My Documents",
		active_tab="documents",
		payload_key="page_payload",
	)
