from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    assistant_name: str = "AURIX"
    user_title: str = "Sir"
    version: str = "0.1.0"

    voice_gender: str = "female"
    personality: str = "witty"
    architecture: str = "hybrid"

    default_language: str = "en-IN"
    wake_word: str = "Hey Aurix"


config = Config()