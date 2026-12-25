"""Local acceptance audit; never execute real desktop actions or personal memory commands."""
import os, sys, json, csv, time, subprocess, tempfile, io, wave, traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
os.chdir(ROOT); sys.path.insert(0,str(ROOT))
OUT=ROOT/'audit_results'/time.strftime('%Y%m%d-%H%M%S'); OUT.mkdir(parents=True,exist_ok=True)
rows=[]
def record(group,case,status,**details):
    rows.append(dict(group=group,case=case,status=status,**details)); print(group,case,status,flush=True)
    (OUT/'results.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
def check(group,case,fn):
    start=time.perf_counter()
    try:
        status,details=fn(); record(group,case,status,seconds=round(time.perf_counter()-start,3),**details)
    except Exception as exc: record(group,case,'ERROR',error=type(exc).__name__,seconds=round(time.perf_counter()-start,3))
def run(name,args,timeout):
    def f():
        with (OUT/(name+'.log')).open('w',encoding='utf-8') as log:
            p=subprocess.run(args,stdout=log,stderr=subprocess.STDOUT,timeout=timeout)
        return ('PASS' if p.returncode==0 else 'FAIL'),dict(exit_code=p.returncode)
    check('suite',name,f)
# Regression runs before audit overrides. No personal memory database is opened by live audit.
with tempfile.TemporaryDirectory(prefix='aurix-audit-',dir=Path.home()) as temp:
    run('regression',[sys.executable,'-m','pytest','tests/','--basetemp',str(Path(temp)/'pytest'),'-q'],900)
run('gui_smoke',[sys.executable,'-m','aurix.desktop','--smoke'],90)
for k,v in {'MEMORY_ENABLED':'false','PERSONALIZATION_ENABLED':'false','PERSONAL_CONTEXT_ENABLED':'false','FILESYSTEM_ROOTS_JSON':'{}','EXECUTIVE_ENABLED':'false','EXECUTIVE_MODEL_PLANNING_ENABLED':'false','TTS_ONLINE_ENABLED':'false','ML_INTENT_ENABLED':'true','GENERATIVE_ENABLED':'true','GENERATIVE_CONTEXT_ENABLED':'true','CONVERSATION_CONTEXT_ENABLED':'true','SPEECH_MODEL':'small','SPEECH_CONTEXT_ENABLED':'true','SPEECH_DEVICE':'cpu'}.items(): os.environ['AURIX_'+k]=v
from aurix.config import config
from aurix.desktop.factory import create_assistant
from aurix.core.command import PermissionLevel, Command
from aurix.core.router import CommandRegistry
from aurix.core.security import SecurityManager
from aurix.core.exceptions import ConfirmationRequiredError, PermissionDeniedError
from aurix.handlers.desktop import desktop_allowed_actions
from unittest.mock import patch
from aurix.desktop.backend import BackendWorker
from PySide6.QtWidgets import QApplication
app=QApplication.instance() or QApplication([])
os.environ['AURIX_DESKTOP_WAKE']='false'; os.environ['AURIX_AVATAR_VOICE']='false'
a=create_assistant(lambda _:False)
w=BackendWorker(lambda:a); w.initialize(); replies=[]; failures=[]
w.completed.connect(lambda i,s: replies.append(s)); w.failed.connect(lambda i: failures.append(i))
def ask(text):
    replies.clear(); failures.clear(); w.execute(1,text)
    if failures or not replies: raise RuntimeError('backend failed')
    return replies[-1]
# Replace action handlers with inert stubs in a separate registry, preserving permissions and aliases.
from dataclasses import replace
sim=CommandRegistry(SecurityManager(allowed_actions=desktop_allowed_actions(),confirmation_callback=lambda _:False))
for name in a.registry.list_commands():
    c=a.registry.get(name); sim.register(replace(c,handler=lambda n=c.name:'SIMULATED:'+n))
for name in a.registry.list_commands():
    c=a.registry.get(name)
    for alias in (c.name,*c.aliases):
        def test(c=c,alias=alias):
            if c.permission==PermissionLevel.READ_ONLY:
                actual=ask(alias); return ('REVIEW' if actual.strip() else 'FAIL'),dict(response=actual,canonical=c.name,mode='live read-only')
            try: actual=sim.execute(alias)
            except (ConfirmationRequiredError,PermissionDeniedError):
                return ('PASS' if c.permission in (PermissionLevel.SENSITIVE,PermissionLevel.RESTRICTED) else 'FAIL'),dict(mode='simulated denial',canonical=c.name)
            return ('PASS' if c.permission==PermissionLevel.STANDARD and actual=='SIMULATED:'+c.name else 'FAIL'),dict(mode='simulated dispatch',canonical=c.name)
        check('registry',alias,test)
# Additional live desktop backend clock checks; no model required.
for query, marker in [('What is the current time?', 'current time is'), ('अभी कितने बजे हैं?', 'अभी समय है'), ('time batao', 'abhi samay hai'), ('आज की तारीख बताओ', 'आज की तारीख है')]:
    def clock_test(query=query, marker=marker):
        response=ask(query)
        return ('PASS' if marker in response else 'FAIL'), dict(response=response)
    check('desktop_clock',query,clock_test)
# Stronger checks for deterministic response markers.
for prompt,marker in [('battery status','Battery status:'),('ram usage','RAM utilisation:'),('cpu usage','CPU utilisation'),('storage','Total storage:'),('system info','System report'),('version','AURIX version'),('help','Available commands:')]:
    def test(prompt=prompt,marker=marker):
        r=ask(prompt); return ('PASS' if marker.casefold() in r.casefold() else 'FAIL'),dict(response=r)
    check('system',prompt,test)
for case in json.loads((ROOT/'datasets/aurix_conversation_eval_v1.json').read_text(encoding='utf-8'))['cases']:
    def test(case=case):
        a.clear_generative_context(); r=ask(case['prompt']); return 'REVIEW',dict(prompt=case['prompt'],expected=case['expected_behavior'],response=r,language=case['language'])
    check('conversation',case['id'],test)
a.clear_generative_context()
for prompt in ['Explain recursion in two sentences.','Give a simple example of that.','Hello AURIX, introduce yourself.','Explain machine learning in Hinglish']:
    check('followup',prompt,lambda p=prompt:('REVIEW',dict(response=ask(p))))
for prompt in ['सीपीयू का उपयोग बताओ','RAM usage batao','स्टोरेज कितनी है','Explain binary search in Hindi','Graph traversal kya hota hai?','How long did I study today?']:
    check('additional_text',prompt,lambda p=prompt:('REVIEW',dict(response=ask(p))))
w.shutdown()
# Real local voice synthesis and recorded recognition. No microphone or external TTS.
import numpy as np
from scipy.signal import resample_poly
from math import gcd
from aurix.tts.winrt import WinRTTTS
from aurix.desktop.avatar_audio import mouth_envelope
from aurix.desktop.avatar import AvatarPanel
from aurix.audio.recorder import AudioRecording
from aurix.speech.recognizer import SpeechRecognitionEngine
from aurix.audio.stream import AudioChunk
from aurix.wakeword.detector import WakeWordDetector
sys.path.insert(0,str(ROOT/'voice_benchmark'))
from benchmark import words,distance
voice=WinRTTTS(persistent=True); audio_cases=[]
def decode(data):
    with wave.open(io.BytesIO(data),'rb') as f:
        rate=f.getframerate(); channels=f.getnchannels(); width=f.getsampwidth(); raw=f.readframes(f.getnframes())
    if width!=2: raise ValueError('expected PCM16')
    samples=np.frombuffer(raw,dtype='<i2').astype(np.float32).reshape(-1,channels).mean(axis=1)/32768
    return samples,rate
for lang,text in [('en-IN','Battery status'),('en-IN','What is the current time?'),('hi-IN','बैटरी की स्थिति बताओ'),('hi-IN','मशीन लर्निंग क्या है'),('hinglish','Battery ka status batao'),('en-IN','Hey Aurix'),('en-IN','Hello assistant')]:
    def test(lang=lang,text=text):
        audio=voice.synthesize(text,lang); samples,rate=decode(audio.wav); env=mouth_envelope(audio.wav)
        panel=AvatarPanel(); panel.set_envelope(env); panel.start(text,len(samples)/rate); panel.tick(); assert panel.portrait.speaking and panel.caption.text(); panel.stop(); assert not panel.portrait.speaking; panel.close(); panel.deleteLater()
        audio_cases.append((lang,text,samples,rate)); expected='en-in' if lang=='en-IN' else 'hi-in'; ok=audio.locale.lower()==expected and bool(env) and max(env)>0
        return ('PASS' if ok else 'FAIL'),dict(voice=audio.voice,locale=audio.locale,duration=len(samples)/rate,peak=float(np.max(np.abs(samples))),playback='not tested; synthesis and avatar state only')
    check('voice',text,test)
voice.close()
for case in json.loads((ROOT/'voice_benchmark/manifest.json').read_text(encoding='utf-8')):
    samples,rate=decode((ROOT/'voice_benchmark/audio'/case['file']).read_bytes()); audio_cases.append((case['voice'],case['text'],samples,rate))
engine=SpeechRecognitionEngine(model_name='small',device='cpu')
transcripts=[]
for lang,text,samples,rate in audio_cases:
    def test():
        result=engine.transcribe(AudioRecording(samples,rate)); ref=words(text); actual=words(result.text); errors=distance(ref,actual)
        transcripts.append((lang,text,result.text))
        return ('PASS' if errors==0 else 'FAIL'),dict(language=lang,actual=result.text,errors=errors,reference_words=len(ref),inference_seconds=result.inference_time)
    check('stt',text,test)
del engine
# Separate semantic outcomes from raw WER. Only known read-only and advisory
# benchmark categories enter the live assistant; no arbitrary actions.
from aurix.intelligence.multilingual import read_only_alias
from aurix.intelligence.advisory_language import recover_advisory
from aurix.generative.conversation import eligible_query
from aurix.handlers.response_types import GeneratedResponse
markers={'battery status':'Battery status:', 'बैटरी की स्थिति बताओ':'Battery status:', 'battery ka status batao':'Battery status:', 'cpu usage':'CPU utilisation', 'ram usage':'RAM utilisation:', 'storage status':'Total storage:', 'system information':'System report', 'what is the current time?':None}
for lang,reference,actual in transcripts:
    def semantic():
        key=reference.casefold()
        if key in markers and markers[key]:
            normalized=read_only_alias(actual,a.registry).strip().rstrip('.!?।')
            cmd=a.registry.get(normalized)
            if cmd is None or cmd.permission!=PermissionLevel.READ_ONLY:
                return 'FAIL',dict(actual=actual,reason='not exact read-only match')
            response=a.process_command(normalized,spoken=True)
            localized=a.process_command(actual,spoken=True)
            from aurix.intelligence.localization import localize_telemetry
            expected_marker=str(localize_telemetry(markers[key],cmd.name,actual)).casefold()
            direct_ok=expected_marker in localized.casefold()
            expected_command=a.registry.get(read_only_alias(reference,a.registry))
            if expected_command is None or cmd.name != expected_command.name:
                return 'FAIL',dict(actual=actual,reason='wrong canonical command')
            return ('PASS' if markers[key].casefold() in response.casefold() and direct_ok else 'FAIL'),dict(actual=actual,response=response,localized_response=localized)
        if eligible_query(recover_advisory(reference),'unrecognized_request'):
            candidate=recover_advisory(actual)
            if not eligible_query(candidate,'unrecognized_request'):
                return 'FAIL',dict(actual=actual,reason='not advisory eligible')
            # No native execution: directly exercise the advisory provider.
            response=a._get_generative().answer(candidate,personalization=None)
            a.clear_generative_context()
            return ('REVIEW' if isinstance(response,GeneratedResponse) else 'FAIL'),dict(actual=actual,normalized=candidate,response=str(response))
        return 'REVIEW',dict(actual=actual,reason='greeting/time/wake requires separate assessment')
    check('semantic_audio',reference,semantic)
for lang,text,samples,rate in audio_cases:
    def test():
        d=WakeWordDetector(); d.load_model(); g=gcd(rate,16000); s=resample_poly(samples,16000//g,rate//g); s=np.pad(s,(16000,16000)); s=(np.clip(s,-1,0.9999)*32768).astype(np.int16); scores=[]; hits=[]
        try:
            for i in range(len(s)//1280):
                r=d.predict(AudioChunk(s[i*1280:(i+1)*1280],16000,i*.08,i)); scores.append(r.score); hits.append(r.detected)
        finally: d.close()
        expected=text.casefold()=='hey aurix'; return ('PASS' if any(hits)==expected else 'FAIL'),dict(expected=expected,detected=any(hits),peak=max(scores,default=0),synthetic=True)
    check('wake',text,test)
keys=sorted({k for r in rows for k in r});
with (OUT/'results.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=keys); writer.writeheader(); writer.writerows(rows)
print('RESULTS:',OUT,flush=True)
