"""What asks something of ThoughtForge: an app that a person uses, or a job in the background."""

import re

from jupiter.framework.errors import InputValidationError
from jupiter.framework.primitive import Primitive
from jupiter.framework.realm.standard import (
    PrimitiveAtomicValueDatabaseDecoder,
    PrimitiveAtomicValueDatabaseEncoder,
)
from jupiter.framework.value import AtomicValue, EnumValue, enum_value, value

_USE_CASE_CLASS_SUFFIX = "UseCase"
_CAMEL_CASE_COMPONENT_RE = re.compile(r"[A-Z][A-Za-z0-9]*")
_APP_COMPONENT_NAME = "App"
_VERSION_RE = re.compile(r"\d+\.\d+\.\d+")


@value
class AppComponent(AtomicValue[str]):
    """The component of the app: the app itself, or the background job of this name."""

    the_component: str

    def _validate(self) -> None:
        """Validate this component name."""
        if not _CAMEL_CASE_COMPONENT_RE.fullmatch(self.the_component):
            raise InputValidationError(
                f"Invalid app component: {self.the_component!r} (expected CamelCase)"
            )

    @staticmethod
    def app() -> "AppComponent":
        """The interactive app component."""
        return AppComponent(_APP_COMPONENT_NAME)

    @staticmethod
    def from_use_case_class_name(use_case_class_name: str) -> "AppComponent":
        """Build a cron component from a use case class name."""
        if not use_case_class_name.endswith(_USE_CASE_CLASS_SUFFIX):
            raise InputValidationError(
                f"Use case class name must end with {_USE_CASE_CLASS_SUFFIX!r} "
                f"but was {use_case_class_name!r}"
            )
        return AppComponent(use_case_class_name[: -len(_USE_CASE_CLASS_SUFFIX)])

    def is_app(self) -> bool:
        """Whether this is the interactive app component."""
        return self.the_component == _APP_COMPONENT_NAME

    def __str__(self) -> str:
        """Transform this to a string version."""
        return self.the_component


class AppComponentDatabaseEncoder(PrimitiveAtomicValueDatabaseEncoder[AppComponent]):
    """Encode to a database primitive."""

    def to_primitive(self, value: AppComponent) -> Primitive:
        """Encode to a database primitive."""
        return value.the_component


class AppComponentDatabaseDecoder(PrimitiveAtomicValueDatabaseDecoder[AppComponent]):
    """Decode from a database primitive."""

    def from_raw_str(self, primitive: str) -> AppComponent:
        """Decode from a raw string."""
        return AppComponent(primitive)


@enum_value
class AppCore(EnumValue):
    """A client facing application."""

    WEBUI = "webui"
    API = "api"


@enum_value
class AppShell(EnumValue):
    """A shell that wraps a given app."""

    BROWSER = "browser"
    DESKTOP_ELECTRON = "desktop-electron"
    MOBILE_CAPACITOR = "mobile-capacitor"
    API = "api"


@enum_value
class AppPlatform(EnumValue):
    """The platform on which the app is running."""

    DESKTOP_MACOS = "desktop-macos"
    DESKTOP_WINDOWS = "desktop-windows"
    DESKTOP_LINUX = "desktop-linux"
    MOBILE_IOS = "mobile-ios"
    MOBILE_ANDROID = "mobile-android"
    TABLET_IOS = "tablet-ios"
    TABLET_ANDROID = "tablet-android"
    API = "api"


@enum_value
class AppDistribution(EnumValue):
    """The distribution channel of the app."""

    WEB = "web"
    MAC_WEB = "mac-web"
    MAC_STORE = "mac-store"
    APP_STORE = "app-store"
    GOOGLE_PLAY_STORE = "google-play-store"
    API = "api"


@value
class AppVersion(AtomicValue[str]):
    """The version of the app."""

    the_version: str

    def _validate(self) -> None:
        """Validate this version."""
        if not _VERSION_RE.fullmatch(self.the_version):
            raise InputValidationError(f"Invalid version: {self.the_version!r}")

    def __str__(self) -> str:
        """Transform this to a string version."""
        return self.the_version


class AppVersionDatabaseEncoder(PrimitiveAtomicValueDatabaseEncoder[AppVersion]):
    """Encode to a database primitive."""

    def to_primitive(self, value: AppVersion) -> Primitive:
        """Encode to a database primitive."""
        return value.the_version


class AppVersionDatabaseDecoder(PrimitiveAtomicValueDatabaseDecoder[AppVersion]):
    """Decode from a database primitive."""

    def from_raw_str(self, primitive: str) -> AppVersion:
        """Decode from a raw string."""
        return AppVersion(primitive)
