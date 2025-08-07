from enum import Enum

class FlaskEnv(Enum):
    DEVELOPMENT = "development"
    PRODUCTION = "production"
    TESTING = "testing"