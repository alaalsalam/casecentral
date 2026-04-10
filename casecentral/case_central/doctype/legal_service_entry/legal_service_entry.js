// Copyright (c) 2023, 4C Solutions and contributors
// For license information, please see license.txt

frappe.ui.form.on('Legal Service Entry', {
	refresh: function(frm) {
		if(frm.doc.invoiced) {
			frm.disable_save();
		}

		frm.set_query('legal_track', () => {
			if (frm.doc.matter) {
				return {
					filters: { matter: frm.doc.matter }
				};
			}
		});

		frm.set_query('fee_agreement', () => {
			if (frm.doc.matter) {
				return {
					filters: { matter: frm.doc.matter }
				};
			}
		});
	},
	case: function(frm) {
		if (frm.doc.case && !frm.doc.matter) {
			frappe.db.get_value('Case', frm.doc.case, ['matter', 'legal_track']).then(({ message }) => {
				if (!message) return;
				if (message.matter) {
					frm.set_value('matter', message.matter);
				}
				if (message.legal_track && !frm.doc.legal_track) {
					frm.set_value('legal_track', message.legal_track);
				}
			});
		}
	}
});
