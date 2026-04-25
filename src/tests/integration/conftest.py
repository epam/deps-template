import pytest
from deps_message_flow.commands.consumer import CommandMessage
from deps_message_flow.sagas.orchestration import SagaInstance, SerializedSagaData


@pytest.fixture(autouse=True)
def session(containers):
    database = containers.datasources.postgres_datasource()
    connection = database.get_connection()

    class TrapForThreadLocalConnections:
        """
        This class is used instead of threading.local in Database, for allowing connection transactions management
        """

        connection = None

    TrapForThreadLocalConnections.connection = connection
    connection.begin()
    transaction = connection.begin_nested()
    database._registry = TrapForThreadLocalConnections
    try:
        yield
    finally:
        transaction.rollback()
    database.close()


@pytest.fixture()
def template_repository(repositories):
    return repositories.template()


@pytest.fixture()
def version_repository(repositories):
    return repositories.version()


@pytest.fixture()
def version_view_repository(repositories):
    return repositories.version_view()


@pytest.fixture()
def group_repository(repositories):
    return repositories.group()


@pytest.fixture
def perform_template_extraction_command_message(mocker, stored_version, this_user):
    cm = mocker.Mock(CommandMessage)
    cm.command.template_id = stored_version.template_id()
    cm.command.tenant_id = this_user["organisation"]
    cm.command.document_id = 3
    cm.command.version_id = None
    cm.command.language = None
    cm.command.engine = None
    cm.message.headers = {"command_reply_to": "TEST"}
    return cm


@pytest.fixture
def saga_instance_repo(repositories):
    yield repositories.saga_instance()


@pytest.fixture
def serialized_saga_data():
    return SerializedSagaData(saga_data_type="TestData", saga_data_json="{'test': true}")


@pytest.fixture
def saga_instance(serialized_saga_data):
    return SagaInstance(
        saga_type="Test",
        saga_id="None",
        state_name="????",
        last_request_id="None",
        serialized_saga_data=serialized_saga_data,
    )
