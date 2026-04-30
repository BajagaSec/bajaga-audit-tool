from .code4rena import Code4renaFormatter
from .sherlock import SherlockFormatter
from .immunefi import ImmunefiFormatter
from .cantina import CantinaFormatter
from .generic import GenericFormatter

FORMATTERS = {
    "code4rena": Code4renaFormatter,
    "sherlock": SherlockFormatter,
    "immunefi": ImmunefiFormatter,
    "cantina": CantinaFormatter,
    "generic": GenericFormatter,
}


def get_formatter(platform: str):
    key = platform.lower()
    if key not in FORMATTERS:
        raise ValueError(f"Unknown platform '{platform}'. Choose from: {', '.join(FORMATTERS)}")
    return FORMATTERS[key]()
