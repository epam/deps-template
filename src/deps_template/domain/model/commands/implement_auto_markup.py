from dataclasses import dataclass

from deps_message_flow.commands.common import Command

__all__ = ["ImplementAutoMarkup", "AutoMarkupFailedReply"]


@dataclass
class ImplementAutoMarkup(Command):
    template_id: str
    version_id: str
    tenant_id: str


@dataclass
class AutoMarkupFailedReply(Command):
    pass
