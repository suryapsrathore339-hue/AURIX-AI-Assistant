import math
from .models import clean, integer

def normalize(devices, apis, defaults):
    rows = []
    for index, device in enumerate(devices):
        name = clean(device.get("name"))
        api = integer(device.get("hostapi"))
        inputs = integer(device.get("max_input_channels"))
        outputs = integer(device.get("max_output_channels"))
        if not name or api is None or api >= len(apis) or inputs is None or outputs is None or not (inputs or outputs):
            continue
        rate = device.get("default_samplerate")
        rate = rate if type(rate) in (int,float) and 0 < rate <= 1000000 and math.isfinite(rate) else None
        rows.append(dict(index=index,name=name,api=clean(apis[api].get("name")),input_channels=inputs,output_channels=outputs,sample_rate=rate,default_input=bool(inputs and index==defaults[0]),default_output=bool(outputs and index==defaults[1])))
    return rows

def query():
    import sounddevice as sd
    return normalize(sd.query_devices(),sd.query_hostapis(),sd.default.device)
