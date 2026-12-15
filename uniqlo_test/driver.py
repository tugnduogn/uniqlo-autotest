from appium import webdriver
from appium.options.android import UiAutomator2Options


def create_driver(settings):
    options = UiAutomator2Options().load_capabilities({
        "platformName": "Android",
        "appium:automationName": "UiAutomator2",
        "appium:deviceName": settings.device_name,
        "appium:appPackage": settings.app_package,
        "appium:appWaitActivity": "*",
        "appium:appWaitDuration": 30000,
        "appium:noReset": True,
        # The on-screen keyboard covers the form buttons; Appium restores it afterwards.
        "appium:hideKeyboard": True,
    })
    return webdriver.Remote(settings.appium_url, options=options)
