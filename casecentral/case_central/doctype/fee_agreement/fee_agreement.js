frappe.ui.form.on("Fee Agreement", {
	refresh(frm) {
		frm.set_query("legal_track", () => {
			if (!frm.doc.matter) {
				return;
			}

			return {
				filters: { matter: frm.doc.matter },
			};
		});
	},
});
