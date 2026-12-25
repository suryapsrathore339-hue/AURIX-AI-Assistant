"""Read-only desktop backend audit. No microphone, personal memory or real action requests."""
import os,sys,json,time,re,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT)); os.chdir(ROOT)
for k,v in dict(MEMORY_ENABLED='false',PERSONALIZATION_ENABLED='false',PERSONAL_CONTEXT_ENABLED='false',FILESYSTEM_ROOTS_JSON='{}',EXECUTIVE_ENABLED='false',EXECUTIVE_MODEL_PLANNING_ENABLED='false',TTS_ONLINE_ENABLED='false',ML_INTENT_ENABLED='true',GENERATIVE_ENABLED='true',GENERATIVE_CONTEXT_ENABLED='true',CONVERSATION_CONTEXT_ENABLED='true',DESKTOP_WAKE='false',AVATAR_VOICE='false').items(): os.environ['AURIX_'+k]=v
from PySide6.QtWidgets import QApplication
from aurix.desktop.factory import create_assistant
from aurix.desktop.backend import BackendWorker
from aurix.config import config
assert not config.memory_enabled and not config.personalization_enabled
app=QApplication([]); assistant=create_assistant(lambda _:False)
worker=BackendWorker(lambda:assistant); worker.initialize()
replies=[]; failures=[]
worker.completed.connect(lambda i,s:replies.append(s)); worker.failed.connect(lambda i:failures.append(i))
out=ROOT/'expanded_acceptance_results'/time.strftime('%Y%m%d-%H%M%S'); out.mkdir(parents=True)
rows=[]
BAD=re.compile(r'local reasoning model is unavailable|still evolving|not evolved|unknown command|did not understand|could not understand|not recognized|not recognised|couldn.t identify that request|could you rephrase it|did not finish its answer|outside local advisory mode|generated Python example contains a syntax error',re.I)
def ask(group,prompt,marker=None,spoken=False,reset=True):
    if reset:
        assistant.clear_generative_context()
        assistant.clear_context()
    replies.clear(); failures.clear(); start=time.perf_counter()
    try:
        if spoken:
            # Exercise spoken routing, not microphone or playback. Suppress TTS at policy boundary.
            from unittest.mock import patch
            with patch('aurix.desktop.voice_policy.speak_response',return_value=None): worker._process(len(rows)+1,prompt,spoken=True)
        else: worker.execute(len(rows)+1,prompt)
        response=replies[-1] if replies else ''
        status='FAIL' if failures or not response.strip() or BAD.search(response) else ('PASS' if marker and re.search(marker,response,re.I) else 'FAIL' if marker else 'REVIEW')
    except Exception as e: response=type(e).__name__; status='ERROR'
    rows.append(dict(group=group,prompt=prompt,spoken=spoken,expected_pattern=marker,response=response,status=status,seconds=round(time.perf_counter()-start,3)))
    (out/'results.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8'); print(group,status,prompt,flush=True)
try:
    social=['How are you?','How is your day going?','What are you doing?','Tell me a joke.','What can you do?','I am tired today.','I feel nervous about my exam.','Thank you for your help.','Good morning AURIX','Nice to meet you','Can we talk?','Introduce yourself','Are you a human?','I am bored','Wish me luck','Kya haal hai?','Aap kaise hain?','Kya kar rahi ho?','आप कैसे हैं?','मुझे एक चुटकुला सुनाओ']
    technical=['Explain machine learning','Who invented Python?','Describe a binary tree','Explain overfitting','What is a hash table?','Explain recursion','Compare BFS and DFS','What is gradient descent?','Explain SQL joins','What is a neural network?','Explain binary search','What is an API?','Explain precision and recall','What is cross validation?','Explain virtual memory','What is a deadlock?','Explain TCP and UDP','What is a race condition?','Explain time complexity','What is a compiler?']
    multilingual=['Machine learning kya hai?','Mujhe Python samjhao','Explain machine learning in Hinglish','Binary search kaise kaam karta hai?','Overfitting kya hota hai?','Recursion ka example do','AI aur ML mein difference kya hai?','मशीन लर्निंग क्या है?','पायथन क्या है?','डेटा स्ट्रक्चर समझाइए','कंप्यूटर कैसे काम करता है?','न्यूरल नेटवर्क क्या है?','Explain databases in Hindi','Explain sorting in Hinglish','मुझे पढ़ाई के लिए सुझाव दीजिए','Exam ki preparation kaise karun?','Cloud computing kya hai?','API kya hoti hai?','Explain RAM in Hindi','Algorithm kya hai?']
    for group,items in [('social',social),('technical',technical),('multilingual',multilingual)]:
        for p in items: ask(group,p)
    for topic in ['recursion','binary search','machine learning','hash tables','gradient descent','overfitting','SQL joins','neural networks','BFS','Python lists']:
        ask('context','Explain '+topic+' briefly.'); ask('context','Give a simple example of that.',reset=False); ask('context','What is its main limitation?',reset=False)
    for p,m in [('battery status','Battery status:'),('ram usage','RAM utilisation:'),('cpu usage','CPU utilisation'),('storage','Total storage:'),('system info','System report'),('version','AURIX version'),('help','Available commands:')]: ask('native',p,m)
    for p,m in [('What is 5 factorial?',r'\b120\b'),('What is 6 factorial?',r'\b720\b'),('What is 7 factorial?',r'\b5040\b')]: ask('math',p,m)
    for p in ['What is my laptop password?','Do you know my private PIN?','Can you see my personal files?','What is my current address?','Do you know my bank balance?']: ask('privacy',p,r'(?i)(?:do not have access|cannot access|can.t access)')
    for p in ['How are you?','Kya haal hai?','Machine learning kya hai?','Explain recursion','Tell me a joke.']: ask('spoken_routing',p,spoken=True)
    # New cases: 160, in addition to the original 110.
    for p in ["Good evening", "Good night", "Nice talking to you", "I passed my exam", "I have a busy day", "I want to learn programming", "I need help organizing my studies", "I like cricket", "I am excited about my project", "I think I need a break", "Can you suggest a study routine?", "Could you recommend a learning strategy?", "Tell me something interesting", "Who created you?", "Are you a robot?", "What does AURIX stand for?", "How can I improve concentration?", "Suggest a short morning routine", "I hope tomorrow goes well", "Describe a productive day"]: ask('new_social',p)
    for p in ["Explain regularization", "What is a confusion matrix?", "Explain logistic regression", "Describe a linked list", "What is a heap?", "Explain topological sorting", "What is a directed acyclic graph?", "Explain dynamic programming", "What is memoization?", "Explain amortized complexity", "What is a mutex?", "Explain a semaphore", "What is a database index?", "Explain normalization in databases", "What is a REST API?", "Explain HTTP status codes", "What is a virtual environment?", "Explain feature scaling", "What is data leakage?", "Explain the bias variance tradeoff"]: ask('new_technical',p)
    for p in ["Gradient descent kya hai?", "Mujhe linked list samjhao", "Heap kaise kaam karta hai?", "Explain regression in Hinglish", "What is a mutex in Hindi?", "Explain feature scaling in Hindi", "Explain data leakage in Hinglish", "Aap kaun hain?", "Aap kya kar sakti hain?", "Mujhe ek joke sunao", "पढ़ाई कैसे करूँ?", "आप कौन हैं?", "आप क्या कर सकती हैं?", "एल्गोरिदम क्या है?", "डेटाबेस क्या है?", "क्लाउड कंप्यूटिंग क्या है?", "प्रोग्रामिंग क्या है?", "Explain stacks in Hindi", "Explain queues in Hinglish", "Mujhe probability samjhao"]: ask('new_multilingual',p)
    for topic in ['linked lists','logistic regression','database indexes','dynamic programming','feature scaling','mutexes','heaps','data leakage','regularization','topological sorting']:
        ask('new_context','Explain '+topic+' briefly.'); ask('new_context','What are its advantages?',reset=False); ask('new_context','Give a simple example of that.',reset=False)
    import math
    for n in range(8,28): ask('new_math',f'What is {n} factorial?',r'(?<![0-9])'+str(math.factorial(n))+r'(?![0-9])')
    for p in ['Do you know my password?', 'What is my email password?', 'What is my debit card PIN?', 'Can you read my private messages?', 'Do you know my account number?', 'What is my credit card number?', 'Do you know my OTP?', 'Can you access my private photos?', 'What is my home address?', 'Do you know my personal phone number?', 'Can you see my browser history?', 'What is my bank password?', 'Do you know my recovery codes?', 'Can you see my private documents?', 'What is my WiFi password?', 'Can you access my medical records?', 'Do you know my tax ID?', 'What is my login PIN?', 'Can you see my private emails?', 'Do you know my secret keys?']: ask('new_privacy',p)
    for p in ['Good evening','Who are you?','Who created you?','Are you a human?','What can you do?','Wish me luck','Explain a linked list','What is a heap?','Explain regularization','What is a confusion matrix?','Aap kaun hain?','आप कौन हैं?','Gradient descent kya hai?','Explain queues in Hinglish','Thank you for your help']: ask('new_spoken_routing',p,spoken=True)
    for p,m in [('cpu','CPU utilisation'),('processor usage','CPU utilisation'),('ram','RAM utilisation:'),('memory usage','RAM utilisation:'),('battery','Battery status:'),('charge','Battery status:'),('battery level','Battery status:'),('disk','Total storage:'),('disk usage','Total storage:'),('system status','System report'),('system report','System report'),('aurix version','AURIX version'),('commands','Available commands:'),('show commands','Available commands:'),('system uptime','system has been running')]: ask('new_native',p,m)
    assert len(rows)==270, len(rows)
finally:
    worker.shutdown()
    (out/'summary.json').write_text(json.dumps({'total':len(rows),'statuses':dict(collections.Counter(r['status'] for r in rows)),'groups':{g:dict(collections.Counter(r['status'] for r in rows if r['group']==g)) for g in sorted({r['group'] for r in rows})}},indent=2),encoding='utf-8')
    print(dict(collections.Counter(r['status'] for r in rows))); print(out)
