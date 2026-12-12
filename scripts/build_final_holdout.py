
"""Build the frozen AURIX evaluation holdout."""

from pathlib import Path
from collections import Counter

import pandas as pd

from aurix.intelligence.features import normalize_text


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "datasets" / "intents"

# Five distinct examples per supported intent per language.
# Language order: English, Hindi, Hinglish.

EXAMPLES = {
    "system.battery": [
        "Will my laptop need charging soon",
        "Read the remaining battery percentage",
        "Give me the present charge reading",
        "Is there much battery power remaining",
        "Display the current battery reserve",

        "लैपटॉप की बैटरी का प्रतिशत दिखाइए",
        "अभी कितनी बैटरी शेष है",
        "चार्ज का वर्तमान स्तर बताइए",
        "मेरे लैपटॉप में बची हुई बैटरी दिखाओ",
        "बैटरी का ताजा आंकड़ा दीजिए",

        "Laptop ka charge level dikha do",
        "Abhi battery percentage kya chal raha",
        "Kitni battery remaining hai boss",
        "Bacha hua charge check karoge",
        "Mere laptop ki battery reading do",
    ],

    "system.cpu": [
        "Read the current processor utilization",
        "Is the CPU particularly busy right now",
        "Give me a processor workload reading",
        "Display the percentage of CPU being used",
        "How occupied is the central processor",

        "प्रोसेसर का वर्तमान उपयोग दिखाइए",
        "सीपीयू कितना व्यस्त चल रहा है",
        "प्रोसेसर के उपयोग का प्रतिशत बताओ",
        "अभी सीपीयू पर कितना काम है",
        "सीपीयू की वर्तमान रीडिंग दीजिए",

        "Abhi CPU kitna busy chal raha",
        "Processor utilization dikha dena",
        "CPU ka present workload kya hai",
        "Processor kitne percent use ho raha",
        "Zara CPU ki reading nikalna",
    ],

    "system.ram": [
        "Report the amount of occupied RAM",
        "How much working memory remains available",
        "Give me the current memory utilization",
        "Read the available physical memory",
        "Display my RAM consumption figures",

        "रैम के उपयोग का आंकड़ा दीजिए",
        "कंप्यूटर में उपलब्ध रैम कितनी है",
        "अभी कितनी रैम व्यस्त है",
        "खाली मेमोरी का विवरण दिखाओ",
        "रैम की वर्तमान खपत बताइए",

        "Abhi RAM ka consumption kitna hai",
        "Available physical memory dikhao",
        "Kitne GB RAM use ho rahe",
        "Meri RAM ki reading nikal do",
        "Memory ka current utilization bataiye",
    ],

    "system.disk": [
        "Report the unused space on my computer drive",
        "Display the remaining storage capacity",
        "How full is my local drive",
        "Give me the disk occupancy figures",
        "Read the available space on this machine",

        "कंप्यूटर की खाली स्टोरेज दिखाइए",
        "डिस्क पर उपलब्ध स्थान कितना है",
        "मेरी ड्राइव कितनी भरी हुई है",
        "स्टोरेज की वर्तमान खपत बताओ",
        "डिस्क में शेष क्षमता दिखाइए",

        "Drive kitni bhar chuki hai",
        "Storage ka remaining capacity bataiye",
        "Meri disk ka consumption dikhao",
        "Kitne GB storage available hain",
        "Local drive ki free space reading do",
    ],

    "system.info": [
        "Give me an overview of this computer",
        "Display the specifications of my machine",
        "Report the configuration of this laptop",
        "Show the technical details of this device",
        "Summarize my computer hardware information",

        "इस कंप्यूटर का पूरा विवरण दिखाइए",
        "मेरे लैपटॉप की तकनीकी जानकारी दीजिए",
        "इस मशीन की कॉन्फिगरेशन बताओ",
        "कंप्यूटर के हार्डवेयर का विवरण दीजिए",
        "मेरे सिस्टम की विशेषताएं दिखाइए",

        "Laptop ki technical details dikhao",
        "Mere computer ka configuration bataiye",
        "System specifications ka overview do",
        "Is machine ki hardware details chahiye",
        "Mere PC ka complete system overview do",
    ],

    "system.uptime": [
        "How much time has passed since the last boot",
        "Report the current session uptime",
        "For how many hours has this machine been running",
        "Give me the elapsed duration since startup",
        "Display the operating duration of this computer",

        "कंप्यूटर चालू हुए कितना वक्त बीता",
        "पिछली बार चालू होने से अब तक का समय बताओ",
        "इस मशीन के चलने की अवधि दिखाइए",
        "लैपटॉप कितने घंटे से चालू है",
        "सिस्टम का वर्तमान अपटाइम दीजिए",

        "Last boot se kitna waqt hua",
        "PC ka running duration dikha do",
        "Laptop ko chalu hue kitne ghante hue",
        "Current session ka uptime bataiye",
        "Startup se ab tak ka duration kya hai",
    ],

    "utility.time": [
        "Read the clock for me please",
        "Give me the current local clock reading",
        "Could you announce the present time",
        "Tell me the exact time right now",
        "Let me know what the clock says",

        "घड़ी का वर्तमान समय बताइए",
        "इस वक्त कितने बजे हुए हैं",
        "जरा अभी का समय बता दीजिए",
        "घड़ी देखकर वक्त बताओ",
        "वर्तमान स्थानीय समय क्या है",

        "Clock par abhi kya time dikh raha",
        "Zara current waqt bataiye",
        "Is samay kitne baj rahe hain",
        "Local time ki reading de do",
        "Abhi ghadi mein kya baj raha hai",
    ],

    "utility.date": [
        "Read today's calendar date aloud",
        "Tell me the present calendar date",
        "Which date should I write today",
        "Give me today's numerical date",
        "Display the current date on the calendar",

        "आज की कैलेंडर वाली तारीख बताइए",
        "आज कौन सी दिनांक लिखनी है",
        "वर्तमान दिनांक क्या है",
        "आज की पूरी तारीख दीजिए",
        "कैलेंडर में आज की तारीख दिखाओ",

        "Aaj calendar mein kya date hai",
        "Aaj ki dinank bataiye",
        "Aaj wali numerical date chahiye",
        "Kaunsi date likhun aaj",
        "Calendar ki current date dikha do",
    ],

    "personality.greeting": [
        "Greetings my helpful companion",
        "A very pleasant morning to you",
        "Hey there my digital friend",
        "Wonderful evening to you AURIX",
        "Hello there good to see you",

        "आपको मेरा सादर नमस्कार",
        "आपकी सुबह मंगलमय हो",
        "ऑरिक्स आपको शुभ संध्या",
        "मेरे साथी आपको नमस्ते",
        "आपसे मिलकर प्रसन्नता हुई",

        "Namaskar mere digital dost",
        "Badiya wali good morning AURIX",
        "Hello ji kaise ho aap",
        "Shubh sandhya mere saathi",
        "Arey AURIX namaste ji",
    ],

    "personality.identity": [
        "Introduce yourself to me please",
        "By which name are you known",
        "Tell me your own identity",
        "Who exactly is speaking to me",
        "May I know the name of my assistant",

        "अपना परिचय दीजिए",
        "आप किस नाम से जाने जाते हैं",
        "मुझे अपनी पहचान बताइए",
        "मेरे सामने कौन सा सहायक है",
        "आपका परिचय क्या है",

        "Apna introduction de sakte ho",
        "Tum kis naam se jaane jaate ho",
        "Assistant sahab apni identity bataiye",
        "Mere assistant ka naam kya hua",
        "Apne baare mein introduction do",
    ],

    "assistant.help": [
        "List the functions you currently support",
        "Show me your available command options",
        "What assistance can I obtain from you",
        "Give me a guide to your capabilities",
        "Tell me which requests you can handle",

        "अपने उपलब्ध कार्यों की सूची दीजिए",
        "आप किन आदेशों को संभाल सकते हैं",
        "आपकी सुविधाओं का विवरण बताइए",
        "मुझे उपलब्ध सहायता के विकल्प दिखाओ",
        "आपसे कौन कौन से काम लिए जा सकते हैं",

        "Tumhare available commands dikhao",
        "Kaunse requests handle kar sakte ho",
        "Apni supported facilities bataiye",
        "Mujhe capabilities ki list chahiye",
        "Tumse kya kya assistance mil sakti hai",
    ],

    "assistant.version": [
        "Report your installed software version",
        "Which software build are you using",
        "Display the AURIX version identifier",
        "Tell me your present release number",
        "What is your installed revision number",

        "अपने सॉफ्टवेयर का संस्करण बताइए",
        "ऑरिक्स का वर्तमान संस्करण नंबर दिखाओ",
        "आपका स्थापित सॉफ्टवेयर संस्करण क्या है",
        "अपनी रिलीज संख्या बताइए",
        "ऑरिक्स का बिल्ड नंबर दीजिए",

        "Apna installed version number bataiye",
        "AURIX ka build identifier dikhao",
        "Tumhara software revision kya hai",
        "Current release number chahiye",
        "Apne software ka version dikha dena",
    ],
}


UNKNOWN = {
    "en": [
        "My laptop battery lasts only an hour",
        "Should I upgrade to a faster processor",
        "Recommend a memory module for gaming",
        "The storage device makes strange noises",
        "My phone has stopped charging",
        "Compare two different laptop brands",
        "Calculate the square root of eighty one",
        "Sing something cheerful for me",
        "Tell me the capital of Japan",
        "Write a birthday invitation",
        "Translate this sentence into French",
        "Find a good movie for tonight",
        "What causes thunderstorms",
        "Predict tomorrow's temperature",
        "Set an alarm for six in the morning",
        "Remind me about my assignment",
        "Start playing my favorite song",
        "Turn the screen brightness down",
        "Take a screenshot of my desktop",
        "Switch off the wireless connection",
        "Create a folder for my assignments",
        "Move the documents to another drive",
        "Find my missing photograph",
        "Book a railway ticket",
        "Tell me a cricket joke",
        "Who invented the first computer",
        "Why is my laptop heating up",
        "Can a battery explode from overheating",
        "What does virtual memory mean",
        "Which processor is better for gaming",
        "My friend has sixteen gigabytes of RAM",
        "The computer started automatically yesterday",
        "Tell me the time in Tokyo",
        "What date was independence declared",
        "What is the latest version of Python",
        "Who is the president of France",
        "I need assistance with my mathematics homework",
        "Check the charge on my Bluetooth headphones",
        "Tell me the battery level and the date",
        "I wonder whether computers can dream",
    ],

    "hi": [
        "मेरे फोन की बैटरी जल्दी खत्म होती है",
        "कौन सा प्रोसेसर गेमिंग के लिए अच्छा है",
        "लैपटॉप बहुत गर्म हो रहा है",
        "मेरे मित्र के पास सोलह जीबी रैम है",
        "कंप्यूटर की गति बढ़ाने का तरीका बताओ",
        "दो लैपटॉप की तुलना कीजिए",
        "मुझे एक कविता सुनाइए",
        "पचास का वर्ग निकालिए",
        "भारत की राजधानी क्या है",
        "एक जन्मदिन का संदेश लिखिए",
        "इस वाक्य का अंग्रेजी अनुवाद करो",
        "कोई अच्छी फिल्म सुझाइए",
        "बादल कैसे बनते हैं",
        "कल का तापमान कितना रहेगा",
        "सुबह छह बजे का अलार्म लगाओ",
        "मुझे परीक्षा की याद दिलाना",
        "मेरा पसंदीदा गाना चलाओ",
        "स्क्रीन की चमक कम करो",
        "मेरे डेस्कटॉप की तस्वीर लो",
        "वाईफाई बंद कर दीजिए",
        "मेरे लिए नया फोल्डर बनाओ",
        "दस्तावेज दूसरी ड्राइव में भेजो",
        "मेरी पुरानी तस्वीर ढूंढो",
        "रेल का टिकट बुक करो",
        "क्रिकेट का कोई चुटकुला सुनाओ",
        "पहली इलेक्ट्रॉनिक गणना मशीन किस वर्ष बनाई गई थी",
        "मेरा लैपटॉप बार बार अटकता है",
        "बैटरी गर्म होने से क्या होता है",
        "वर्चुअल मेमोरी का अर्थ क्या है",
        "गेमिंग के लिए कौन सी रैम अच्छी है",
        "मेरे भाई ने नया कंप्यूटर लिया",
        "कल कंप्यूटर अपने आप चालू हुआ",
        "लंदन में अभी कितना समय है",
        "स्वतंत्रता दिवस कब मनाया जाता है",
        "पायथन का नया संस्करण कौन सा है",
        "भारत के पहले राष्ट्रपति कौन थे",
        "गणित के सवाल में मेरी सहायता करो",
        "मेरी घड़ी में कितनी बैटरी बची है",
        "बैटरी और तारीख दोनों बताओ",
        "क्या कंप्यूटर इंसानों की तरह सोचते हैं",
    ],

    "hinglish": [
        "Mere phone ki battery bahut jaldi drain hoti",
        "Gaming ke liye konsa processor sahi rahega",
        "Laptop itna heat kyun ho raha",
        "Mere dost ke paas 32 GB RAM hai",
        "Computer ki speed badhane ka tarika batao",
        "In dono laptops ko compare karo",
        "Koi achhi si poem suna do",
        "Pachaas ka square calculate karo",
        "Japan ki capital kya hai",
        "Birthday invitation likh do",
        "Is sentence ko French mein translate karo",
        "Aaj raat ke liye movie suggest karo",
        "Badal kaise bante hain",
        "Kal temperature kitna rahega",
        "Subah chhe baje alarm laga dena",
        "Assignment ki yaad dila dena",
        "Mera favourite song chala do",
        "Screen brightness kam kar do",
        "Desktop ka screenshot le lo",
        "Wireless connection disable kar do",
        "Assignments ke liye folder bana do",
        "Documents dusri drive mein move karo",
        "Meri purani photo dhundh do",
        "Train ticket book karwa do",
        "Cricket wala joke suna do",
        "Computer kisne invent kiya tha",
        "Mera laptop baar baar hang ho raha",
        "Battery overheat hone se kya hota",
        "Virtual memory ka matlab kya hai",
        "Gaming ke liye best RAM suggest karo",
        "Mere bhai ne naya PC liya hai",
        "Kal laptop apne aap start hua tha",
        "Tokyo mein abhi kitne baje hain",
        "Independence day kab manate hain",
        "Python ka latest version konsa hai",
        "France ke president ka naam batao",
        "Maths homework mein help kar do",
        "Bluetooth headphones ka charge batao",
        "Battery aur aaj ki date dono bata dena",
        "Kya computer sapne dekh sakta hai",
    ],
}


def main():

    rows = []
    languages = ("en", "hi", "hinglish")

    for intent, examples in EXAMPLES.items():

        assert len(examples) == 15, intent

        for index, sentence in enumerate(examples):

            rows.append({
                "text": sentence,
                "intent": intent,
                "language": languages[index // 5],
            })

    for language, examples in UNKNOWN.items():

        assert len(examples) == 40, language

        for sentence in examples:

            rows.append({
                "text": sentence,
                "intent": "unknown",
                "language": language,
            })

    holdout = pd.DataFrame(rows)

    assert len(holdout) == 300

    holdout["normalized"] = (
        holdout["text"].map(normalize_text)
    )

    duplicates = holdout[
        holdout["normalized"].duplicated(keep=False)
    ]

    protected = set()

    for filename in [
        "v2/train.csv",
        "validation.csv",
        "test.csv",
        "challenge.csv",
    ]:

        previous = pd.read_csv(DATA / filename)

        protected.update(
            previous["text"].map(normalize_text)
        )

    overlap = holdout[
        holdout["normalized"].isin(protected)
    ]

    print("=" * 65)
    print("AURIX FINAL HOLDOUT INTEGRITY")
    print("=" * 65)

    print(f"Total samples: {len(holdout)}")
    print(f"Classes: {holdout['intent'].nunique()}")
    print(f"Duplicate rows: {len(duplicates)}")
    print(f"Previous dataset overlap: {len(overlap)}")

    if not duplicates.empty:
        print("\nDUPLICATES")
        print(duplicates.to_string(index=False))

    if not overlap.empty:
        print("\nOVERLAPPING EXAMPLES")
        print(overlap.to_string(index=False))

    if not duplicates.empty or not overlap.empty:
        raise SystemExit(
            "Integrity check failed. Holdout not saved."
        )

    counts = Counter(
        zip(holdout["intent"], holdout["language"])
    )

    for intent in EXAMPLES:
        for language in languages:
            assert counts[(intent, language)] == 5

    for language in languages:
        assert counts[("unknown", language)] == 40

    holdout = (
        holdout
        .drop(columns="normalized")
        .sample(frac=1, random_state=42)
        .reset_index(drop=True)
    )

    output = DATA / "v2" / "final_holdout.csv"

    holdout.to_csv(
        output,
        index=False,
        encoding="utf-8-sig",
    )

    print("\nCLASS AND LANGUAGE DISTRIBUTION")

    print(
        holdout.groupby(
            ["intent", "language"]
        ).size().unstack(fill_value=0).to_string()
    )

    print(f"\nSaved: {output}")
    print("Holdout integrity checks passed.")
    print("No model training performed.")


if __name__ == "__main__":
    main()
