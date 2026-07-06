"""Application configuration management using Pydantic Settings."""

from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field, validator
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Environment
    environment: str = Field(default="development", alias="ENVIRONMENT")
    debug: bool = Field(default=True, alias="DEBUG")

    # Database
    mysql_host: str = Field(default="localhost", alias="MYSQL_HOST")
    mysql_port: int = Field(default=3306, alias="MYSQL_PORT")
    mysql_database: str = Field(default="loan_approval_system", alias="MYSQL_DATABASE")
    mysql_username: str = Field(default="root", alias="MYSQL_USERNAME")
    mysql_password: str = Field(default="", alias="MYSQL_PASSWORD")
    database_url: Optional[str] = Field(default=None, alias="DATABASE_URL")

    # Anthropic Claude API
    anthropic_api_key: str = Field(default="", alias="ANTHROPIC_API_KEY")
    model_name: str = Field(default="claude-sonnet-4", alias="MODEL_NAME")
    end_point: str = Field(default="https://llmgw-wp.tekstac.com", alias="END_POINT")

    # Loan Approval Criteria
    min_age: int = Field(default=18, alias="MIN_AGE")
    max_age: int = Field(default=75, alias="MAX_AGE")
    min_credit_score: int = Field(default=300, alias="MIN_CREDIT_SCORE")
    min_income: float = Field(default=0, alias="MIN_INCOME")
    max_debt_to_income_ratio: float = Field(default=50, alias="MAX_DEBT_TO_INCOME_RATIO")

    # Risk Thresholds
    high_risk_threshold: float = Field(default=70, alias="HIGH_RISK_THRESHOLD")
    low_risk_threshold: float = Field(default=30, alias="LOW_RISK_THRESHOLD")

    # Logging
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    log_file: str = Field(default="logs/application.log", alias="LOG_FILE")

    model_config = {"env_file": ".env", "case_sensitive": False, "extra": "ignore"}

    def get_database_url(self) -> str:
        """Get SQLAlchemy database URL - prefer from .env DATABASE_URL if set."""
        # If DATABASE_URL is set in .env, use it (this should have URL-encoded password)
        if self.database_url:
            return self.database_url

        # Otherwise, construct from individual components
        # This is a fallback and will have issues with special characters in password
        return (
            f"mysql+pymysql://{self.mysql_username}:{self.mysql_password}"
            f"@{self.mysql_host}:{self.mysql_port}/{self.mysql_database}"
        )

    @property
    def is_production(self) -> bool:
        """Check if running in production mode."""
        return self.environment.lower() == "production"


# Global settings instance
settings = Settings()
