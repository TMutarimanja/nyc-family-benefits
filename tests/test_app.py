import pytest
from selenium import webdriver

@pytest.fixture(params=["mobile", "laptop"])
def driver(request):
    if request.param == "mobile":
        options = webdriver.ChromeOptions()
        options.add_argument("--window-size=375,812")
        driver = webdriver.Chrome(options=options)
    else:
        driver = webdriver.Chrome()
    yield driver
    driver.quit()

def test_app_functionality(driver):
    driver.get("http://localhost:8000")
    assert "Your App Title" in driver.title
    assert driver.find_element_by_id("some-element-id").is_displayed()