from __future__ import annotations

import importlib.util
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
APP_FILE = BASE_DIR / "Give me some credit" / "serve.py"


def _load_app():
    spec = importlib.util.spec_from_file_location("credit_backend_serve", APP_FILE)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Unable to load FastAPI app from {APP_FILE}")

    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except ModuleNotFoundError as exc:
        raise RuntimeError(
            "Missing Python dependency while loading backend. "
            "Run `pip install -r 'Give me some credit/requirements.txt'` in the project environment."
        ) from exc
    return module


_backend = _load_app()
app = _backend.app
available_models = getattr(_backend, 'available_models', {})
default_model_name = getattr(_backend, 'default_model_name', 'rf')


def __getattr__(name: str):
    return getattr(_backend, name)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000, reload=False)