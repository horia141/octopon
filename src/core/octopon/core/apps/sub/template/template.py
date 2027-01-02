"""A template."""

from jupiter.framework.value import CompositeValue, value
from octopon.core.apps.sub.template.name import AppTemplateName
from octopon.core.apps.sub.template.version import AppTemplateVersion


@value
class AppTemplate(CompositeValue):
    """A template, as people see it when they pick one."""

    name: AppTemplateName
    version: AppTemplateVersion
    title: str
    # Who or what an app like this is for.
    purpose: str
    # What is in it already.
    contents: str
