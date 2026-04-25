from collections import namedtuple
from typing import Optional

from deps_message_flow.commands.common import Command

__all__ = ["FakeCommandProducer"]

Commands = namedtuple("Commands", ("channel", "command", "reply_to"))


class FakeCommandProducer:
    def __init__(self) -> None:
        self._last_sent: Optional[Commands] = None

    @property
    def last_sent(self):
        return self._last_sent

    @last_sent.deleter
    def last_sent(self):
        self._last_sent = None

    def send(
        self,
        channel: str,
        command: Command,
        reply_to: str,
        **kwargs,
    ) -> None:
        self._last_sent = Commands(
            channel=channel,
            command=command,
            reply_to=reply_to,
        )
