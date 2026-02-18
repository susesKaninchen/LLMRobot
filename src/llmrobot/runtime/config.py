from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    openai_api_key: str = Field(default="", validation_alias="OPENAI_API_KEY")
    openai_base_url: str = Field(
        default="https://api.openai.com/v1", validation_alias="OPENAI_BASE_URL"
    )
    openai_model: str = Field(default="gpt-4.1-mini", validation_alias="OPENAI_MODEL")

    robot_base_url: str = Field(default="http://192.168.4.1", validation_alias="LLMROBOT_ROBOT_BASE_URL")
    robot_ws_url: str = Field(default="ws://192.168.4.1/ws", validation_alias="LLMROBOT_ROBOT_WS_URL")
    loop_hz: float = Field(default=2.0, gt=0.0, validation_alias="LLMROBOT_LOOP_HZ")
    loop_sleep_seconds: float = Field(
        default=1.0, gt=0.0, validation_alias="LLMROBOT_LOOP_SLEEP_SECONDS"
    )
    planner_max_steps: int = Field(default=12, gt=0, validation_alias="LLMROBOT_PLANNER_MAX_STEPS")
    max_cycles_per_mission: int = Field(
        default=12, gt=0, validation_alias="LLMROBOT_MAX_CYCLES_PER_MISSION"
    )
    status_stale_after_s: float = Field(
        default=1.0, gt=0.0, validation_alias="LLMROBOT_STATUS_STALE_AFTER_S"
    )
    low_battery_threshold: float = Field(
        default=6.8, gt=0.0, validation_alias="LLMROBOT_LOW_BATTERY_THRESHOLD"
    )
