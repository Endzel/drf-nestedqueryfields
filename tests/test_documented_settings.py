"""
Tests that the settings shown in the FAQ work when copied as they are.
"""
import re
from pathlib import Path

from django.test import override_settings
from rest_framework.test import APIClient

from tests.utils import decode_content

FAQ = Path(__file__).parent.parent / "docs" / "faq.rst"


def test_settings_from_the_faq():
    documented = dict(
        re.findall(r"^\s+(DRF_\w+) = '(.+)'$", FAQ.read_text("utf-8"), re.MULTILINE)
    )
    assert set(documented) == {
        "DRF_NESTEDQUERYFIELDS_INCLUDE_ARG_NAME",
        "DRF_NESTEDQUERYFIELDS_EXCLUDE_ARG_NAME",
        "DRF_NESTEDQUERYFIELDS_DELIMITER",
    }

    include = documented["DRF_NESTEDQUERYFIELDS_INCLUDE_ARG_NAME"]
    exclude = documented["DRF_NESTEDQUERYFIELDS_EXCLUDE_ARG_NAME"]
    fields = documented["DRF_NESTEDQUERYFIELDS_DELIMITER"].join(["line", "episode"])
    with override_settings(**documented):
        included = APIClient().get(f"/quotes/parrot/?{include}={fields}")
        excluded = APIClient().get(f"/quotes/parrot/?{exclude}={fields}")
    assert decode_content(included) == {"line": "Did I stutter?", "episode": "4x07"}
    assert decode_content(excluded) == {"character": "Stanley Hudson"}
