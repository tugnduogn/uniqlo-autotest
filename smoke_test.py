from appium import webdriver
from appium.options.android import UiAutomator2Options

APPIUM_URL = "http://127.0.0.1:4723"
APP_PACKAGE = "com.uniqlo.vn.catalogue"

options = UiAutomator2Options().load_capabilities({
    "platformName": "Android",
    "appium:automationName": "UiAutomator2",
    "appium:deviceName": "Android Emulator",
    "appium:appPackage": APP_PACKAGE,
    "appium:appWaitActivity": "*",
    "appium:appWaitDuration": 30000,
    # HomeActivity không được phép khởi chạy trực tiếp; để driver dùng launcher.
    "appium:noReset": True,
})

driver = webdriver.Remote(APPIUM_URL, options=options)

try:
    driver.implicitly_wait(10)
    print("Package đang mở:", driver.current_package)
    print("Activity hiện tại:", driver.current_activity)

    page_source = driver.page_source
    print(page_source[:5000])
    assert page_source.strip(), "Không đọc được giao diện app"
    assert driver.current_package == APP_PACKAGE, (
        f"App đang mở không đúng package: {driver.current_package}"
    )
    print("SMOKE TEST PASSED")
finally:
    driver.quit()
