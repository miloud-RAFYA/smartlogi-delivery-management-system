from pydantic_settings import BaseSettings , SettingsConfigDict

class Settings(BaseSettings):
    APP_NAME:str="SmartLogi Delivery Mangement System"
    APP_ENV:str="development"
    APP_DEBUG:bool=True
    POSTGRES_DB:str="smartlogi_db"
    POSTGRES_USER:str="smartlogi_user"
    POSTGRES_PASSWORD:str =""
    DATABASE_URL:str| None = None
    
    model_config=SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )
settings=Settings()
    
    