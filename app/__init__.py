from logging.config import dictConfig

from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from quantum_notify_auth.exceptions import AppExceptionCase, app_exception_handler
from quantum_notify_auth.log import log_config

from app.core.extensions import celery
from app.producer import KafkaPublisher
from config import settings


def create_app(**kwargs):
    dictConfig(log_config(settings))
    app = FastAPI(
        title=settings.app_name,
        description="service for sending sms feedback",
        version="1.0.0",
    )
    register_middlewares(app)
    register_extensions(app)
    register_event(app)
    return app


def register_middlewares(app: FastAPI):
    return None


def register_extensions(app: FastAPI):
    @app.exception_handler(HTTPException)
    def handle_http_exception(request, exc):
        return app_exception_handler.http_exception_handler(exc)

    @app.exception_handler(AppExceptionCase)
    def handle_app_exceptions(request, exc):
        return app_exception_handler.app_exception_handler(exc)

    @app.exception_handler(RequestValidationError)
    def handle_validation_exceptions(request, exc):
        return app_exception_handler.validation_exception_handler(exc)

    return None


def register_event(app):
    @app.on_event("startup")
    async def startup():
        pass

    @app.on_event("shutdown")
    async def shutdown():
        KafkaPublisher.close()

    return None


def init_celery():
    class ContextTask(celery.Task):
        def __call__(self, *args, **kwargs):
            return self.run(*args, **kwargs)

    celery.Task = ContextTask
    return celery
