import os

from is1proyect2026_grupo29 import create_app, main
from is1proyect2026_grupo29.config import Config, config_by_name

app = create_app(
    config_by_name.get(os.getenv("APP_ENV", "development"), Config)
)

if __name__ == "__main__":
    main(app)
