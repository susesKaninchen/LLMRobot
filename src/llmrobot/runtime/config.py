from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="LLMROBOT_", env_file=".env", extra="ignore")

    robot_base_url: str = Field(default="http://192.168.4.1")
    robot_ws_url: str = Field(default="ws://192.168.4.1/ws")
    loop_hz: float = Field(default=2.0, gt=0.0)
    status_stale_after_s: float = Field(default=1.0, gt=0.0)
    low_battery_threshold: float = Field(default=6.8, gt=0.0)
