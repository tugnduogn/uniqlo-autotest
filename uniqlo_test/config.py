import os
from dataclasses import dataclass, field

from dotenv import load_dotenv

load_dotenv()

DEFAULT_LABELS = {
    "ACCOUNT": "Thành viên / Lịch sử mua hàng",
    "PROFILE": "Hồ sơ",
    "LOGIN": "ĐĂNG NHẬP",
    "USERNAME_FIELD": "email-input",
    "PASSWORD_FIELD": "password-input",
    "LOGIN_SUBMIT": "ĐĂNG NHẬP",
    "SIGNED_IN_MARKER": "Đăng xuất",
    "LOGOUT": "Đăng xuất",
    "LOGOUT_CONFIRM": "ĐĂNG XUẤT",
    "LOGIN_ERROR": "",
    "EMAIL_REQUIRED_ERROR": "",
    "PASSWORD_REQUIRED_ERROR": "",
    "BOTH_REQUIRED_ERROR": "",
    "EMAIL_FORMAT_ERROR": "",
    "PASSWORD_TOGGLE": "Lượt xem",
    "PASSWORD_TOGGLE_AFTER_SHOW": "Ẩn",
    "NETWORK_ERROR": "",
    "FORGOT_PASSWORD": "Quên mật khẩu của bạn?",
    "FORGOT_PASSWORD_SCREEN": "",
    "REGISTER": "TẠO TÀI KHOẢN",
    "REGISTER_SCREEN": "",
}


def required(name):
    value = os.getenv(name, "").strip()
    if not value:
        raise ValueError(f"Missing {name}; set it in the local .env file.")
    return value


def validate_required_settings():
    required_names = [
        "UNIQLO_USERNAME",
        "UNIQLO_PASSWORD",
    ]
    missing = [
        name for name in required_names
        if not os.getenv(name, "").strip()
    ]
    if missing:
        joined = ", ".join(missing)
        raise ValueError(
            "Missing required settings in local .env: "
            f"{joined}. Use .env.example as the key list."
        )


@dataclass(frozen=True)
class Settings:
    appium_url: str
    app_package: str
    device_name: str
    timeout: int
    email: str = field(repr=False)
    password: str = field(repr=False)
    wrong_password: str = field(repr=False)
    case_changed_password: str = field(repr=False)
    expected_account_name: str
    unknown_email: str = field(repr=False)

    @classmethod
    def from_env(cls):
        validate_required_settings()
        password = required("UNIQLO_PASSWORD")
        wrong_password = os.getenv(
            "UNIQLO_WRONG_PASSWORD", f"{password}__wrong"
        ).strip()
        case_changed_password = os.getenv(
            "UNIQLO_CASE_CHANGED_PASSWORD", ""
        ).strip()
        if not case_changed_password:
            swapped_case = password.swapcase()
            case_changed_password = (
                swapped_case if swapped_case != password else wrong_password
            )
        return cls(
            appium_url=os.getenv("APPIUM_URL", "http://127.0.0.1:4723").strip(),
            app_package=os.getenv("APP_PACKAGE", "com.uniqlo.vn.catalogue").strip(),
            device_name=os.getenv("ANDROID_DEVICE_NAME", "Android Emulator").strip(),
            timeout=int(os.getenv("WAIT_TIMEOUT_SECONDS", "15")),
            email=required("UNIQLO_USERNAME"),
            password=password,
            wrong_password=wrong_password,
            case_changed_password=case_changed_password,
            expected_account_name=os.getenv(
                "UNIQLO_EXPECTED_ACCOUNT_NAME", ""
            ).strip(),
            unknown_email=os.getenv(
                "UNIQLO_UNKNOWN_EMAIL", "notexist_123@mail.com"
            ).strip(),
        )

    def label(self, key):
        configured = os.getenv(f"UNIQLO_{key}_TEXT", "").strip()
        return configured or DEFAULT_LABELS.get(key, "")

    def optional_label(self, key):
        configured = os.getenv(f"UNIQLO_{key}_TEXT", "").strip()
        return configured or DEFAULT_LABELS.get(key, "")
