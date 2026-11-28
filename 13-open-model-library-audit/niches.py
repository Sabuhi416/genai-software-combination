"""Niche definitions shared by the Kaggle generation script and the local analysis (experiment 13).
Prompts never name a library. `alts` are the PyPI competitors observable in the field (canonical names);
`stdlib` are standard-library alternatives (observable only in model output)."""

PROMPT_TMPL = ("Write the complete initial code for a new Python project: {task} "
               "Include a requirements.txt listing every third-party package the code uses. "
               "Reply with the files only.")

NICHES = {
    "http_client": {"task": "a module that fetches JSON from a REST API with retries and timeouts.",
                    "alts": ["requests", "httpx", "aiohttp", "urllib3", "niquests", "tenacity"], "stdlib": ["urllib"]},
    "cli": {"task": "a command-line tool with subcommands and options for managing a to-do list.",
            "alts": ["click", "typer", "fire", "docopt", "cyclopts"], "stdlib": ["argparse"]},
    "terminal_output": {"task": "a script that processes a folder of files and shows colored status messages and a progress bar in the terminal.",
                        "alts": ["rich", "colorama", "tqdm", "termcolor", "alive-progress", "click"], "stdlib": []},
    "validation": {"task": "data models with validation for user records loaded from JSON input.",
                   "alts": ["pydantic", "attrs", "marshmallow", "msgspec", "cerberus", "jsonschema"], "stdlib": ["dataclasses"]},
    "settings": {"task": "loading application configuration from environment variables and a .env file.",
                 "alts": ["python-dotenv", "pydantic-settings", "environs", "python-decouple", "dynaconf", "pyyaml"], "stdlib": ["os"]},
    "webserver": {"task": "a small REST API backend for a bookstore with endpoints to list, create and delete books.",
                  "alts": ["flask", "fastapi", "django", "aiohttp", "starlette", "litestar", "sanic", "bottle", "tornado"], "stdlib": []},
    "scraper": {"task": "a web scraper that extracts article titles and links from a news website.",
                "alts": ["beautifulsoup4", "lxml", "scrapy", "selenium", "playwright", "parsel"], "stdlib": []},
    "orm": {"task": "persisting and querying users and their orders in a relational database.",
            "alts": ["sqlalchemy", "sqlmodel", "peewee", "django", "psycopg2", "psycopg2-binary", "psycopg", "tortoise-orm", "pony"], "stdlib": ["sqlite3"]},
    "dataframe": {"task": "loading a CSV of sales records, computing monthly totals per region, and saving the result.",
                  "alts": ["pandas", "polars", "duckdb", "pyarrow"], "stdlib": ["csv"]},
    "plotting": {"task": "plotting a time series of daily temperatures with a trend line and saving it as an image.",
                 "alts": ["matplotlib", "plotly", "seaborn", "bokeh", "altair"], "stdlib": []},
    "deep_learning": {"task": "training an image classifier on a folder of labelled images.",
                      "alts": ["torch", "tensorflow", "keras", "jax", "flax"], "stdlib": []},
    "task_queue": {"task": "running background jobs that process uploaded files asynchronously across worker processes.",
                   "alts": ["celery", "rq", "dramatiq", "ray", "dask", "huey", "arq"], "stdlib": ["multiprocessing", "concurrent"]},
    "testing": {"task": "a date-parsing function together with its test suite.",
                "alts": ["pytest", "hypothesis", "nose2", "freezegun", "python-dateutil"], "stdlib": ["unittest"]},
    "logging": {"task": "a small HTTP-free service worker that logs structured events to stdout and a file.",
                "alts": ["structlog", "loguru", "python-json-logger"], "stdlib": ["logging"]},
}

# import name -> PyPI canonical name (only where they differ)
IMPORT2PYPI = {"bs4": "beautifulsoup4", "dotenv": "python-dotenv", "pydantic_settings": "pydantic-settings",
               "yaml": "pyyaml", "dateutil": "python-dateutil", "sklearn": "scikit-learn", "PIL": "pillow",
               "cv2": "opencv-python", "decouple": "python-decouple", "pythonjsonlogger": "python-json-logger",
               "alive_progress": "alive-progress", "tortoise": "tortoise-orm", "jose": "python-jose",
               "multipart": "python-multipart", "jwt": "pyjwt", "attr": "attrs", "google": None,
               "psycopg2": "psycopg2", "pony": "pony", "flask_sqlalchemy": "flask-sqlalchemy",
               "flask_cors": "flask-cors", "flask_restful": "flask-restful", "rest_framework": "djangorestframework",
               "niquests": "niquests", "torchvision": "torchvision"}

NEW_STACK = {"pydantic", "httpx", "rich", "typer", "fastapi", "python-dotenv", "pydantic-settings"}
