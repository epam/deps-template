import pytest
from deps_message_flow.events.common import DomainEvent

from deps_template import constants


class TestDebug:
    endpoint = constants.BASE_API_PREFIX

    def test_debug_endpoint_return_500(self, client):
        with pytest.raises(ValueError):
            client.get(f"{self.endpoint}/debug/500")

    def test_debug_event(self, client, fake_domain_event_publisher):
        client.post(f"{self.endpoint}/debug/event")

        assert fake_domain_event_publisher.last_published
        assert isinstance(fake_domain_event_publisher.last_published.events[-1], DomainEvent)
