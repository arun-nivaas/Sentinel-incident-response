from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from functools import lru_cache

class Settings(BaseSettings):

    """Application configuration loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    #Google
    google_api_key:str = Field(default= ...,description="Google API key")

    #Postgresql URL
    database_url:str = Field(default = ...,description = "Postgresql Database URL")

    #Github
    github_token:str = Field(default = ...,description="Github Access Token")
    github_repo_owner:str = Field(default = ...,description="Github Repositary Owner")
    github_repo_name:str = Field(default= ..., description="Gthub Repositary Name")

    #log level
    log_level:str = Field(default="DEBUG",description="Application logging level")

    #langsmith
    langsmith_api_key:str = Field(default = ..., description="Langsmith API key")
    langsmith_workspace_id:str = Field(default=..., description="Langsmith workspace ID")


@lru_cache()
def get_settings() -> Settings:

    """Return a cached application settings instance."""

    return Settings()

settings = get_settings()