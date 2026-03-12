frappe.provide('dal_hospitality');

dal_hospitality.apply_property_filters = function(frm, options = {}) {
  const property_field = options.property_field || 'property';
  const property = frm.doc[property_field];
  const setLink = (fieldname, doctype, extra = {}) => {
    if (!frm.fields_dict[fieldname]) return;
    frm.set_query(fieldname, () => ({ filters: Object.assign({}, extra, property ? { property } : {}) }));
  };
  setLink('room', 'Room');
  setLink('current_room', 'Room');
  setLink('from_room', 'Room');
  setLink('to_room', 'Room');
  setLink('room_type', 'Room Type');
  setLink('primary_room_type', 'Room Type');
  setLink('reservation', 'Reservation');
  setLink('guest_stay', 'Guest Stay');
  setLink('folio', 'Guest Folio');
  setLink('guest_folio', 'Guest Folio');
  setLink('rate_plan', 'Rate Plan');
  setLink('package', 'Banquet Package');
};

dal_hospitality.set_reservation_room_queries = function(frm) {
  if (!frm.fields_dict.room_details) return;
  frm.set_query('room_type', 'room_details', () => ({ filters: frm.doc.property ? { property: frm.doc.property } : {} }));
  frm.set_query('assigned_room', 'room_details', (doc, cdt, cdn) => {
    const row = locals[cdt][cdn];
    const filters = {};
    if (frm.doc.property) filters.property = frm.doc.property;
    if (row.room_type) filters.room_type = row.room_type;
    return { filters };
  });
  frm.set_query('rate_plan', 'room_details', (doc, cdt, cdn) => {
    const row = locals[cdt][cdn];
    const filters = {};
    if (frm.doc.property) filters.property = frm.doc.property;
    if (row.room_type) filters.room_type = row.room_type;
    return { filters };
  });
};

frappe.ui.form.on('Reservation', {
  setup(frm) {
    dal_hospitality.apply_property_filters(frm);
    dal_hospitality.set_reservation_room_queries(frm);
    frm.set_query('corporate_account', () => ({ filters: { status: 'Active' } }));
    frm.set_query('travel_agent_contract', () => ({ filters: { status: ['!=', 'Expired'] } }));
  },
  property(frm) { dal_hospitality.apply_property_filters(frm); dal_hospitality.set_reservation_room_queries(frm); },
  customer(frm) { if (!frm.doc.bill_to_customer && frm.doc.customer) frm.set_value('bill_to_customer', frm.doc.customer); },
});

frappe.ui.form.on('Guest Stay', {
  setup(frm) { dal_hospitality.apply_property_filters(frm); },
  property(frm) { dal_hospitality.apply_property_filters(frm); },
  reservation(frm) {
    if (!frm.doc.reservation) return;
    frappe.call({ method: 'dal_hospitality.front_desk.api.get_reservation_context', args: { reservation_name: frm.doc.reservation }, callback(r) {
      const d = r.message && r.message.reservation;
      if (!d) return;
      frm.set_value('property', d.property);
      frm.set_value('company', d.company);
      frm.set_value('primary_guest', d.customer);
    }});
  }
});

frappe.ui.form.on('Guest Folio', {
  setup(frm) { dal_hospitality.apply_property_filters(frm); },
  guest_stay(frm) {
    if (!frm.doc.guest_stay) return;
    frappe.call({ method: 'dal_hospitality.front_desk.api.get_stay_context', args: { stay_name: frm.doc.guest_stay }, callback(r) {
      const stay = r.message && r.message.stay;
      if (!stay) return;
      frm.set_value('property', stay.property);
      frm.set_value('company', frm.doc.company || null);
      frm.set_value('reservation', stay.reservation);
      frm.set_value('room', stay.current_room);
    }});
  }
});

frappe.ui.form.on('Room Move', { setup(frm) { dal_hospitality.apply_property_filters(frm); }, property(frm) { dal_hospitality.apply_property_filters(frm); } });
frappe.ui.form.on('Housekeeping Task', { setup(frm) { dal_hospitality.apply_property_filters(frm); }, property(frm) { dal_hospitality.apply_property_filters(frm); } });
frappe.ui.form.on('Maintenance Ticket', { setup(frm) { dal_hospitality.apply_property_filters(frm); }, property(frm) { dal_hospitality.apply_property_filters(frm); } });
frappe.ui.form.on('Laundry Ticket', { setup(frm) { dal_hospitality.apply_property_filters(frm); }, property(frm) { dal_hospitality.apply_property_filters(frm); } });
frappe.ui.form.on('Minibar Consumption', { setup(frm) { dal_hospitality.apply_property_filters(frm); }, property(frm) { dal_hospitality.apply_property_filters(frm); } });
frappe.ui.form.on('Service Request', { setup(frm) { dal_hospitality.apply_property_filters(frm); }, property(frm) { dal_hospitality.apply_property_filters(frm); } });
frappe.ui.form.on('Transport Booking', { setup(frm) { dal_hospitality.apply_property_filters(frm); }, property(frm) { dal_hospitality.apply_property_filters(frm); } });
frappe.ui.form.on('Banquet Booking', { setup(frm) { dal_hospitality.apply_property_filters(frm); }, property(frm) { dal_hospitality.apply_property_filters(frm); } });
