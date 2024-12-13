import cProfile
import inspect
import pstats
from typing import Union

import requests
from fastapi.logger import logger
from requests import Response

from app.core.exceptions import AppException
from app.core.log import get_error_context, get_full_class_name


def http_request_with_exc_handler(
    url: str, method: str, raise_exc=True, **kwargs
) -> Union[Response, str]:
    """
    Wrapper around requests.request that handles exceptions and returns a response object.
    """
    try:
        return requests.request(method=method, url=url, **kwargs)
    except requests.exceptions.RequestException as exc:
        logger.error(f"request to {url} failed with error {exc}")
        if raise_exc:
            raise AppException.InternalServerException(
                error_message=f"request to {url} failed",
                context=get_error_context(
                    exc_class=get_full_class_name(exc),
                    module=__name__,
                    method=inspect.currentframe().f_code.co_name,
                    calling_module=inspect.stack()[1],
                    calling_method=inspect.currentframe().f_back.f_code.co_name,
                    error=f"request to {url} failed with error {exc}",
                ),
            )
        return str(exc)


def profiler(report_name="profiler_report.prof", limit=10):
    def report(func):
        def wrapper(self, *args, **kwargs):
            with cProfile.Profile() as profile:
                result = func(self, *args, **kwargs)
            # reminder: save profiling results to a file
            profile.dump_stats(report_name)
            # reminder: print profiling statistics to console
            stats = pstats.Stats(report_name)
            stats.strip_dirs()
            stats.sort_stats("cumulative")
            stats.print_stats(limit)
            return result

        return wrapper

    return report
