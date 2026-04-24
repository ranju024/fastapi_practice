# get all the env variables needed for our applications here
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent  # goes to project root

class Settings(BaseSettings): 
    # pydantic will auto-convert these into lowercase so no worries; case-insensitive
    database_hostname: str 
    database_port: int
    database_password: str
    database_name: str
    database_username: str 
    secret_key: str 
    algorithm: str
    access_token_expire_minutes: int

    # model_config = SettingsConfigDict(env_file="../.env")
    model_config = SettingsConfigDict(env_file=BASE_DIR / ".env")


settings = Settings()
# print(f"\n\nDb pwd = {settings.database_password}\n\n")
# print(f"\n\nPath env var  = {settings.path}\n\n")

