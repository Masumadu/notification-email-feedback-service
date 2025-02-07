import os
from pathlib import Path

from dotenv import load_dotenv
from pydantic_settings import BaseSettings
from quantum_notify_auth import constants


class BaseConfig(BaseSettings):
    # general application settings
    app_name: str = "Email Feedback Service"
    app_env: str = ""
    app_root: str = str(Path(__file__).parent)
    log_header: str = f"{app_name} Log"
    maintainer_mail_address: str = ""
    # redis server configuration
    redis_server: str = ""
    redis_port: int = 6379
    redis_password: str = ""
    redis_sentinel: str = ""
    redis_sentinel_master: str = ""
    redis_sentinel_timeout: float = 0.1
    # rabbitmq server configuration
    rmq_server: str = ""
    rmq_port: int = 5672
    rmq_user: str = ""
    rmq_password: str = ""
    rmq_vhost: str = ""
    # mail server config
    mail_server: str = ""
    mail_server_port: str = ""
    default_mail_sender: str = ""
    default_mail_sender_address: str = ""
    default_mail_sender_password: str = ""
    # kafka server configuration
    kafka_bootstrap_servers: str = ""
    kafka_server_username: str = ""
    kafka_server_password: str = ""
    kafka_subscriptions: str = ""
    kafka_consumer_group: str = "EMAIL_FEEDBACK_SERVICE"
    kafka_security_protocol: str = "SASL_PLAINTEXT"
    kafka_sasl_mechanism: str = "SCRAM-SHA-512"

    class Config:
        env_file = ".env"
        extra = "allow"


class DevelopmentConfig(BaseConfig):
    pass


class UatConfig(BaseConfig):
    pass


class ProductionConfig(BaseConfig):
    pass


class TestingConfig(BaseConfig):
    pass


def get_settings():
    load_dotenv(".env")
    config_cls_dict = {
        constants.DEVELOPMENT_ENVIRONMENT: DevelopmentConfig,
        constants.UAT_ENVIRONMENT: UatConfig,
        constants.PRODUCTION_ENVIRONMENT: ProductionConfig,
        constants.TESTING_ENVIRONMENT: TestingConfig,
    }
    config_name = os.getenv("APP_ENV", default=constants.DEVELOPMENT_ENVIRONMENT)
    config_cls = config_cls_dict[config_name]
    return config_cls()


settings = get_settings()
