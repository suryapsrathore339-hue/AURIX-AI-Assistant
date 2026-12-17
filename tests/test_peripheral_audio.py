import pytest
from aurix.automation.peripherals.audio_provider import normalize
@pytest.mark.parametrize("inputs,outputs",[(1,0),(0,2),(2,2),(8,0),(0,8)])
def test_channels(inputs,outputs):
    row=dict(name="Device",hostapi=0,max_input_channels=inputs,max_output_channels=outputs,default_samplerate=48000)
    result=normalize([row],[dict(name="WASAPI")],[0,0])[0]
    assert result["default_input"]==bool(inputs)
    assert result["default_output"]==bool(outputs)
@pytest.mark.parametrize("rate",[None,-1,0,float("nan"),float("inf"),True,"48000"])
def test_invalid_rate(rate):
    row=dict(name="Device",hostapi=0,max_input_channels=1,max_output_channels=0,default_samplerate=rate)
    assert normalize([row],[dict(name="MME")],[0,0])[0]["sample_rate"] is None
