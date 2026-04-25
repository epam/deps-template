from dataclasses import dataclass

from deps_message_flow.commands.common import Command

__all__ = ["GetTenants", "GetTenantsReply"]


class GetTenants(Command):
    pass


@dataclass
class GetTenantsReply(Command):
    tenant_ids: list[str]
