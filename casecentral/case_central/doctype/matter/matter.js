// Copyright (c) 2022, 4C Solutions and contributors
// For license information, please see license.txt

frappe.ui.form.on('Matter', {
	refresh(frm) {
		frm.set_query('service_type', () => {
			if (frm.doc.matter_type) {
				return {
					filters: {
						matter_type: frm.doc.matter_type,
					},
				};
			}

			frappe.msgprint({
				title: __('Alert'),
				indicator: 'red',
				message: __('Select the matter classification before choosing a legal service type.'),
			});
		});

		frm.set_query('service', () => {
			if (frm.doc.service_type) {
				return {
					filters: {
						service_type: frm.doc.service_type,
					},
				};
			}

			frappe.msgprint({
				title: __('Alert'),
				indicator: 'red',
				message: __('Select the legal service type before choosing the legal service.'),
			});
		});

		frm.set_query('responsible_lawyer', () => ({
			filters: {
				enabled: 1,
				user_type: 'System User',
			},
		}));

		if (frm.doc.customer && frm.doc.customer === frm.doc.referred_by) {
			frm.set_value('referred_by', '');
		}

		update_matter_dashboard(frm);
	},

	customer(frm) {
		if (frm.doc.customer && frm.doc.customer === frm.doc.referred_by) {
			frm.set_value('referred_by', '');
		}
		set_matter_title_if_empty(frm);
	},

	file_type(frm) {
		set_matter_title_if_empty(frm);
	},

	service(frm) {
		set_matter_title_if_empty(frm);
	},
});

function set_matter_title_if_empty(frm) {
	if (frm.doc.matter_title) {
		return;
	}

	const parts = [];
	if (frm.doc.file_type) {
		parts.push(frm.doc.file_type);
	} else if (frm.doc.service) {
		parts.push(frm.doc.service);
	}

	if (frm.doc.customer_name || frm.doc.customer) {
		parts.push(frm.doc.customer_name || frm.doc.customer);
	}

	if (parts.length) {
		frm.set_value('matter_title', parts.join(' - '));
	}
}

function update_matter_dashboard(frm) {
	if (!frm.doc.customer) {
		return;
	}

	frappe.call({
		method: 'get_billing_info',
		doc: frm.doc,
		callback(r) {
			if (!r.message) {
				return;
			}

			const billing = r.message;
			const totalBilling = format_currency(billing.total_billing, billing.currency);
			const totalUnpaid = format_currency(billing.total_unpaid, billing.currency);
			const totalCollected = format_currency(
				Math.max((billing.total_billing || 0) - (billing.total_unpaid || 0), 0),
				billing.currency
			);

			frm.dashboard.stats_area_row.empty();
			frm.dashboard.add_indicator(__('Total Fees: {0}', [totalBilling]), 'blue');
			frm.dashboard.add_indicator(__('Total Collected: {0}', [totalCollected]), 'green');
			frm.dashboard.add_indicator(__('Outstanding: {0}', [totalUnpaid]), 'orange');
		},
	});
}
