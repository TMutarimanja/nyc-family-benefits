"""Check that every main page loads."""
from app import create_app


def test_main_pages_load():
    client = create_app().test_client()
    for url in ["/", "/benefits/screener", "/tools/childcare-calculator", "/faq"]:
        assert client.get(url).status_code == 200, url
