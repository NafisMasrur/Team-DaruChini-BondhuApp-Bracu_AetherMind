"""Optional features, each in its own module here (review.py, xp.py, heatmap.py, exam.py).

A module that is present is plugged in: its router is mounted and its startup step runs. A module that is
missing (for example after `git revert` of that feature's commit) is skipped. Whether a present feature
answers is decided by its FEATURE_<NAME> switch (see config.feature_on): off means 404 and no side effects.
Features only add their own tables; they never change existing ones.
"""
import importlib
import logging
from types import ModuleType

from fastapi import HTTPException

from ..config import FEATURES, feature_on

log = logging.getLogger("bondhu.features")


def installed() -> dict[str, ModuleType]:
    mods = {}
    for name in FEATURES:
        try:
            mods[name] = importlib.import_module(f"{__name__}.{name}")
        except ModuleNotFoundError as e:
            if e.name != f"{__name__}.{name}":  # a real missing dependency inside the module: don't hide it
                raise
    return mods


def require(name: str):
    """Router dependency: answer 404 while the feature is switched off."""
    def check():
        if not feature_on(name):
            raise HTTPException(404, f"The {name} feature is switched off")
    return check


def startup(engine) -> None:
    for name, mod in installed().items():
        if feature_on(name) and hasattr(mod, "on_startup"):
            try:
                mod.on_startup(engine)
            except Exception:  # an optional feature must never stop the app from starting
                log.exception("Startup step of feature %s failed", name)


def status() -> dict:
    mods = installed()
    return {name: {"installed": name in mods, "on": name in mods and feature_on(name)} for name in FEATURES}
