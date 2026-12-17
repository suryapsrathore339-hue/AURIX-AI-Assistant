from types import MappingProxyType
from .models import PeripheralResult
from . import usb_provider,audio_provider,display_provider,network_provider

class PeripheralController:
    def __init__(self, providers=None):
        self._providers = dict(providers if providers is not None else dict(usb=usb_provider.query,audio=audio_provider.query,display=display_provider.query,network=network_provider.query))

    def get(self, category):
        if type(category) is not str or category not in ("usb","audio","microphone","speaker","display","network"):
            return PeripheralResult("rejected",reason="Invalid peripheral category")
        try:
            rows=self._providers["audio" if category in ("microphone","speaker") else category]()
            if category in ("microphone","speaker"):
                key="input_channels" if category=="microphone" else "output_channels"
                rows=[row for row in rows if row[key]>0]
            return PeripheralResult("completed",tuple(MappingProxyType(dict(row)) for row in rows))
        except Exception:
            return PeripheralResult("unavailable",reason="Peripheral provider unavailable")

    def inventory(self):
        return {category:self.get(category) for category in ("usb","audio","display","network")}
