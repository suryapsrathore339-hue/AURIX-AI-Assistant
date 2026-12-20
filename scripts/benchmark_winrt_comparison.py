"""Compare verified one-shot with optional persistent synthesis, no playback."""
from statistics import median
from time import perf_counter
from aurix.tts.winrt import WinRTTTS

SAMPLES=(("English","en","Good evening, Mr. Rathore."),
         ("Hindi","hi","नमस्ते सर। बताइए, कैसे मदद करूँ?"),
         ("Hinglish","hinglish","Aap kaise hain, Sir?"))

def main():
    old,new=WinRTTTS(),WinRTTTS(persistent=True)
    methods=(("one-shot",old),("persistent",new))
    try:
        for label,language,text in SAMPLES:
            timings={name:[] for name,_ in methods}
            metadata={}
            for i in range(6):
                for name,backend in (methods if i%2==0 else methods[::-1]):
                    start=perf_counter()
                    result=backend.synthesize(text,language)
                    timings[name].append((perf_counter()-start)*1000)
                    metadata[name]=(result.voice,result.locale)
            a,b=(median(timings[name][1:]) for name,_ in methods)
            match=metadata["one-shot"]==metadata["persistent"]
            print(f"{label}: baseline={a:.2f} ms optimized={b:.2f} ms speedup={a/b:.2f}x voice_match={match}")
            print(f"  first samples: {timings['one-shot'][0]:.2f} / {timings['persistent'][0]:.2f} ms; voice={metadata['persistent']}")
            if not match:
                raise RuntimeError("Voice selection regression")
    finally:
        old.close()
        new.close()
    print("Both backends closed")

if __name__=="__main__":
    main()
