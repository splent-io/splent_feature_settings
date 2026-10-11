"""The settings pages open with the admin panel's page heading.

The dashboard, Users and My account use a large bold heading; the settings
pages used a smaller one, so the panel changed hierarchy from one page to
the next.
"""

import re

import pytest

auth_models = pytest.importorskip("splent_io.splent_feature_auth.models")
from splent_framework.db import db  # noqa: E402


def _admin(test_client, test_app):
    with test_app.app_context():
        db.session.add(
            auth_models.User(
                email="headings@example.com",
                password="secret12",
                role="admin",
                active=True,
            )
        )
        db.session.commit()
    test_client.post(
        "/login", data={"email": "headings@example.com", "password": "secret12"}
    )
    return test_client


@pytest.mark.usefixtures("in_english")
def test_the_index_heading_is_the_dashboards(test_client, test_app):
    html = _admin(test_client, test_app).get("/admin/settings").get_data(as_text=True)

    assert '<h1 class="h2 mb-0"><b>Settings</b></h1>' in html
    assert html.count("<h1") == 1


def test_a_feature_page_heading_is_the_dashboards(test_client, test_app):
    client = _admin(test_client, test_app)
    index = client.get("/admin/settings").get_data(as_text=True)
    pages = re.findall(r'href="(/admin/settings/[^"/]+)"', index)
    if not pages:
        pytest.skip("the product installs no feature with settings")
    html = client.get(pages[0]).get_data(as_text=True)

    assert '<h1 class="h2 mb-0"><b>' in html
    assert html.count("<h1") == 1
