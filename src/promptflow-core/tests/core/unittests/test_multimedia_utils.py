from unittest.mock import MagicMock, patch

import pytest
import requests

from promptflow._utils._errors import InvalidImageInput
from promptflow._utils.multimedia_utils import ImageProcessor


def test_create_image_from_url_resolves_relative_redirect():
    seen_urls = []

    def fake_get(url, hooks=None):
        redirect_resp = MagicMock(spec=requests.Response)
        redirect_resp.is_redirect = True
        redirect_resp.url = url
        redirect_resp.headers = {"Location": "/final.png"}
        hooks_list = hooks["response"] if isinstance(hooks["response"], list) else [hooks["response"]]
        for hook in hooks_list:
            hook(redirect_resp)

        final_resp = MagicMock(spec=requests.Response)
        final_resp.is_redirect = False
        final_resp.status_code = 200
        final_resp.content = b"\x89PNG\r\n\x1a\n"
        return final_resp

    with (
        patch("promptflow._utils.multimedia_utils.AntiSSRF.validate_url", side_effect=lambda u: seen_urls.append(u)),
        patch("promptflow._utils.multimedia_utils.requests.get", side_effect=fake_get),
    ):
        image = ImageProcessor.create_image_from_url("https://example.com/start.png")

    assert image is not None
    assert seen_urls == ["https://example.com/start.png", "https://example.com/final.png"]


def test_create_image_from_url_still_blocks_ssrf_redirect():
    def fake_get(url, hooks=None):
        redirect_resp = MagicMock(spec=requests.Response)
        redirect_resp.is_redirect = True
        redirect_resp.url = url
        redirect_resp.headers = {"Location": "http://169.254.169.254/latest/meta-data/"}
        hooks_list = hooks["response"] if isinstance(hooks["response"], list) else [hooks["response"]]
        for hook in hooks_list:
            hook(redirect_resp)
        return redirect_resp

    with (
        patch("socket.getaddrinfo", return_value=[(2, 1, 6, "", ("93.184.216.34", 0))]),
        patch("promptflow._utils.multimedia_utils.requests.get", side_effect=fake_get),
    ):
        with pytest.raises(InvalidImageInput):
            ImageProcessor.create_image_from_url("https://example.com/start.png")
