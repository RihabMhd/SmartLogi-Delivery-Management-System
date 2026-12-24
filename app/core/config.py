from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings) : 
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_NAME: str = "smartlogi"
    DB_USER: str = "postgres"
    DB_PASSWORD: str
    APP_ENV: str = "dev"
    LOG_LEVEL: str = "INFO"

    # JWT : pas de valeur par défaut pour la clé -> sans elle, l'application refuse de démarrer
    JWT_SECRET_KEY: str
    JWT_EXPIRE_MINUTES: int = 60
    
    #GROQ PARAMETERS
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "openai/gpt-oss-20b"
    GROQ_TIMEOUT_SECONDS: int = 15
    
    #load variables from .env and ignore any extra ones not declared here
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    
    @property
    def database_url(self) -> str:
        return (
            f"postgresql+psycopg2://{self.DB_USER}:{self.DB_PASSWORD}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        )
        
settings = Settings()
