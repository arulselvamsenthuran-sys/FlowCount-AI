from typing import Literal
from pydantic import HttpUrl, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    environment: Literal["development", "production"] = "development"
    allowed_origins: list[HttpUrl] = [HttpUrl("http://localhost:3000"),
                                      HttpUrl("http://127.0.0.1:3000")]

    @field_validator("allowed_origins")
    @classmethod
    def validate_origins(cls, origins):
        for url in origins:
            if "*" in str(url) or url.path != "/" or url.username or url.password or url.fragment is not None or url.query is not None:
                raise ValueError("Expected exact browser origins")
        return origins

    @model_validator(mode="after")
    def production_origins(self):
        if self.environment == "production" and (
            not self.allowed_origins or any(u.scheme != "https" for u in self.allowed_origins)
        ):
            raise ValueError("Configure explicit HTTPS production origins")
        return self
