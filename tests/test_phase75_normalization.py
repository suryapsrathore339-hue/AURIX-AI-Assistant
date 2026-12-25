import pytest
from aurix.core.assistant import Aurix
from aurix.intelligence.multilingual import read_only_alias

@pytest.mark.parametrize('text,target',[('Battery status.','battery'),('CPU usage!','cpu'),('RAM usage?','ram'),('Storage status.','disk'),('System information.','system status'),('बैटरी की स्थिति बताओ।','battery')])
def test_read_only_punctuation(text,target):
    bot=Aurix()
    assert bot.registry.get(read_only_alias(text,bot.registry)).name==target

@pytest.mark.parametrize('text',['shutdown!','restart!','delete file.','battery status; shutdown','battery status\n'])
def test_no_action_rewrite(text):
    assert read_only_alias(text,Aurix().registry)==text
