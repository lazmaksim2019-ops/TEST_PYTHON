import pytest


def pytest_collection_modifyitems(items):
    for item in items:
        if not any(marker.name == "django_db" for marker in item.iter_markers()):
            item.add_marker(pytest.mark.django_db(transaction=True))
