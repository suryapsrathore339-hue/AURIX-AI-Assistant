import pytest
from aurix.automation.system_control.power import PowerController

@pytest.mark.parametrize('op',['lock','sleep','restart','shutdown'])
@pytest.mark.parametrize('approval',[True,False,None,1,'YES'])
def test_confirmation(op,approval):
    assert PowerController().execute(op,typed=True,confirm=lambda _:approval)==('simulated' if approval is True else 'cancelled')

@pytest.mark.parametrize('op',['lock','sleep','restart','shutdown','unknown',None])
def test_denied(op):
    assert PowerController().execute(op,confirm=lambda _:pytest.fail('confirmation called'))=='rejected'
