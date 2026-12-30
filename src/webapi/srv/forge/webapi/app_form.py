"""ThoughtForge, as a web API."""

from forge.core.component_properties import ForgeComponentProperties
from forge.core.global_properties import ForgeGlobalProperties
from forge.core.ports import ForgePorts
from forge.webapi.service_properties import ForgeWebApiProperties
from jupiter.framework.appform.webapi.appform import WebApiAppForm


class ForgeWebApiAppForm(
    WebApiAppForm[
        ForgePorts,
        ForgeGlobalProperties,
        ForgeWebApiProperties,
        ForgeComponentProperties,
    ]
):
    """ThoughtForge, as a web API."""

    @property
    def api_description(self) -> str:
        """What it is."""
        return self._global_properties.description

    @property
    def api_version(self) -> str:
        """The version of ThoughtForge."""
        return self._global_properties.version

    @property
    def host(self) -> str:
        """The address to listen at."""
        return self._service_properties.host

    @property
    def port(self) -> int:
        """The port to listen at."""
        return self._service_properties.port

    @property
    def is_live(self) -> bool:
        """Whether others can reach it, who then do not get to see its description."""
        return self._global_properties.env.is_live
