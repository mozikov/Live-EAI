from app.enums.base_enum import BaseEnum


class EnvEnum(BaseEnum):
    LOCAL = "local"
    TESTING = "testing"
    STAGING = "staging"
    PRODUCTION = "production"
