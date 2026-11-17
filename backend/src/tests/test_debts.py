from fastapi.testclient import TestClient
import pytest 
import logging
from schema.user_schema import UserLogin
from .utils import auth_user

logger = logging.getLogger(__name__)

