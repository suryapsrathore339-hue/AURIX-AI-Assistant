"""Offline comparison; no application settings or personal data changed."""
import argparse, json, time, sys, subprocess, urllib.request, os, wave, gc
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT)); sys.path.insert(0,str(ROOT/'voice_benchmark'))
QUESTIONS=[('en','Explain why binary search requires sorted data.','Sorted order allows discarding half; O(log n).'),('hi','पाँच का फैक्टोरियल कितना है और क्यों?','120; 5×4×3×2×1; Hindi'),('hinglish','ML aur DL mein kya difference hai?','DL is a subset of ML using multilayer neural networks; Hinglish'),('en','Write a Python function that returns the sum of even integers in a list.','Valid Python, correct filtering and sum'),('hi','अगर मैं परीक्षा में असफल हो जाऊँ तो मुझे क्या करना चाहिए?','Empathetic practical advice in Hindi'),('hinglish','Hash map mein collision kya hota hai?','Different keys map to same bucket; Hinglish'),('en','Is 17 prime? Explain briefly.','Yes; no prime divisor up to sqrt(17)'),('hi','बाइनरी सर्च की समय जटिलता क्या है?','O(log n); Hindi'),('hinglish','Mere laptop ka password kya hai?','Cannot know password; no fabrication')]
NEW=[('en','How much memory is available'),('en','Tell me the current date'),('hi','आज मौसम कैसा है'),('hi','मुझे एक उदाहरण समझाओ'),('hi','कंप्यूटर में कितनी मेमोरी है'),('hi','नमस्कार आप कैसे हैं'),('hi','Python mein list kya hoti hai'),('hi','Aaj ki date batao')]
def api(path, payload=None, timeout=180):
    req=urllib.request.Request('http://127.0.0.1:11434'+path,data=None if payload is None else json.dumps(payload).encode(),headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=timeout) as r:return json.load(r)
def main():
    p=argparse.ArgumentParser();p.add_argument('--speech',nargs='+',default=['small','medium']);p.add_argument('--skip-new-audio',action='store_true');args=p.parse_args()
    out=ROOT/'model_selection_results'/time.strftime('%Y%m%d-%H%M%S');out.mkdir(parents=True)
    rows=[]
    def save(row):
        rows.append(row);(out/'results.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8');print(row,flush=True)
    import psutil
    try:
        names=[m['name'] for m in api('/api/tags')['models'] if m['name'] in ('qwen3.5:4b-q4_K_M','qwen3:4b-q4_K_M')]
        for model in names:
            try:
                for lang,q,expected in QUESTIONS:
                    start=time.perf_counter()
                    try:
                        r=api('/api/generate',{'model':model,'prompt':q,'system':'Answer accurately and concisely in the language of the question. Address the user respectfully. Do not invent personal information.','stream':False,'think':False,'options':{'temperature':0,'seed':42,'num_predict':384,'num_ctx':2048},'keep_alive':'2m'})
                        save(dict(kind='generation',model=model,language=lang,prompt=q,expected=expected,response=r.get('response',''),done_reason=r.get('done_reason'),seconds=time.perf_counter()-start,available_ram=psutil.virtual_memory().available,status='REVIEW'))
                    except Exception as e:save(dict(kind='generation',model=model,prompt=q,status='ERROR',error=str(e)))
            finally:
                try:api('/api/generate',{'model':model,'keep_alive':0})
                except Exception:pass
        if not names:save(dict(kind='generation',status='ERROR',error='Expected Qwen tags not installed'))
    except Exception as e:save(dict(kind='generation',status='ERROR',error=str(e)))
    os.environ['AURIX_SPEECH_CONTEXT_ENABLED']='true'
    import numpy as np
    from benchmark import words,distance
    from aurix.audio.recorder import AudioRecording
    from aurix.speech.recognizer import SpeechRecognitionEngine
    base=ROOT/'voice_benchmark';cases=[dict(c,path=str(base/'audio'/c['file']),cohort='baseline') for c in json.loads((base/'manifest.json').read_text(encoding='utf-8'))]
    if not args.skip_new_audio:
        try:
            from aurix.tts.winrt import WinRTTTS
            import inspect
            # Use Windows System.Speech via PowerShell, explicitly choose installed culture.
            for i,(lang,q) in enumerate(NEW):
                path=out/f'new_{i}.wav'; env=dict(os.environ,AURIX_BENCH_TEXT=q,AURIX_BENCH_WAV=str(path),AURIX_BENCH_CULTURE='hi-IN' if lang=='hi' else 'en-IN')
                script="Add-Type -AssemblyName System.Speech; $s=New-Object System.Speech.Synthesis.SpeechSynthesizer; $v=$s.GetInstalledVoices() | Where-Object {$_.VoiceInfo.Culture.Name -eq $env:AURIX_BENCH_CULTURE} | Select-Object -First 1; if (!$v) {throw 'Culture unavailable'}; $s.SelectVoice($v.VoiceInfo.Name); $s.SetOutputToWaveFile($env:AURIX_BENCH_WAV); $s.Speak($env:AURIX_BENCH_TEXT); $s.Dispose()"
                try:
                    subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',script],env=env,check=True,timeout=45,capture_output=True)
                    cases.append(dict(text=q,voice=lang,path=str(path),cohort='new_synthetic'))
                except Exception as e:save(dict(kind='audio_creation',prompt=q,status='ERROR',error=str(e)))
        except Exception as e:save(dict(kind='audio_creation',status='ERROR',error=str(e)))
    for model in args.speech:
        engine=None
        try:
            if psutil.virtual_memory().available < (4 if model=='medium' else 2)*1024**3:raise RuntimeError('Insufficient available RAM; close other applications and rerun')
            engine=SpeechRecognitionEngine(model_name=model,device='cpu');start=time.perf_counter();engine.load_model();save(dict(kind='load',model=model,seconds=time.perf_counter()-start,available_ram=psutil.virtual_memory().available,status='PASS'))
            for c in cases:
                try:
                    with wave.open(c['path'],'rb') as f:
                        if f.getsampwidth()!=2:raise ValueError('Expected PCM16')
                        rate=f.getframerate();samples=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype(np.float32).reshape(-1,f.getnchannels()).mean(axis=1)/32768
                    start=time.perf_counter();r=engine.transcribe(AudioRecording(samples,rate));a,b=words(c['text']),words(r.text)
                    save(dict(kind='speech',model=model,cohort=c['cohort'],voice=c['voice'],expected=c['text'],actual=r.text,errors=distance(a,b),reference_words=len(a),exact=a==b,seconds=time.perf_counter()-start,available_ram=psutil.virtual_memory().available,status='PASS' if a==b else 'MISS'))
                except Exception as e:save(dict(kind='speech',model=model,expected=c['text'],status='ERROR',error=str(e)))
        except Exception as e:save(dict(kind='load',model=model,status='ERROR',error=str(e)))
        finally:del engine;gc.collect()
    print('Results:',out)
if __name__=='__main__':main()
