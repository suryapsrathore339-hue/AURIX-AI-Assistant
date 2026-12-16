"""Explicit system-control grammar and fail-closed input policy."""
import re
from aurix.automation.system_control import AudioController, DisplayController, BatteryController, ResourceController, PowerController

READ = {'volume status': ('audio','status'), 'brightness status': ('display','status'), 'display status': ('display','status'), **{s: ('battery',s) for s in ('battery health','charging status','battery runtime')}, **{s: ('resources',s) for s in ('resource status','cpu diagnostics','memory diagnostics','disk diagnostics','top processes')}}
WRITE = {'mute volume': ('audio','mute'), 'unmute volume': ('audio','unmute'), **{s+' computer': ('power',s) for s in ('lock','sleep','restart','shutdown')}}
NUMERIC = re.compile(r'(set|increase|decrease) (volume|brightness) ([0-9]{1,3})%?')
HELP = 'System controls: ' + '; '.join((*READ, *WRITE, 'set/increase/decrease volume N', 'set/increase/decrease brightness N')) + '. Modifications require typed input; power operations are simulations.'

def parse(text):
    if not isinstance(text,str) or len(text)>500:
        return None
    text = ' '.join(text.lower().split())
    if text in READ:
        return (*READ[text], None, False)
    if text in WRITE:
        return (*WRITE[text], None, True)
    match = NUMERIC.fullmatch(text)
    if match:
        op, target, value = match.groups()
        return ('audio' if target=='volume' else 'display', op, int(value), True)
    if re.match(r'(set|increase|decrease) (volume|brightness)(?: |$)',text) or any(text.startswith(cmd + ' ') for cmd in WRITE):
        return ('invalid','invalid',None,True)
    return None

def fmt(value, suffix='', scale=1):
    return 'unavailable' if value is None else f'{value/scale:.2f}{suffix}'

class SystemControlHandler:
    def __init__(self, *, audio=None, display=None, battery=None, resources=None, power=None, confirm=None):
        self.audio = audio if audio is not None else AudioController()
        self.display = display if display is not None else DisplayController()
        self.battery = battery if battery is not None else BatteryController()
        self.resources = resources
        self.power = power if power is not None else PowerController()
        self.confirm = confirm

    def handle(self, text, *, typed=False, spoken=False):
        request = parse(text)
        if request is None:
            return None
        module, op, value, write = request
        if write and (typed is not True or spoken is not False):
            return 'Access denied, Sir. Type the command explicitly.'
        if module == 'invalid' or (value is not None and not (10 if module=='display' and op=='set' else 0)<=value<=100):
            return 'Invalid parameter, Sir. Use whole percentages (brightness set: 10–100; other values: 0–100).'
        try:
            if module == 'power':
                result = self.power.execute(op, typed=True, confirm=self.confirm)
                return f'{op.capitalize()} simulation completed. No actual power action executed.' if result=='simulated' else f'Power operation {result}, Sir.'
            if module in ('audio','display'):
                result = getattr(self,module).execute(op,value)
                if result.status != 'completed' or result.state is None:
                    return f'{module.capitalize()} operation {result.status}, Sir. Requested state not confirmed.'
                if module=='audio':
                    return f'Volume: {result.state.volume:.1f}%; muted: {result.state.muted}.'
                return f'Brightness: {result.state.brightness}%.'
            if module=='battery':
                b=self.battery.snapshot()
                if op=='battery health':
                    return f"Battery health: {fmt(b.get('health_percent'),'%')}; wear: {fmt(b.get('wear_percent'),'%')}; cycles: {b.get('cycles') if b.get('cycles') is not None else 'unavailable'}."
                if op=='charging status':
                    return f"Battery: {fmt(b.get('percent'),'%')}; plugged: {b.get('plugged')}; charging: {b.get('charging')}; discharging: {b.get('discharging')}."
                return f"Estimated Windows runtime: {fmt(b.get('runtime_seconds'),' min',60)}; energy-based estimate: {fmt(b.get('energy_runtime_seconds'),' min',60)}."
            if self.resources is None:
                self.resources=ResourceController()
            if op=='top processes':
                return 'Top memory consumers (RSS; accessible snapshot):\n'+'\n'.join(f"{p['name']} (PID {p['pid']}): {fmt(p['rss'],' MiB',1024**2)}" for p in self.resources.top_processes(5))
            r=self.resources.snapshot()
            cpu=f"CPU: {r['cpu_percent']}%; physical cores: {r['physical_cores']}; logical cores: {r['logical_cores']}; frequency: {fmt(r['frequency'].current if r['frequency'] else None,' MHz')}."
            mem=f"RAM: {r['memory'].percent}%; available: {fmt(r['memory'].available,' GiB',1024**3)}; swap: {r['swap'].percent}%."
            disk=f"Disk: {r['disk'].percent}%; free: {fmt(r['disk'].free,' GiB',1024**3)}."
            return {'cpu diagnostics':cpu,'memory diagnostics':mem,'disk diagnostics':disk,'resource status':'\n'.join((cpu,mem,disk))}[op]
        except Exception:
            return 'System control unavailable, Sir. Requested state not confirmed.'
