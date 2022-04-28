
from datetime import timedelta
import os
import logging

basedir = os.path.abspath(os.path.dirname(__file__))


class Config(object):
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'you-will-never-guess'

    DEBUG = True
    LOGGING_LEVEL = logging.DEBUG

    ABC = "abc"
    MONGO_URL = ""

    # JWT Part
    # JWT_AUTH_HEADER_PREFIX = 'CST_TOKEN'
    # JWT_AUTH_URL_RULE = '/cst-ui-api/v1/cst_auth'
    # JWT_EXPIRATION_DELTA = timedelta(days=365*5)
    # JWT_AUTH_PASSWORD_KEY = 'ucmid'
    # JWT_PASSWORD_ENCODE_ENCODING = 'UTF-8'


class DevelopmentConfig(Config):
    ABC = "abc_dev"


class ProductionConfig(Config):
    ABC = "abc_prod"
