# dal_hospitality

ERPNext/Frappe hospitality app repository for hotel and restaurant operations with POS Awesome integration foundation.

## Repository layout
This ZIP is structured to be uploaded directly to GitHub as the repository root.

Top level contains:
- `setup.py`
- `pyproject.toml`
- `MANIFEST.in`
- `requirements.txt`
- `dal_hospitality/`
- `README.md`
- `LICENSE`
- `.gitignore`

## GitHub upload
Extract this ZIP, open the extracted folder, and upload **all files inside it** to a new GitHub repository.

## Bench install
After the repository is on GitHub:

```bash
cd ~/frappe-bench
bench get-app https://github.com/<your-user>/<your-repo>.git
bench --site <your-site> install-app dal_hospitality
bench --site <your-site> migrate
bench clear-cache
bench build
```

## Important note
This is a custom app codebase and foundation repository. It is not a verified zero-touch finished enterprise hotel product. It still requires real implementation, validation, and UAT before production use.
