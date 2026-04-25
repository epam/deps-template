from typing import Any

from deps_asb import ASBSettings
from deps_kafka import KafkaSettings
from deps_message_flow import MessagingDriverEnum
from deps_rabbitmq import RabbitMQTLSSettings
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from deps_template.constants import TemplateMatcher
from deps_template.extras.settings import (
    AuthenticationSettings,
    DatabaseSettings,
    ServiceInfoSettings,
)


class AwsSettings(BaseSettings):
    region_name: str = ""
    access_key_id: str = ""
    secret_access_key: str = ""

    model_config = SettingsConfigDict(env_prefix="AWS_")


class ExtractionProxySettings(BaseSettings):
    url: str
    proxy_timeout: int = 60

    model_config = SettingsConfigDict(env_prefix="EXTRACTION_")


class Settings(BaseSettings):
    env: str = "development"
    version: str = "1.0"

    logger_level: str = Field("INFO", validation_alias="LOG_LEVEL")

    authentication: AuthenticationSettings = AuthenticationSettings()
    info: ServiceInfoSettings = ServiceInfoSettings()
    postgres: DatabaseSettings = DatabaseSettings()
    aws: AwsSettings = AwsSettings()

    messaging_driver: MessagingDriverEnum = Field(MessagingDriverEnum.RABBITMQ, validation_alias="MESSAGING_DRIVER")
    messaging_driver_settings: Any = Field(None, validation_alias="MESSAGING_DRIVER_SETTINGS")
    message_broker_connection_string: str

    documentation_enabled: bool = True
    auto_markup_enabled: bool = False
    instrumentation_enabled: bool = False

    file_storage_url: str
    unifier_url: str
    omr_url: str

    ocr_url: str
    ocr_timeout: int = 600

    extraction: ExtractionProxySettings = ExtractionProxySettings()
    ssl_verify: bool = False

    template_matcher: TemplateMatcher

    model_config = SettingsConfigDict(use_enum_values=True)

    @field_validator("messaging_driver_settings", mode="before")
    @classmethod
    def validate_messaging_driver_settings(cls, v, info):  # noqa: N805, WPS110
        messaging_driver = info.data.get("messaging_driver")
        if not messaging_driver:
            raise ValueError("Invalid messaging driver")

        driver = MessagingDriverEnum(messaging_driver)
        if driver == MessagingDriverEnum.ASB:
            return ASBSettings()
        elif driver == MessagingDriverEnum.KAFKA:
            return KafkaSettings()
        elif driver == MessagingDriverEnum.RABBITMQ:
            return RabbitMQTLSSettings().model_dump()  # TODO: use BaseSettings

        raise ValueError(f"Driver {driver} is not implemented")
