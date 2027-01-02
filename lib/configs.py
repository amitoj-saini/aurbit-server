from pydantic import BaseModel, EmailStr, ValidationError
from lib.initial import CONFIG_DIR
from lib.logger import logger
import traceback
import random
import string
import json
import os

SERVER_CONFIG_FILE = "aurbit-server.json"
DEFAULT_CONFIG = {
    "HOST": "127.0.0.1",
    "PORT": 2872, # ( spells out the word aura on a keypad )
    "PWD": ''.join(random.choice(string.ascii_letters + string.digits) for _ in range(32)),
    "LOCATION_COMBINE_DISTANCE_METERS": 10,
    "TRIP_MAX_IDLE_MINUTES": 10,
}

class Config(BaseModel):
    HOST: str
    PORT: int
    PWD: str
    LOCATION_COMBINE_DISTANCE_METERS: int
    TRIP_MAX_IDLE_MINUTES: int

def verify_config(data, data_type=dict, required=[]):
    if type(data) != data_type: return False

    for option in required:
        if option not in data:
            return False
        
    return True

def fetch_server_config():
    config_path = os.path.join(CONFIG_DIR, SERVER_CONFIG_FILE)
    config = {} # -- default
    try:
        config = json.load(open(config_path, "r"))
    except Exception as e:
        # json syntax error
        logger.error(f"Unable to fetch required fields from config: {config_path} {traceback.format_exc()}")

    migrated_config = False
    if "COMBINE_THRESHOLD" in config:
        if "LOCATION_COMBINE_DISTANCE_METERS" not in config:
            config["LOCATION_COMBINE_DISTANCE_METERS"] = config["COMBINE_THRESHOLD"]
        del config["COMBINE_THRESHOLD"]
        migrated_config = True

    try:
        # verifacation
        Config(**config)
    except ValidationError as e:
        for err in e.errors():
            config[err["loc"][0]] = DEFAULT_CONFIG[err["loc"][0]]
        
        logger.info(f'Added default field {err["loc"][0]} to config')

        file = open(config_path, "w")
        file.write(json.dumps(config, indent=4))
        file.close()

    if migrated_config:
        file = open(config_path, "w")
        file.write(json.dumps(config, indent=4))
        file.close()
    
    return config