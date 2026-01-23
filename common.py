import dotenv

dotenv_name = ".env"
dotenv_path = dotenv.find_dotenv(dotenv_name)

def getFromEnv(key: str) -> str:
    return dotenv.get_key(dotenv_path, key)