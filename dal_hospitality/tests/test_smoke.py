try:
    import frappe
except Exception:  # pragma: no cover
    frappe = None


def test_package_importable():
    import dal_hospitality
    assert dal_hospitality.__version__
