# DAL Hospitality

Enterprise-grade Hotel + Restaurant Management custom app for ERPNext with POS Awesome integration.

## Current repo state
This repository is a **serious custom app foundation with working core hospitality logic**, not a marketing mockup.

Included now:
- hospitality master data DocTypes
- reservation and pricing service layer
- room availability service
- check-in and check-out APIs
- guest stay + folio orchestration
- folio charge/payment posting logic
- POS room-charge posting bridge
- housekeeping and maintenance status events
- night audit preview/run API
- scheduled operational tasks scaffold

Still required before production go-live:
- complete permissions matrix in the site
- full workflow records exported as fixtures
- all dashboards and script reports
- complete print formats
- exhaustive POS Awesome field mapping by your live setup
- UAT, finance validation, performance tuning, and deployment hardening

## Install
```bash
bench get-app /path/to/dal_hospitality
bench --site yoursite install-app dal_hospitality
bench --site yoursite migrate
```

## Main APIs
- `dal_hospitality.front_desk.api.availability`
- `dal_hospitality.front_desk.api.create_walkin`
- `dal_hospitality.front_desk.api.check_in`
- `dal_hospitality.front_desk.api.check_out`
- `dal_hospitality.front_desk.api.move_room`
- `dal_hospitality.front_desk.api.post_manual_charge`
- `dal_hospitality.audit_controls.api.preview_night_audit`
- `dal_hospitality.audit_controls.api.run_night_audit`

## Recommended next build order
1. create site fixtures for workflows and roles
2. map POS Awesome fields from live environment
3. complete billing invoice generation layer
4. complete dashboards and reports
5. UAT property by property
