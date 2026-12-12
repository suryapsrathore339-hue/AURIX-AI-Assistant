
"""Contrastive examples for AURIX V4."""

# Each entry contains:
# supported intent, positive request, hard negative.

PAIRS = {

    "en": [

        (
            "system.battery",
            "Read the charge remaining on this laptop",
            "Read the charge remaining on my tablet",
        ),
        (
            "system.battery",
            "Give me this computer's battery reading",
            "Give me my smartwatch battery reading",
        ),
        (
            "system.battery",
            "Report how much charge is left",
            "My battery drains unusually quickly",
        ),
        (
            "system.ram",
            "Report my occupied physical memory",
            "Describe how physical memory works",
        ),
        (
            "system.ram",
            "Show the RAM currently available here",
            "Show the RAM available on my brother's PC",
        ),
        (
            "system.ram",
            "How many gigabytes am I using currently",
            "My cousin bought eight gigabytes of RAM",
        ),
        (
            "utility.time",
            "Announce the time at my location",
            "Announce the time in Singapore",
        ),
        (
            "utility.time",
            "Read the clock on this computer",
            "Read the clock in New York",
        ),
        (
            "utility.time",
            "What is my current local time",
            "What is the time difference between countries",
        ),
        (
            "personality.identity",
            "May I ask who you are",
            "May I ask who the prime minister is",
        ),
        (
            "personality.identity",
            "Tell me what you are called",
            "Tell me what the inventor was called",
        ),
        (
            "assistant.version",
            "Report your current build number",
            "Report the current Windows build number",
        ),
        (
            "assistant.version",
            "Which revision of yourself is installed",
            "Which revision of Chrome is installed",
        ),
        (
            "assistant.help",
            "Describe your available capabilities",
            "Describe the capabilities of a graphics card",
        ),
        (
            "assistant.help",
            "Which requests are available to me here",
            "Help me complete my chemistry assignment",
        ),
        (
            "system.cpu",
            "Report the workload on my processor",
            "Recommend a processor for video editing",
        ),
        (
            "system.info",
            "Display this machine's configuration",
            "Display a photograph of this machine",
        ),
        (
            "system.uptime",
            "Report the duration since this PC booted",
            "My PC booted unexpectedly last night",
        ),
        (
            "utility.date",
            "Give me the date for today",
            "Give me the date of the moon landing",
        ),
        (
            "personality.greeting",
            "A pleasant afternoon to you my friend",
            "Suggest a pleasant afternoon activity",
        ),
        (
            "system.disk",
            "Report the unused capacity of this drive",
            "Recommend a drive with higher capacity",
        ),
    ],

    "hi": [

        (
            "system.battery",
            "इस लैपटॉप में बचा हुआ चार्ज बताइए",
            "मेरे टैबलेट में बचा हुआ चार्ज बताइए",
        ),
        (
            "system.battery",
            "कंप्यूटर की बैटरी का मौजूदा स्तर बताओ",
            "मेरे कैमरे की बैटरी का मौजूदा स्तर बताओ",
        ),
        (
            "system.battery",
            "अभी बैटरी में कितना चार्ज बाकी है",
            "मेरी बैटरी बहुत तेजी से खत्म होती है",
        ),
        (
            "system.ram",
            "मेरे कंप्यूटर की खाली रैम दिखाइए",
            "मेरे पड़ोसी के कंप्यूटर की खाली रैम दिखाइए",
        ),
        (
            "system.ram",
            "रैम के वर्तमान इस्तेमाल की जानकारी दो",
            "रैम और वर्चुअल मेमोरी का अंतर बताओ",
        ),
        (
            "system.ram",
            "कितनी रैम अभी इस्तेमाल हो रही है",
            "मेरे चाचा ने आठ जीबी रैम खरीदी",
        ),
        (
            "utility.time",
            "मेरे यहां इस समय कितने बजे हैं",
            "दुबई में इस समय कितने बजे हैं",
        ),
        (
            "utility.time",
            "स्थानीय घड़ी का समय पढ़कर बताओ",
            "पेरिस की घड़ी का समय पढ़कर बताओ",
        ),
        (
            "utility.time",
            "अभी मेरे स्थान का समय क्या है",
            "दो देशों के समय में कितना अंतर है",
        ),
        (
            "personality.identity",
            "कृपया अपना नाम और परिचय बताइए",
            "देश के प्रधानमंत्री का नाम बताइए",
        ),
        (
            "personality.identity",
            "आपको किस नाम से संबोधित करूं",
            "इस वैज्ञानिक को किस नाम से जानते हैं",
        ),
        (
            "assistant.version",
            "अपने वर्तमान संस्करण की संख्या बताओ",
            "ब्राउजर के वर्तमान संस्करण की संख्या बताओ",
        ),
        (
            "assistant.version",
            "आपका सॉफ्टवेयर किस संस्करण पर है",
            "विंडोज का सॉफ्टवेयर किस संस्करण पर है",
        ),
        (
            "assistant.help",
            "आपकी उपलब्ध सुविधाएं कौन सी हैं",
            "मोबाइल फोन की सुविधाएं कौन सी हैं",
        ),
        (
            "assistant.help",
            "आप किन प्रकार के आदेश समझ सकते हैं",
            "भौतिक विज्ञान के सवाल हल कर दीजिए",
        ),
        (
            "system.cpu",
            "प्रोसेसर के वर्तमान भार की जानकारी दो",
            "गेमिंग के लिए प्रोसेसर सुझाइए",
        ),
        (
            "system.info",
            "मेरे कंप्यूटर की तकनीकी विशेषताएं बताओ",
            "मेरे कंप्यूटर की स्क्रीन की फोटो खींचो",
        ),
        (
            "system.uptime",
            "कंप्यूटर चालू होने के बाद की अवधि बताओ",
            "कल रात कंप्यूटर अचानक चालू हो गया",
        ),
        (
            "utility.date",
            "आज की दिनांक पढ़कर सुनाइए",
            "गणतंत्र दिवस की दिनांक बताइए",
        ),
        (
            "personality.greeting",
            "मेरे साथी आपको सादर प्रणाम",
            "मेरे साथी के लिए कविता लिखो",
        ),
        (
            "system.disk",
            "इस ड्राइव में बचा स्थान बताइए",
            "बड़ी क्षमता वाली ड्राइव सुझाइए",
        ),
    ],

    "hinglish": [

        (
            "system.battery",
            "Is laptop ka remaining charge bataiye",
            "Mere tablet ka remaining charge bataiye",
        ),
        (
            "system.battery",
            "Apne PC ki battery reading dikhao",
            "Mere wireless mouse ki battery reading dikhao",
        ),
        (
            "system.battery",
            "Abhi charge kitna baki reh gaya",
            "Meri battery bahut jaldi drain ho jaati",
        ),
        (
            "system.ram",
            "Mere PC ki available RAM report karo",
            "Mere cousin ki available RAM report karo",
        ),
        (
            "system.ram",
            "Physical memory ka current usage bataiye",
            "Physical memory ka concept bataiye",
        ),
        (
            "system.ram",
            "Kitne GB memory abhi occupied hain",
            "Mere uncle ne 64 GB memory lagwayi",
        ),
        (
            "utility.time",
            "Mere yahan abhi kitna waqt hua",
            "Dubai mein abhi kitna waqt hua",
        ),
        (
            "utility.time",
            "Apni local clock ka time bataiye",
            "Singapore ki local clock ka time bataiye",
        ),
        (
            "utility.time",
            "Yahan ka current local time kya hai",
            "India aur America ka time difference kya hai",
        ),
        (
            "personality.identity",
            "Apna naam aur introduction batao",
            "Prime minister ka naam aur introduction batao",
        ),
        (
            "personality.identity",
            "Main tumhe kis naam se bula sakta hun",
            "Us scientist ko kis naam se bulate hain",
        ),
        (
            "assistant.version",
            "Apna current software build bataiye",
            "Chrome ka current software build bataiye",
        ),
        (
            "assistant.version",
            "Tumhara installed revision number kya hai",
            "Windows ka installed revision number kya hai",
        ),
        (
            "assistant.help",
            "Tumhari available capabilities kya hain",
            "Graphics card ki capabilities kya hain",
        ),
        (
            "assistant.help",
            "Tum kaunse commands samajh sakte ho",
            "Physics ke numericals solve kar do",
        ),
        (
            "system.cpu",
            "Mere processor ka current load bataiye",
            "Video editing ke liye processor suggest karo",
        ),
        (
            "system.info",
            "Is computer ki configuration dikha do",
            "Is computer ki screen ka photo le lo",
        ),
        (
            "system.uptime",
            "PC boot hone ke baad kitna waqt hua",
            "Kal raat PC achanak boot ho gaya",
        ),
        (
            "utility.date",
            "Aaj ki calendar date bata dena",
            "Republic day ki calendar date bata dena",
        ),
        (
            "personality.greeting",
            "Namaste mere pyare digital saathi",
            "Mere digital saathi ke liye poem likho",
        ),
        (
            "system.disk",
            "Is drive mein unused space kitni hai",
            "Zyada capacity wali drive suggest karo",
        ),
    ],
}
