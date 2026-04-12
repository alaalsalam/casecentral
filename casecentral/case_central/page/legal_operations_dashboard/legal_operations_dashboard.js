frappe.pages["legal-operations-dashboard"].on_page_load = function (wrapper) {
	new casecentral.LegalOperationsDashboard(wrapper);
};

frappe.provide("casecentral");

casecentral.LegalOperationsDashboard = class LegalOperationsDashboard {
	constructor(wrapper) {
		this.wrapper = wrapper;
		this.page = frappe.ui.make_app_page({
			parent: wrapper,
			title: __("Operations Dashboards"),
			single_column: true,
		});
		this.page.main.addClass("casecentral-dashboard-page");
		this.render_shell();
		this.load();
	}

	render_shell() {
		this.page.set_primary_action(__("Refresh"), () => this.load());
		this.page.body.html(`
			<div class="casecentral-dashboard">
				<div class="casecentral-dashboard__hero">
					<div>
						<div class="casecentral-dashboard__eyebrow">${__("Role-based daily operations")}</div>
						<h2 class="casecentral-dashboard__title">${__("Loading...")}</h2>
						<p class="casecentral-dashboard__subtitle"></p>
					</div>
					<div class="casecentral-dashboard__actions"></div>
				</div>
				<div class="casecentral-dashboard__fallbacks"></div>
				<div class="casecentral-dashboard__cards"></div>
				<div class="casecentral-dashboard__tables"></div>
			</div>
		`);
		this.inject_styles();
	}

	inject_styles() {
		if ($("#casecentral-dashboard-styles").length) return;
		$(`<style id="casecentral-dashboard-styles">
			.casecentral-dashboard { display:flex; flex-direction:column; gap:20px; padding:8px 4px 24px; }
			.casecentral-dashboard__hero { display:flex; gap:16px; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; padding:20px; border-radius:18px; background:linear-gradient(135deg,#f4efe7 0%,#f9f7f2 45%,#ece4d8 100%); border:1px solid #e0d6c8; }
			.casecentral-dashboard__eyebrow { font-size:12px; letter-spacing:.08em; color:#8a7259; text-transform:uppercase; margin-bottom:8px; }
			.casecentral-dashboard__title { margin:0 0 6px; font-size:30px; color:#2f261d; }
			.casecentral-dashboard__subtitle { margin:0; color:#6e5a47; max-width:780px; }
			.casecentral-dashboard__actions { display:flex; gap:8px; flex-wrap:wrap; }
			.casecentral-dashboard__cards { display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:14px; }
			.casecentral-dashboard__card { background:#fff; border:1px solid #e6dfd4; border-radius:16px; padding:18px; box-shadow:0 8px 22px rgba(74,52,24,.06); display:flex; flex-direction:column; gap:8px; min-height:160px; }
			.casecentral-dashboard__card-title { font-size:15px; color:#5f4a35; }
			.casecentral-dashboard__card-value { font-size:34px; font-weight:700; color:#1f1a15; line-height:1; }
			.casecentral-dashboard__card-desc { font-size:13px; color:#72614f; min-height:42px; }
			.casecentral-dashboard__tables { display:grid; grid-template-columns:repeat(auto-fit,minmax(320px,1fr)); gap:16px; }
			.casecentral-dashboard__panel { background:#fff; border:1px solid #e6dfd4; border-radius:16px; overflow:hidden; }
			.casecentral-dashboard__panel-header { padding:16px 18px; border-bottom:1px solid #eee5d9; font-weight:700; color:#2f261d; background:#fbf8f4; }
			.casecentral-dashboard__table { width:100%; border-collapse:collapse; }
			.casecentral-dashboard__table th, .casecentral-dashboard__table td { padding:12px 14px; border-bottom:1px solid #f0e8dc; text-align:start; font-size:13px; vertical-align:top; }
			.casecentral-dashboard__table th { color:#7b6751; font-weight:600; background:#fffdf9; }
			.casecentral-dashboard__empty { padding:18px; color:#8b7966; font-size:13px; }
			.casecentral-dashboard__notice { padding:12px 14px; border:1px solid #ead9bf; border-radius:12px; background:#fff7e7; color:#7a603d; font-size:13px; }
			.casecentral-dashboard__fallbacks { display:flex; flex-direction:column; gap:10px; }
			.casecentral-dashboard__link { color:#8a5a1d; font-weight:600; cursor:pointer; text-decoration:none; }
			.casecentral-dashboard__meta { color:#7e6d5c; font-size:12px; }
			@media (max-width: 768px) {
				.casecentral-dashboard__title { font-size:24px; }
				.casecentral-dashboard__hero { padding:16px; }
			}
		</style>`).appendTo("head");
	}

	async load() {
		this.page.set_indicator(__("Loading"), "orange");
		const response = await frappe.call({
			method: "casecentral.dashboard_api.get_dashboard_payload",
			freeze: true,
			freeze_message: __("Preparing operations dashboard..."),
		});
		this.payload = response.message || {};
		this.render();
		this.page.set_indicator(__("Ready"), "green");
	}

	render() {
		this.page.set_title(this.payload.title || __("Operations Dashboards"));
		this.wrapper.find(".casecentral-dashboard__title").text(this.payload.title || __("Operations Dashboards"));
		this.wrapper.find(".casecentral-dashboard__subtitle").text(this.payload.subtitle || "");
		this.render_actions();
		this.render_fallbacks();
		this.render_cards();
		this.render_tables();
	}

	render_actions() {
		const actions = this.payload.actions || [];
		const container = this.wrapper.find(".casecentral-dashboard__actions").empty();
		actions.forEach((action) => {
			const button = $(`<button class="btn btn-default btn-sm">${frappe.utils.escape_html(action.label)}</button>`);
			button.on("click", () => this.open_route(action.route, action.route_options));
			container.append(button);
		});
	}

	render_fallbacks() {
		const fallbacks = this.payload.fallbacks || [];
		const container = this.wrapper.find(".casecentral-dashboard__fallbacks").empty();
		fallbacks.forEach((message) => {
			container.append(`<div class="casecentral-dashboard__notice">${frappe.utils.escape_html(message)}</div>`);
		});
	}

	render_cards() {
		const container = this.wrapper.find(".casecentral-dashboard__cards").empty();
		(this.payload.cards || []).forEach((item) => {
			const value = item.value === undefined || item.value === null ? "0" : item.value;
			const card = $(`
				<div class="casecentral-dashboard__card">
					<div class="casecentral-dashboard__card-title">${frappe.utils.escape_html(item.title)}</div>
					<div class="casecentral-dashboard__card-value">${frappe.utils.escape_html(String(value))}</div>
					<div class="casecentral-dashboard__card-desc">${frappe.utils.escape_html(item.description || "")}</div>
					<div><a class="casecentral-dashboard__link">${__("View Details")}</a></div>
				</div>
			`);
			card.find(".casecentral-dashboard__link").on("click", () => this.open_route(item.route?.route, item.route?.route_options));
			container.append(card);
		});
	}

	render_tables() {
		const container = this.wrapper.find(".casecentral-dashboard__tables").empty();
		(this.payload.tables || []).forEach((panel) => {
			const wrapper = $(`<div class="casecentral-dashboard__panel"><div class="casecentral-dashboard__panel-header">${frappe.utils.escape_html(panel.title)}</div></div>`);
			if (!panel.rows || !panel.rows.length) {
				wrapper.append(`<div class="casecentral-dashboard__empty">${__("There is not enough data for this section yet.")}</div>`);
				container.append(wrapper);
				return;
			}

			const table = $('<table class="casecentral-dashboard__table"></table>');
			const head = $("<thead><tr></tr></thead>");
			head.find("tr").append(`<th>${__("Item")}</th>`);
			(panel.columns || []).forEach((label) => head.find("tr").append(`<th>${frappe.utils.escape_html(label)}</th>`));
			table.append(head);

			const body = $("<tbody></tbody>");
			panel.rows.forEach((row) => {
				const tr = $("<tr></tr>");
				const titleCell = $(`<td><a class="casecentral-dashboard__link">${frappe.utils.escape_html(row.title || "")}</a></td>`);
				titleCell.find("a").on("click", () => {
					if (row.route?.route) this.open_route(row.route.route, row.route.route_options);
				});
				tr.append(titleCell);
				(row.values || []).forEach((value) => tr.append(`<td>${frappe.utils.escape_html(value == null ? "" : String(value))}</td>`));
				body.append(tr);
			});
			table.append(body);
			wrapper.append(table);
			container.append(wrapper);
		});
	}

	open_route(route, route_options) {
		if (!route) return;
		frappe.route_options = route_options || null;
		frappe.set_route(...route);
	}
};
