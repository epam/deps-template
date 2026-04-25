from typing import Any, Dict, Optional, Type, Union

from dependency_injector import containers, providers, resources
from deps_asb import ASBClient, ASBConsumer, ASBProducer
from deps_kafka import KafkaClient, KafkaConsumer, KafkaProducer
from deps_message_flow import MessagingDriverEnum
from deps_message_flow.commands.producer import CommandProducer
from deps_message_flow.events.publisher import DomainEventPublisher
from deps_message_flow.messaging.consumer import IMessageConsumer
from deps_message_flow.messaging.producer import IMessageProducer
from deps_message_flow.sagas.orchestration import *
from deps_rabbitmq import RabbitMQClient, RabbitMQConsumer, RabbitMQProducer

from deps_template.application import (
    AutoMarkupService,
    FirstConcurrenceMatcher,
    GroupService,
    IMatcher,
    OrderingMatcher,
    TemplateExtractionManager,
    TemplateExtractor,
    TemplateService,
    VersionService,
    VersionViewService,
)
from deps_template.application.template_extraction.extractors import (
    CheckmarkFieldExtractor,
    DateFieldExtractor,
    IFieldExtractor,
    StringFieldExtractor,
)
from deps_template.constants import PROJECT_NAME
from deps_template.domain.interfaces.repositories import (
    IGroupRepository,
    ITemplateRepository,
    IVersionRepository,
    IVersionViewRepository,
)
from deps_template.domain.model import MarkupExtraction
from deps_template.extras.auth.deps_auth import DepsAuthService
from deps_template.extras.auth.deps_jwt import JWTAuthService
from deps_template.extras.datasource import Database
from deps_template.extras.datasource.constants import DBDialect, DBDriver
from deps_template.infrastructure.repositories import (
    GroupRepository,
    SagaInstanceRepository,
    TemplateRepository,
    VersionRepository,
    VersionViewRepository,
)
from deps_template.infrastructure.services.markup_extraction import (
    TextractClient,
    TextractMarkupExtraction,
)
from deps_template.infrastructure.services.proxies import (
    ExtractionProxy,
    FileStorageProxy,
    OCRProxy,
    OMRProxy,
    UnifierProxy,
)
from deps_template.messaging.dispatcher import make_message_dispatcher
from deps_template.messaging.sagas import AutoMarkupSaga
from deps_template.messaging.sagas_data import *

MessagingClient = Union[ASBClient, KafkaClient, RabbitMQClient]


class DatabaseResource(resources.Resource):
    def init(
        self,
        username: str,
        password: str,
        host: str,
        port: int,
        database: str,
        dialect: DBDialect,
        driver: DBDriver,
        require_secure_transport: bool,
        sslkey: str,
        sslcert: str,
        sslrootcert: str,
        sslmode: str,
    ) -> Database:
        db = Database(
            username=username,
            password=password,
            host=host,
            port=port,
            database=database,
            dialect=dialect,
            driver=driver,
            require_secure_transport=require_secure_transport,
            sslkey=sslkey,
            sslcert=sslcert,
            sslrootcert=sslrootcert,
            sslmode=sslmode,
        )
        db.connect()
        return db

    def shutdown(self, resource: Database) -> None:
        resource.close()


class MessageBrokerResource(resources.Resource):
    def init(
        self,
        driver_type: str,
        expected_driver: str,
        client: Type[MessagingClient],
        message_connection_string: str,
        **kwargs: Dict[str, Any],
    ) -> Optional[MessagingClient]:
        return client(message_connection_string, **kwargs) if driver_type == expected_driver else None

    def shutdown(self, resource: Optional[MessagingClient]) -> None:
        if resource:
            resource.close()


class MessageBrokers(containers.DeclarativeContainer):
    config = providers.Configuration()
    messaging_driver_settings = providers.Dependency(instance_of=object)

    broker_client: providers.Provider[MessagingClient] = providers.Selector(
        config.messaging_driver,
        asb=providers.Resource(
            MessageBrokerResource,
            driver_type=MessagingDriverEnum.ASB.value,
            expected_driver=config.messaging_driver,
            client=ASBClient,
            message_connection_string=config.message_broker_connection_string,
            asb_settings=messaging_driver_settings,
        ),
        kafka=providers.Resource(
            MessageBrokerResource,
            driver_type=MessagingDriverEnum.KAFKA.value,
            expected_driver=config.messaging_driver,
            client=KafkaClient,
            message_connection_string=config.message_broker_connection_string,
            settings=messaging_driver_settings,
        ),
        rabbitmq=providers.Resource(
            MessageBrokerResource,
            driver_type=MessagingDriverEnum.RABBITMQ.value,
            expected_driver=config.messaging_driver,
            client=RabbitMQClient,
            message_connection_string=config.message_broker_connection_string,
            settings=messaging_driver_settings,
        ),
    )


class Messaging(containers.DeclarativeContainer):
    config = providers.Configuration()
    message_brokers = providers.DependenciesContainer()

    producer: providers.Provider[IMessageProducer] = providers.Selector(
        config.messaging_driver,
        asb=providers.Singleton(
            ASBProducer,
            client=message_brokers.broker_client,
            topic_name=config.messaging_driver_settings.topic_name,
        ),
        kafka=providers.Singleton(
            KafkaProducer,
            client=message_brokers.broker_client,
        ),
        rabbitmq=providers.Singleton(
            RabbitMQProducer,
            client=message_brokers.broker_client,
        ),
    )
    consumer: providers.Provider[IMessageConsumer] = providers.Selector(
        config.messaging_driver,
        asb=providers.Singleton(
            ASBConsumer,
            client=message_brokers.broker_client,
            topic_name=config.messaging_driver_settings.topic_name,
            custom_subscription_name=PROJECT_NAME,
        ),
        kafka=providers.Singleton(
            KafkaConsumer,
            client=message_brokers.broker_client,
        ),
        rabbitmq=providers.Singleton(
            RabbitMQConsumer,
            client=message_brokers.broker_client,
        ),
    )


class Core(containers.DeclarativeContainer):
    config = providers.Configuration()
    build_info: providers.Provider[Dict] = providers.Dict(
        {
            "build_tag": config.info.tag,
            "build_date": config.info.date,
            "commit_hash": config.info.hash,
        },
    )


class Datasources(containers.DeclarativeContainer):
    config = providers.Configuration()

    postgres_datasource: providers.Provider[Database] = providers.Resource(
        DatabaseResource,
        config.user,
        config.password,
        config.host,
        config.port,
        config.db,
        config.dialect,
        config.driver,
        config.require_secure_transport,
        sslkey=config.ssl.key,
        sslcert=config.ssl.cert,
        sslrootcert=config.ssl.rootcert,
        sslmode=config.ssl.mode,
    )


class Repositories(containers.DeclarativeContainer):
    datasources = providers.DependenciesContainer()

    template: providers.Factory[ITemplateRepository] = providers.Factory(
        TemplateRepository,
        database=datasources.postgres_datasource,
    )
    version: providers.Factory[IVersionRepository] = providers.Factory(
        VersionRepository,
        database=datasources.postgres_datasource,
    )
    version_view: providers.Factory[IVersionViewRepository] = providers.Factory(
        VersionViewRepository,
        database=datasources.postgres_datasource,
    )
    group: providers.Factory[IGroupRepository] = providers.Factory(
        GroupRepository,
        database=datasources.postgres_datasource,
    )
    saga_instance: providers.Provider[SagaInstanceRepository] = providers.Singleton(
        SagaInstanceRepository,
        database=datasources.postgres_datasource,
    )


class ExternalServices(containers.DeclarativeContainer):
    config = providers.Configuration()

    file_storage_proxy: providers.Provider[FileStorageProxy] = providers.Singleton(
        FileStorageProxy,
        base_url=config.file_storage_url,
    )
    unifier_proxy: providers.Provider[UnifierProxy] = providers.Singleton(
        UnifierProxy,
        base_url=config.unifier_url,
    )
    extraction_proxy: providers.Provider[ExtractionProxy] = providers.Singleton(
        ExtractionProxy,
        base_url=config.extraction.url,
        timeout=config.extraction.proxy_timeout,
        ssl_verify=config.ssl_verify,
    )
    omr_proxy: providers.Provider[OMRProxy] = providers.Singleton(
        OMRProxy,
        base_url=config.omr_url,
    )
    ocr_proxy: providers.Provider[OCRProxy] = providers.Singleton(
        OCRProxy,
        base_url=config.ocr_url,
        timeout=config.ocr_timeout,
    )
    textract: providers.Provider[TextractClient] = providers.Singleton(
        TextractClient,
        aws_region_name=config.aws.region_name,
        aws_access_key_id=config.aws.access_key_id,
        aws_secret_access_key=config.aws.secret_access_key,
    )


class Services(containers.DeclarativeContainer):
    repositories = providers.DependenciesContainer()
    external_services = providers.DependenciesContainer()
    domain_event_publisher: DomainEventPublisher = providers.Dependency()
    command_producer: CommandProducer = providers.Dependency()

    version: providers.Singleton[VersionService] = providers.Singleton(
        VersionService,
        version_repository=repositories.version,
        template_repository=repositories.template,
        domain_event_publisher=domain_event_publisher,
        command_producer=command_producer,
    )
    template: providers.Singleton[TemplateService] = providers.Singleton(
        TemplateService,
        repositories.template,
        repositories.group,
        domain_event_publisher,
    )
    markup_extraction: providers.Singleton[MarkupExtraction] = providers.Singleton(
        TextractMarkupExtraction,
        textract=external_services.textract,
        file_storage=external_services.file_storage_proxy,
    )


class Application(containers.DeclarativeContainer):
    config = providers.Configuration()
    repositories = providers.DependenciesContainer()
    external_services = providers.DependenciesContainer()
    domain_event_publisher: DomainEventPublisher = providers.Dependency()
    command_producer: CommandProducer = providers.Dependency()
    saga_instance_factory: providers.Dependency[SagaInstanceFactory] = providers.Dependency()
    sagas = providers.DependenciesContainer()

    template: providers.Singleton[TemplateService] = providers.Singleton(
        TemplateService,
        repositories.template,
        repositories.group,
        domain_event_publisher,
    )
    version: providers.Singleton[VersionService] = providers.Singleton(
        VersionService,
        repositories.version,
        repositories.template,
        domain_event_publisher,
        command_producer,
    )
    version_view: providers.Singleton[VersionViewService] = providers.Singleton(
        VersionViewService,
        repositories.version_view,
        repositories.template,
    )
    group: providers.Singleton[GroupService] = providers.Singleton(
        GroupService,
        repositories.group,
        repositories.template,
        domain_event_publisher,
    )

    template_matcher: providers.Provider[IMatcher] = providers.Selector(
        config.template_matcher,
        first_concurrence_matcher=providers.Singleton(FirstConcurrenceMatcher),
        ordering_matcher=providers.Singleton(OrderingMatcher),
    )
    default_template_extractors: providers.Provider[list[IFieldExtractor]] = providers.List(
        providers.Singleton(StringFieldExtractor),
        providers.Singleton(DateFieldExtractor),
        providers.Singleton(CheckmarkFieldExtractor, external_services.omr_proxy),
    )
    template_extraction_manager: providers.Provider[TemplateExtractionManager] = providers.Singleton(
        TemplateExtractionManager,
        default_extractors=default_template_extractors,
        ocr_proxy=external_services.ocr_proxy,
    )
    extractor: providers.Singleton[TemplateExtractor] = providers.Singleton(
        TemplateExtractor,
        file_storage=external_services.file_storage_proxy,
        unifier_proxy=external_services.unifier_proxy,
        template_repository=repositories.template,
        version_repository=repositories.version,
        matcher=template_matcher,
        extractor=template_extraction_manager,
    )
    auto_markup: providers.Singleton[AutoMarkupService] = providers.Singleton(
        AutoMarkupService,
        auto_markup_enabled=config.auto_markup_enabled,
        version_repository=repositories.version,
        template_repository=repositories.template,
        saga_instance_factory=saga_instance_factory,
        auto_markup_saga=sagas.auto_markup,
    )


class SagaSteps(containers.DeclarativeContainer):
    external_services = providers.DependenciesContainer()
    services = providers.DependenciesContainer()

    auto_markup: providers.Singleton[AutoMarkupSteps] = providers.Singleton(
        AutoMarkupSteps,
        markup_extraction=services.markup_extraction,
        version_service=services.version,
        template_service=services.template,
        extraction_proxy=external_services.extraction_proxy,
    )


class Sagas(containers.DeclarativeContainer):
    saga_steps = providers.DependenciesContainer()

    auto_markup: providers.Singleton[AutoMarkupSaga] = providers.Singleton(
        AutoMarkupSaga,
        saga_steps.auto_markup,
    )


class Containers(containers.DeclarativeContainer):
    config = providers.Configuration()
    core: providers.Container[Core] = providers.Container(Core, config=config)
    messaging_driver_settings = providers.Dependency(instance_of=object)
    message_brokers: providers.Container[MessageBrokers] = providers.Container(
        MessageBrokers,
        config=config,
        messaging_driver_settings=messaging_driver_settings,
    )
    messaging: providers.Container[Messaging] = providers.Container(
        Messaging, config=config, message_brokers=message_brokers
    )
    external_services: providers.Container[ExternalServices] = providers.Container(
        ExternalServices,
        config=config,
    )
    datasources: providers.Container[Datasources] = providers.Container(Datasources, config=config.postgres)
    jwt_auth_service: providers.Singleton[JWTAuthService] = providers.Singleton(
        JWTAuthService,
        config.authentication.certs_endpoint,
        config.authentication.encryption_algorithm,
        config.authentication.verify_ssl,
    )
    deps_auth_service: providers.Singleton[DepsAuthService] = providers.Singleton(
        DepsAuthService,
        jwt_auth_service,
    )
    domain_event_publisher: providers.Singleton[DomainEventPublisher] = providers.Singleton(
        DomainEventPublisher,
        messaging.producer,
    )
    command_producer: providers.Singleton[CommandProducer] = providers.Singleton(
        CommandProducer,
        messaging.producer,
    )
    repositories: providers.Container[Repositories] = providers.Container(
        Repositories,
        datasources=datasources,
    )
    message_dispatcher: providers.Singleton[IMessageConsumer] = providers.Singleton(
        make_message_dispatcher,
        messaging.consumer,
        messaging.producer,
    )
    services: providers.Container[Services] = providers.Container(
        Services,
        repositories=repositories,
        domain_event_publisher=domain_event_publisher,
        command_producer=command_producer,
        external_services=external_services,
    )
    saga_command_producer: providers.Singleton[CommandProducer] = providers.Singleton(
        SagaCommandProducer,
        command_producer,
    )
    saga_data_mapping: providers.Singleton[SagaDataMapping] = providers.Singleton(
        make_saga_data_mapping,
    )
    saga_manager_factory: providers.Singleton[SagaManagerFactory] = providers.Singleton(
        SagaManagerFactory,
        repositories.saga_instance,
        command_producer,
        messaging.consumer,
        saga_command_producer,
        saga_data_mapping,
    )
    saga_steps: providers.Container[SagaSteps] = providers.Container(
        SagaSteps, external_services=external_services, services=services
    )
    sagas: providers.Container[Sagas] = providers.Container(
        Sagas,
        saga_steps=saga_steps,
    )
    sagas_list = providers.List(
        sagas.auto_markup,
    )
    saga_instance_factory: providers.Singleton[SagaManagerFactory] = providers.Singleton(
        SagaInstanceFactory,
        saga_manager_factory,
        sagas_list,
    )
    application: providers.Container[Application] = providers.Container(
        Application,
        config=config,
        repositories=repositories,
        domain_event_publisher=domain_event_publisher,
        command_producer=command_producer,
        external_services=external_services,
        saga_instance_factory=saga_instance_factory,
        sagas=sagas,
    )
