import os
import time
import uuid
import base64
import asyncio
from typing import Any, Optional
from pathlib import Path

import aiohttp
import requests
from requests.adapters import HTTPAdapter

from .enums import ServiceEnm, SaveFormatsEnm
from .config import RETRIES, ASYNC_RETRIES
from .serializer import (
    TaskSer,
    CaptchaOptionsSer,
    CreateTaskBaseSer,
    GetTaskResultRequestSer,
    GetTaskResultResponseSer,
)
from .result_handler import get_sync_result, get_async_result


class BaseCaptcha:
    NO_CAPTCHA_ERR = "You did not send any file, local link or URL."

    def __init__(
        self,
        rucaptcha_key: str,
        method: str,
        sleep_time: int = 10,
        service_type: ServiceEnm | str = ServiceEnm.TWOCAPTCHA,
        **kwargs: dict[str, Any],
    ):
        """
        Base class for interacting with CAPTCHA-solving services such as 2Captcha and RuCaptcha.

        This class handles the setup of request payloads, session configuration, and service-specific
        parameters required to submit CAPTCHA tasks and retrieve their results. It supports optional
        customization of task parameters via keyword arguments and includes retry logic for HTTP requests.

        Args:
            rucaptcha_key (str):
                API key provided by the CAPTCHA-solving service.
            method (str):
                Type of CAPTCHA to solve (e.g., "ImageToText", "ReCaptchaV2").
            sleep_time (int, optional):
                Time in seconds to wait between polling attempts. Defaults to 10.
            service_type (ServiceEnm | str, optional):
                Service provider to use. Accepts `ServiceEnm.TWOCAPTCHA` or `"rucaptcha"`. Defaults to TWOCAPTCHA.
            **kwargs (dict[str, Any]):
                Optional parameters to be injected into the task payload (e.g., `websiteURL`, `siteKey`, `proxy`).

        Example:
            >>> captcha = BaseCaptcha("your-api-key", method="ReCaptchaV2", websiteURL="https://example.com", siteKey="abc123")
            >>> captcha.create_task_payload
            {'clientKey': 'your-api-key', 'task': {'type': 'ReCaptchaV2', 'websiteURL': 'https://example.com', 'siteKey': 'abc123'}}
        """
        self.result = GetTaskResultResponseSer()
        # assign args to validator
        self.params = CaptchaOptionsSer(sleep_time=sleep_time, service_type=service_type)
        self.params.urls_set()

        # prepare create task payload
        self.create_task_payload = CreateTaskBaseSer(
            clientKey=rucaptcha_key, task=TaskSer(type=method)
        ).to_dict()
        # prepare get task result data payload
        self.get_task_payload = GetTaskResultRequestSer(clientKey=rucaptcha_key)

        for key in kwargs:
            self.create_task_payload["task"].update({key: kwargs[key]})

        # prepare session
        self.session = requests.Session()
        self.session.mount("http://", HTTPAdapter(max_retries=RETRIES))
        self.session.mount("https://", HTTPAdapter(max_retries=RETRIES))

    def _processing_response(self, **kwargs: dict[str, Any]) -> dict[str, Any]:
        """
        Method processing captcha solving task creation result
        :param kwargs: additional params for Requests library
        """
        pass

    def url_open(self, url: str, **kwargs: dict[str, Any]):
        """
        Method open links
        """
        pass

    async def aio_url_read(self, url: str, **kwargs: dict[str, Any]) -> bytes | None:
        """
        Async method read bytes from link
        """
        pass

    async def _aio_processing_response(self) -> dict[str, Any]:
        """
        Method processing async captcha solving task creation result
        """
        pass


    # Working with images methods

    @staticmethod
    def _local_file_captcha(captcha_file: str):
        """
        Method get local file, read it and prepare for sending to Captcha solving service
        """
        pass

    def _file_const_saver(self, content: bytes, file_path: str, file_extension: str = "png"):
        """
        Method create and save file in folder
        """
        pass



    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        if exc_type:
            return False
        return True

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_value, traceback):
        if exc_type:
            return False
        return True
