import os, json, frappe

def execute():
    workspace_files = []
    root_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    for root, _, files in os.walk(root_dir):
        if "/workspace/" not in root.replace('\\','/'): continue
        for file in files:
            if file.endswith('.json'): workspace_files.append(os.path.join(root, file))
    for path in workspace_files:
        payload = json.load(open(path, 'r', encoding='utf-8')); payload['doctype'] = 'Workspace'
        name = payload.get('name')
        if not name: continue
        doc = frappe.get_doc('Workspace', name) if frappe.db.exists('Workspace', name) else frappe.get_doc(payload)
        doc.update(payload); doc.flags.ignore_mandatory = True; doc.save(ignore_permissions=True)
    frappe.clear_cache()
