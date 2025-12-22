from selenium import webdriver

def test_device_responsiveness():
    mobile_driver = webdriver.Chrome(executable_path='path/to/mobile/chromedriver')
    laptop_driver = webdriver.Chrome(executable_path='path/to/laptop/chromedriver')

    mobile_driver.get('http://yourappurl.com')
    assert mobile_driver.title == 'Expected Mobile Title'

    laptop_driver.get('http://yourappurl.com')
    assert laptop_driver.title == 'Expected Laptop Title'

    mobile_driver.quit()
    laptop_driver.quit()