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
    # The member tab has no "Đăng xuất"; it shows this entry once signed in.
    "SIGNED_IN_MEMBER_MARKER": "MembershipIconListView-Hồ sơ",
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
    # Cart flow labels, taken from the installed app (see artifacts/survey/NOTES.md).
    "SEARCH_BUTTON": "NavigationHeaderOption-Search",
    # The home tab shows a search bar instead of the magnifier icon.
    "SEARCH_BAR": "Mở ô tìm kiếm sản phẩm",
    "SEARCH_EMPTY": "Không có kết quả nào chứa cụm từ tìm kiếm của bạn.",
    "SEARCH_HISTORY": "Lịch sử tìm kiếm",
    "SEARCH_TRENDING": "Tìm kiếm phổ biến",
    "CART_BUTTON": "NavigationHeaderOption-cart",
    "ADD_TO_CART": "add_to_cart_button",
    "ADDED_TO_CART": "Sản phẩm đã được thêm vào giỏ hàng của bạn",
    "VIEW_CART": "XEM GIỎ HÀNG",
    "CART_EMPTY": "Không có sản phẩm nào trong giỏ hàng của bạn.",
    "CART_REMOVE": "Xóa",
    "CART_REMOVE_CONFIRM": "XÓA",
    "IN_STOCK": "Còn hàng",
    "ADDED_SHEET_CLOSE": "ĐÓNG",
    "CART_COUPON": "Áp dụng mã giảm giá",
    "COUPON_DIALOG": "Áp dụng phiếu giảm giá",
    "COUPON_CLOSE": "Đóng",
    "COUPON_ADD": "THÊM",
    "COUPON_APPLY": "ÁP DỤNG",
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
    search_keyword: str = "Heattech"
    promo_code: str = field(default="", repr=False)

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
            search_keyword=os.getenv("UNIQLO_SEARCH_KEYWORD", "Heattech").strip()
            or "Heattech",
            promo_code=os.getenv("UNIQLO_PROMO_CODE", "").strip(),
        )

    def label(self, key):
        configured = os.getenv(f"UNIQLO_{key}_TEXT", "").strip()
        return configured or DEFAULT_LABELS.get(key, "")

    def optional_label(self, key):
        configured = os.getenv(f"UNIQLO_{key}_TEXT", "").strip()
        return configured or DEFAULT_LABELS.get(key, "")
