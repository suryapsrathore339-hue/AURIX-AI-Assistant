import pytest
from aurix.core.assistant import Aurix
from aurix.intelligence.multilingual import read_only_alias
from aurix.intelligence.localization import localize_telemetry

@pytest.mark.parametrize('text,target',[('storage status','disk'),('system information','system status'),('स्टोरेज कितनी है','disk'),('बैटरी की स्थिति बताओ','battery')])
def test_alias(text,target):
    bot=Aurix()
    assert bot.registry.get(read_only_alias(text,bot.registry)).name==target

@pytest.mark.parametrize('text,marker',[('बैटरी की स्थिति बताओ','बैटरी की स्थिति:'),('battery ka status batao','Battery ki sthiti:')])
def test_localization(text,marker):
    result=localize_telemetry('Battery status: 73% | Charging','battery',text)
    assert marker in result and '73%' in result and 'Charging' not in result

def test_english_and_unrelated_unchanged():
    assert localize_telemetry('Battery status: 73%','battery','battery status')=='Battery status: 73%'
    assert localize_telemetry('Battery status: 73%','other','बैटरी')=='Battery status: 73%'
