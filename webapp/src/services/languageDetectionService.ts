export interface DetectedLanguage {
  language: string;
  confidence: number;
  code: string;
  name: string;
}

export interface LanguageConfig {
  code: string;
  name: string;
  nativeName: string;
  flag: string;
  greeting: string;
  medicalTerms: Record<string, string>;
  followUpQuestions: string[];
  recommendations: string[];
}

export class LanguageDetectionService {
  private supportedLanguages: LanguageConfig[] = [
    {
      code: 'hi',
      name: 'Hindi',
      nativeName: 'हिंदी',
      flag: '🇮🇳',
      greeting: 'नमस्ते! मैं डॉ. AI हूं, आपका वर्चुअल स्वास्थ्य सहायक। मैं आज आपकी कैसे मदद कर सकता हूं?',
      medicalTerms: {
        'headache': 'सिरदर्द',
        'fever': 'बुखार',
        'cough': 'खांसी',
        'pain': 'दर्द',
        'nausea': 'मतली',
        'dizziness': 'चक्कर',
        'fatigue': 'थकान',
        'chest pain': 'छाती में दर्द',
        'shortness of breath': 'सांस लेने में तकलीफ',
        'abdominal pain': 'पेट में दर्द',
        'vomiting': 'उल्टी',
        'diarrhea': 'दस्त',
        'constipation': 'कब्ज',
        'rash': 'दाने',
        'swelling': 'सूजन',
        'bleeding': 'रक्तस्राव'
      },
      followUpQuestions: [
        'आपको ये लक्षण कब से हैं?',
        'क्या ये बिगड़ रहे हैं, सुधर रहे हैं या वैसे ही हैं?',
        'क्या आपको कोई अन्य लक्षण हैं?',
        'क्या आपने इसके लिए कोई दवा ली है?',
        'क्या आपको कोई एलर्जी है?',
        'क्या आपको पहले भी ऐसे लक्षण थे?'
      ],
      recommendations: [
        'अपने लक्षणों को 24-48 घंटे तक देखें',
        'अपने स्वास्थ्य सेवा प्रदाता के साथ नियमित अपॉइंटमेंट शेड्यूल करें',
        'लक्षणों की डायरी रखें',
        'हाइड्रेटेड रहें और पर्याप्त आराम करें',
        'यदि दर्द का अनुभव कर रहे हैं तो ज़ोरदार गतिविधियों से बचें',
        'यदि लक्षण बिगड़ते हैं तो आपातकालीन सेवाओं से संपर्क करें'
      ]
    },
    {
      code: 'bn',
      name: 'Bengali',
      nativeName: 'বাংলা',
      flag: '🇧🇩',
      greeting: 'হ্যালো! আমি ডাঃ AI, আপনার ভার্চুয়াল স্বাস্থ্য সহকারী। আজ আমি কীভাবে আপনাকে সাহায্য করতে পারি?',
      medicalTerms: {
        'headache': 'মাথাব্যথা',
        'fever': 'জ্বর',
        'cough': 'কাশি',
        'pain': 'ব্যথা',
        'nausea': 'বমি বমি ভাব',
        'dizziness': 'মাথা ঘোরা',
        'fatigue': 'ক্লান্তি',
        'chest pain': 'বুকের ব্যথা',
        'shortness of breath': 'শ্বাসকষ্ট',
        'abdominal pain': 'পেটের ব্যথা',
        'vomiting': 'বমি',
        'diarrhea': 'ডায়রিয়া',
        'constipation': 'কোষ্ঠকাঠিন্য',
        'rash': 'ফুসকুড়ি',
        'swelling': 'ফোলা',
        'bleeding': 'রক্তপাত'
      },
      followUpQuestions: [
        'আপনার এই লক্ষণগুলি কতদিন ধরে আছে?',
        'এগুলি কি খারাপ হচ্ছে, ভালো হচ্ছে নাকি একই রকম আছে?',
        'আপনার অন্য কোন লক্ষণ আছে কি?',
        'আপনি এর জন্য কোন ওষুধ খেয়েছেন কি?',
        'আপনার কোন অ্যালার্জি আছে কি?',
        'আপনার আগে কখনও এমন লক্ষণ ছিল কি?'
      ],
      recommendations: [
        'আপনার লক্ষণগুলি 24-48 ঘন্টা পর্যবেক্ষণ করুন',
        'আপনার স্বাস্থ্য সেবা প্রদানকারীর সাথে নিয়মিত অ্যাপয়েন্টমেন্ট করুন',
        'লক্ষণগুলির ডায়রি রাখুন',
        'হাইড্রেটেড থাকুন এবং পর্যাপ্ত বিশ্রাম নিন',
        'ব্যথা অনুভব করলে কঠোর কার্যক্রম এড়িয়ে চলুন',
        'লক্ষণগুলি খারাপ হলে জরুরি সেবার সাথে যোগাযোগ করুন'
      ]
    },
    {
      code: 'ta',
      name: 'Tamil',
      nativeName: 'தமிழ்',
      flag: '🇮🇳',
      greeting: 'வணக்கம்! நான் டாக்டர் AI, உங்கள் மெய்நிகர் சுகாதார உதவியாளர். இன்று நான் உங்களுக்கு எப்படி உதவ முடியும்?',
      medicalTerms: {
        'headache': 'தலைவலி',
        'fever': 'காய்ச்சல்',
        'cough': 'இருமல்',
        'pain': 'வலி',
        'nausea': 'குமட்டல்',
        'dizziness': 'தலைச்சுற்றல்',
        'fatigue': 'சோர்வு',
        'chest pain': 'மார்பு வலி',
        'shortness of breath': 'மூச்சு திணறல்',
        'abdominal pain': 'வயிற்று வலி',
        'vomiting': 'வாந்தி',
        'diarrhea': 'வயிற்றுப்போக்கு',
        'constipation': 'மலச்சிக்கல்',
        'rash': 'சொறி',
        'swelling': 'வீக்கம்',
        'bleeding': 'இரத்தப்போக்கு'
      },
      followUpQuestions: [
        'இந்த அறிகுறிகள் உங்களுக்கு எவ்வளவு காலமாக உள்ளன?',
        'இவை மோசமாகிக் கொண்டிருக்கின்றனவா, மேம்பட்டுக் கொண்டிருக்கின்றனவா அல்லது அப்படியே உள்ளனவா?',
        'உங்களுக்கு வேறு ஏதேனும் அறிகுறிகள் உள்ளனவா?',
        'இதற்காக நீங்கள் ஏதேனும் மருந்துகள் எடுத்துள்ளீர்களா?',
        'உங்களுக்கு ஏதேனும் ஒவ்வாமை உள்ளதா?',
        'இதற்கு முன் இதுபோன்ற அறிகுறிகள் இருந்ததுண்டா?'
      ],
      recommendations: [
        'உங்கள் அறிகுறிகளை 24-48 மணி நேரம் கவனிக்கவும்',
        'உங்கள் சுகாதார சேவை வழங்குநருடன் வழக்கமான நேரத்தை ஏற்பாடு செய்யவும்',
        'அறிகுறிகளின் நாட்குறிப்பை வைத்திருங்கள்',
        'நீரேற்றம் செய்யுங்கள் மற்றும் போதுமான ஓய்வு எடுக்கவும்',
        'வலி அனுபவிக்கும்போது கடுமையான செயல்பாடுகளைத் தவிர்க்கவும்',
        'அறிகுறிகள் மோசமாகினால் அவசர சேவைகளை தொடர்பு கொள்ளவும்'
      ]
    },
    {
      code: 'te',
      name: 'Telugu',
      nativeName: 'తెలుగు',
      flag: '🇮🇳',
      greeting: 'హలో! నేను డాక్టర్ AI, మీ వర్చువల్ ఆరోగ్య సహాయకుడు. నేను ఈరోజు మీకు ఎలా సహాయం చేయగలను?',
      medicalTerms: {
        'headache': 'తలనొప్పి',
        'fever': 'జ్వరం',
        'cough': 'దగ్గు',
        'pain': 'నొప్పి',
        'nausea': 'వికారం',
        'dizziness': 'తల తిరగడం',
        'fatigue': 'అలసట',
        'chest pain': 'ఛాతీ నొప్పి',
        'shortness of breath': 'ఊపిరి తీసుకోవడంలో ఇబ్బంది',
        'abdominal pain': 'ఉదర నొప్పి',
        'vomiting': 'వాంతి',
        'diarrhea': 'అతిసారం',
        'constipation': 'మలబద్ధకం',
        'rash': 'చర్మం మీద మచ్చలు',
        'swelling': 'వాపు',
        'bleeding': 'రక్తస్రావం'
      },
      followUpQuestions: [
        'మీకు ఈ లక్షణాలు ఎప్పటి నుండి ఉన్నాయి?',
        'ఇవి చెడుతున్నాయా, మెరుగవుతున్నాయా లేదా అలాగే ఉన్నాయా?',
        'మీకు ఇతర లక్షణాలు ఉన్నాయా?',
        'మీరు దీనికి ఏదైనా మందులు తీసుకున్నారా?',
        'మీకు ఏదైనా అలెర్జీ ఉందా?',
        'మీకు ముందు ఇలాంటి లక్షణాలు ఉన్నాయా?'
      ],
      recommendations: [
        'మీ లక్షణాలను 24-48 గంటలు పర్యవేక్షించండి',
        'మీ ఆరోగ్య సేవా ప్రదాతతో సాధారణ నియామకాన్ని షెడ్యూల్ చేయండి',
        'లక్షణాల డైరీని ఉంచండి',
        'హైడ్రేటెడ్ ఉండండి మరియు తగినంత విశ్రాంతి తీసుకోండి',
        'నొప్పిని అనుభవిస్తున్నట్లయితే శక్తివంతమైన కార్యకలాపాలను నివారించండి',
        'లక్షణాలు చెడుతుంటే అత్యవసర సేవలను సంప్రదించండి'
      ]
    },
    {
      code: 'mr',
      name: 'Marathi',
      nativeName: 'मराठी',
      flag: '🇮🇳',
      greeting: 'नमस्कार! मी डॉ. AI आहे, तुमचा वर्च्युअल आरोग्य सहाय्यक. मी आज तुमची कशी मदत करू शकतो?',
      medicalTerms: {
        'headache': 'डोकेदुखी',
        'fever': 'ताप',
        'cough': 'खोकला',
        'pain': 'वेदना',
        'nausea': 'मळमळ',
        'dizziness': 'चक्कर',
        'fatigue': 'थकवा',
        'chest pain': 'छातीत वेदना',
        'shortness of breath': 'श्वास घेण्यात अडचण',
        'abdominal pain': 'पोटात वेदना',
        'vomiting': 'उलट्या',
        'diarrhea': 'अतिसार',
        'constipation': 'मलबद्धता',
        'rash': 'पुरळ',
        'swelling': 'सूज',
        'bleeding': 'रक्तस्त्राव'
      },
      followUpQuestions: [
        'तुम्हाला हे लक्षणे कधीपासून आहेत?',
        'ती बिघडत आहेत, सुधारत आहेत किंवा तशीच आहेत?',
        'तुम्हाला इतर लक्षणे आहेत का?',
        'तुम्ही यासाठी काही औषधे घेतली आहेत का?',
        'तुम्हाला काही अॅलर्जी आहे का?',
        'तुम्हाला आधी अशी लक्षणे होती का?'
      ],
      recommendations: [
        'तुमची लक्षणे 24-48 तास पाहत रहा',
        'तुमच्या आरोग्य सेवा प्रदात्यासोबत नियमित अपॉइंटमेंट ठरवा',
        'लक्षणांची डायरी ठेवा',
        'हायड्रेटेड रहा आणि पुरेसा विश्रांती घ्या',
        'वेदना अनुभवत असल्यास जोरदार क्रियाकलाप टाळा',
        'लक्षणे बिघडत असल्यास आणीबाणी सेवांशी संपर्क साधा'
      ]
    },
    {
      code: 'gu',
      name: 'Gujarati',
      nativeName: 'ગુજરાતી',
      flag: '🇮🇳',
      greeting: 'નમસ્તે! હું ડૉ. AI છું, તમારો વર્ચ્યુઅલ આરોગ્ય સહાયક. હું આજે તમારી કેવી રીતે મદદ કરી શકું?',
      medicalTerms: {
        'headache': 'માથાનો દુખાવો',
        'fever': 'તાવ',
        'cough': 'ઉધરસ',
        'pain': 'દુખાવો',
        'nausea': 'મચકોડા',
        'dizziness': 'ચક્કર',
        'fatigue': 'થાક',
        'chest pain': 'છાતીમાં દુખાવો',
        'shortness of breath': 'શ્વાસ લેવામાં તકલીફ',
        'abdominal pain': 'પેટમાં દુખાવો',
        'vomiting': 'ઉલટી',
        'diarrhea': 'ઝાડા',
        'constipation': 'કબજિયાત',
        'rash': 'ચામડી પર ફોલ્લા',
        'swelling': 'સોજો',
        'bleeding': 'રક્તસ્રાવ'
      },
      followUpQuestions: [
        'તમને આ લક્ષણો કેટલા સમયથી છે?',
        'આ ખરાબ થઈ રહ્યા છે, સારા થઈ રહ્યા છે કે એમ જ છે?',
        'તમને બીજા કોઈ લક્ષણો છે?',
        'તમે આ માટે કોઈ દવા લીધી છે?',
        'તમને કોઈ એલર્જી છે?',
        'તમને પહેલા આવા લક્ષણો હતા?'
      ],
      recommendations: [
        'તમારા લક્ષણોને 24-48 કલાક જોતા રહો',
        'તમારા આરોગ્ય સેવા પ્રદાતા સાથે નિયમિત અપોઇન્ટમેન્ટ શેડ્યૂલ કરો',
        'લક્ષણોની ડાયરી રાખો',
        'હાઇડ્રેટેડ રહો અને પૂરતો આરામ કરો',
        'દુખાવો અનુભવતા હોય તો મુશ્કેલ પ્રવૃત્તિઓથી બચો',
        'લક્ષણો ખરાબ થતા હોય તો આકસ્મિક સેવાઓનો સંપર્ક કરો'
      ]
    },
    {
      code: 'kn',
      name: 'Kannada',
      nativeName: 'ಕನ್ನಡ',
      flag: '🇮🇳',
      greeting: 'ನಮಸ್ಕಾರ! ನಾನು ಡಾ. AI, ನಿಮ್ಮ ವರ್ಚುವಲ್ ಆರೋಗ್ಯ ಸಹಾಯಕ. ನಾನು ಇಂದು ನಿಮಗೆ ಹೇಗೆ ಸಹಾಯ ಮಾಡಬಹುದು?',
      medicalTerms: {
        'headache': 'ತಲೆನೋವು',
        'fever': 'ಜ್ವರ',
        'cough': 'ಎದೆಗುಟ್ಟು',
        'pain': 'ನೋವು',
        'nausea': 'ಓಕರಿಕೆ',
        'dizziness': 'ತಲೆತಿರುಗುವಿಕೆ',
        'fatigue': 'ಅಲಸತೆ',
        'chest pain': 'ಎದೆನೋವು',
        'shortness of breath': 'ಉಸಿರಾಟದ ತೊಂದರೆ',
        'abdominal pain': 'ಹೊಟ್ಟೆನೋವು',
        'vomiting': 'ವಾಂತಿ',
        'diarrhea': 'ಅತಿಸಾರ',
        'constipation': 'ಮಲಬದ್ಧತೆ',
        'rash': 'ಚರ್ಮದ ಮಚ್ಚೆಗಳು',
        'swelling': 'ಊತ',
        'bleeding': 'ರಕ್ತಸ್ರಾವ'
      },
      followUpQuestions: [
        'ನಿಮಗೆ ಈ ರೋಗಲಕ್ಷಣಗಳು ಎಷ್ಟು ಕಾಲದಿಂದ ಇವೆ?',
        'ಇವು ಕೆಟ್ಟದಾಗುತ್ತಿವೆ, ಚೆನ್ನಾಗುತ್ತಿವೆ ಅಥವಾ ಹಾಗೆಯೇ ಇವೆ?',
        'ನಿಮಗೆ ಇತರ ರೋಗಲಕ್ಷಣಗಳು ಇವೆಯಾ?',
        'ನೀವು ಇದಕ್ಕಾಗಿ ಯಾವುದೇ ಔಷಧಿಗಳನ್ನು ತೆಗೆದುಕೊಂಡಿದ್ದೀರಾ?',
        'ನಿಮಗೆ ಯಾವುದೇ ಅಲರ್ಜಿ ಇದೆಯಾ?',
        'ನಿಮಗೆ ಮೊದಲು ಇಂತಹ ರೋಗಲಕ್ಷಣಗಳು ಇದ್ದವು?'
      ],
      recommendations: [
        'ನಿಮ್ಮ ರೋಗಲಕ್ಷಣಗಳನ್ನು 24-48 ಗಂಟೆಗಳ ಕಾಲ ಗಮನಿಸಿ',
        'ನಿಮ್ಮ ಆರೋಗ್ಯ ಸೇವಾ ಪೂರೈಕೆದಾರರೊಂದಿಗೆ ನಿಯಮಿತ ನಿಯೋಜನೆಯನ್ನು ಏರ್ಪಡಿಸಿ',
        'ರೋಗಲಕ್ಷಣಗಳ ಡೈರಿಯನ್ನು ಇರಿಸಿ',
        'ಹೈಡ್ರೇಟೆಡ್ ಇರಿ ಮತ್ತು ಸಾಕಷ್ಟು ವಿಶ್ರಾಂತಿ ಪಡೆಯಿರಿ',
        'ನೋವನ್ನು ಅನುಭವಿಸುತ್ತಿದ್ದರೆ ತೀವ್ರ ಚಟುವಟಿಕೆಗಳನ್ನು ತಪ್ಪಿಸಿ',
        'ರೋಗಲಕ್ಷಣಗಳು ಕೆಟ್ಟದಾಗುತ್ತಿದ್ದರೆ ತುರ್ತು ಸೇವೆಗಳನ್ನು ಸಂಪರ್ಕಿಸಿ'
      ]
    },
    {
      code: 'ml',
      name: 'Malayalam',
      nativeName: 'മലയാളം',
      flag: '🇮🇳',
      greeting: 'ഹലോ! ഞാൻ ഡോ. AI ആണ്, നിങ്ങളുടെ വെർച്വൽ ആരോഗ്യ സഹായി. ഞാൻ ഇന്ന് നിങ്ങളെ എങ്ങനെ സഹായിക്കാം?',
      medicalTerms: {
        'headache': 'തലവേദന',
        'fever': 'പനി',
        'cough': 'ചുമ',
        'pain': 'വേദന',
        'nausea': 'ഓക്കാനം',
        'dizziness': 'തലചുറ്റൽ',
        'fatigue': 'ക്ഷീണം',
        'chest pain': 'മാറിടത്തിലെ വേദന',
        'shortness of breath': 'ശ്വാസം മുട്ടൽ',
        'abdominal pain': 'വയറിലെ വേദന',
        'vomiting': 'ഛർദ്ദി',
        'diarrhea': 'വയറിളക്കം',
        'constipation': 'മലബന്ധം',
        'rash': 'ചൊറിച്ചിൽ',
        'swelling': 'വീക്കം',
        'bleeding': 'രക്തസ്രാവം'
      },
      followUpQuestions: [
        'നിങ്ങൾക്ക് ഈ ലക്ഷണങ്ങൾ എത്ര കാലമായി ഉണ്ട്?',
        'ഇവ മോശമാകുന്നുണ്ടോ, നന്നാകുന്നുണ്ടോ അതോ അങ്ങനെ തന്നെയുണ്ടോ?',
        'നിങ്ങൾക്ക് മറ്റ് ലക്ഷണങ്ങൾ ഉണ്ടോ?',
        'നിങ്ങൾ ഇതിനായി എന്തെങ്കിലും മരുന്ന് എടുത്തിട്ടുണ്ടോ?',
        'നിങ്ങൾക്ക് എന്തെങ്കിലും അലർജി ഉണ്ടോ?',
        'നിങ്ങൾക്ക് മുമ്പ് ഇത്തരം ലക്ഷണങ്ങൾ ഉണ്ടായിട്ടുണ്ടോ?'
      ],
      recommendations: [
        'നിങ്ങളുടെ ലക്ഷണങ്ങൾ 24-48 മണിക്കൂർ നിരീക്ഷിക്കുക',
        'നിങ്ങളുടെ ആരോഗ്യ സേവാ ദാതാവിനോട് ക്രമമായ നിയമനം ക്രമീകരിക്കുക',
        'ലക്ഷണങ്ങളുടെ ഡയറി സൂക്ഷിക്കുക',
        'ഹൈഡ്രേറ്റഡ് ആയിരിക്കുകയും ആവശ്യമായ വിശ്രമം എടുക്കുക',
        'വേദന അനുഭവിക്കുമ്പോൾ ശക്തമായ പ്രവർത്തനങ്ങൾ ഒഴിവാക്കുക',
        'ലക്ഷണങ്ങൾ മോശമാകുമ്പോൾ അടിയന്തിര സേവനങ്ങളെ ബന്ധപ്പെടുക'
      ]
    },
    {
      code: 'pa',
      name: 'Punjabi',
      nativeName: 'ਪੰਜਾਬੀ',
      flag: '🇮🇳',
      greeting: 'ਸਤ ਸ੍ਰੀ ਅਕਾਲ! ਮੈਂ ਡਾ. AI ਹਾਂ, ਤੁਹਾਡਾ ਵਰਚੁਅਲ ਸਿਹਤ ਸਹਾਇਕ. ਮੈਂ ਅੱਜ ਤੁਹਾਡੀ ਕਿਵੇਂ ਮਦਦ ਕਰ ਸਕਦਾ ਹਾਂ?',
      medicalTerms: {
        'headache': 'ਸਿਰ ਦਰਦ',
        'fever': 'ਬੁਖਾਰ',
        'cough': 'ਖੰਘ',
        'pain': 'ਦਰਦ',
        'nausea': 'ਮਤਲੀ',
        'dizziness': 'ਚੱਕਰ',
        'fatigue': 'ਥਕਾਵਟ',
        'chest pain': 'ਛਾਤੀ ਦਰਦ',
        'shortness of breath': 'ਸਾਹ ਲੈਣ ਵਿੱਚ ਤਕਲੀਫ',
        'abdominal pain': 'ਪੇਟ ਦਰਦ',
        'vomiting': 'ਉਲਟੀ',
        'diarrhea': 'ਦਸਤ',
        'constipation': 'ਕਬਜ਼',
        'rash': 'ਖਾਰਸ਼',
        'swelling': 'ਸੋਜ',
        'bleeding': 'ਖੂਨ ਵਹਿਣਾ'
      },
      followUpQuestions: [
        'ਤੁਹਾਨੂੰ ਇਹ ਲੱਛਣ ਕਿੰਨੇ ਸਮੇਂ ਤੋਂ ਹਨ?',
        'ਕੀ ਇਹ ਮਾੜੇ ਹੋ ਰਹੇ ਹਨ, ਚੰਗੇ ਹੋ ਰਹੇ ਹਨ ਜਾਂ ਇਸੇ ਤਰ੍ਹਾਂ ਹੀ ਹਨ?',
        'ਕੀ ਤੁਹਾਨੂੰ ਹੋਰ ਲੱਛਣ ਹਨ?',
        'ਕੀ ਤੁਸੀਂ ਇਸ ਲਈ ਕੋਈ ਦਵਾਈ ਲਈ ਹੈ?',
        'ਕੀ ਤੁਹਾਨੂੰ ਕੋਈ ਐਲਰਜੀ ਹੈ?',
        'ਕੀ ਤੁਹਾਨੂੰ ਪਹਿਲਾਂ ਵੀ ਅਜਿਹੇ ਲੱਛਣ ਸਨ?'
      ],
      recommendations: [
        'ਆਪਣੇ ਲੱਛਣਾਂ ਨੂੰ 24-48 ਘੰਟੇ ਦੇਖੋ',
        'ਆਪਣੇ ਸਿਹਤ ਸੇਵਾ ਪ੍ਰਦਾਤਾ ਨਾਲ ਨਿਯਮਤ ਮੁਲਾਕਾਤ ਫਿਕਸ ਕਰੋ',
        'ਲੱਛਣਾਂ ਦੀ ਡਾਇਰੀ ਰੱਖੋ',
        'ਹਾਈਡ੍ਰੇਟਿਡ ਰਹੋ ਅਤੇ ਕਾਫੀ ਆਰਾਮ ਕਰੋ',
        'ਦਰਦ ਮਹਿਸੂਸ ਕਰਦੇ ਸਮੇਂ ਸਖਤ ਗਤੀਵਿਧੀਆਂ ਤੋਂ ਬਚੋ',
        'ਲੱਛਣ ਮਾੜੇ ਹੋਣ ਤੇ ਐਮਰਜੈਂਸੀ ਸੇਵਾਵਾਂ ਨੂੰ ਸੰਪਰਕ ਕਰੋ'
      ]
    },
    {
      code: 'en',
      name: 'English',
      nativeName: 'English',
      flag: '🇺🇸',
      greeting: 'Hello! I\'m Dr. AI, your virtual healthcare assistant. How can I help you today?',
      medicalTerms: {
        'headache': 'headache',
        'fever': 'fever',
        'cough': 'cough',
        'pain': 'pain',
        'nausea': 'nausea',
        'dizziness': 'dizziness',
        'fatigue': 'fatigue',
        'chest pain': 'chest pain',
        'shortness of breath': 'shortness of breath',
        'abdominal pain': 'abdominal pain',
        'vomiting': 'vomiting',
        'diarrhea': 'diarrhea',
        'constipation': 'constipation',
        'rash': 'rash',
        'swelling': 'swelling',
        'bleeding': 'bleeding'
      },
      followUpQuestions: [
        'How long have you been experiencing these symptoms?',
        'Are they getting worse, better, or staying the same?',
        'Do you have any other symptoms?',
        'Have you taken any medications for this?',
        'Do you have any allergies?',
        'Have you had similar symptoms before?'
      ],
      recommendations: [
        'Monitor your symptoms for 24-48 hours',
        'Schedule a routine appointment with your healthcare provider',
        'Keep a symptom diary',
        'Stay hydrated and get adequate rest',
        'Avoid strenuous activities if experiencing pain',
        'Contact emergency services if symptoms worsen'
      ]
    },
    {
      code: 'es',
      name: 'Spanish',
      nativeName: 'Español',
      flag: '🇪🇸',
      greeting: '¡Hola! Soy el Dr. IA, su asistente de salud virtual. ¿Cómo puedo ayudarle hoy?',
      medicalTerms: {
        'headache': 'dolor de cabeza',
        'fever': 'fiebre',
        'cough': 'tos',
        'pain': 'dolor',
        'nausea': 'náusea',
        'dizziness': 'mareo',
        'fatigue': 'fatiga',
        'chest pain': 'dolor en el pecho',
        'shortness of breath': 'dificultad para respirar',
        'abdominal pain': 'dolor abdominal',
        'vomiting': 'vómitos',
        'diarrhea': 'diarrea',
        'constipation': 'estreñimiento',
        'rash': 'erupción',
        'swelling': 'hinchazón',
        'bleeding': 'sangrado'
      },
      followUpQuestions: [
        '¿Cuánto tiempo ha estado experimentando estos síntomas?',
        '¿Están empeorando, mejorando o se mantienen igual?',
        '¿Tiene otros síntomas?',
        '¿Ha tomado algún medicamento para esto?',
        '¿Tiene alguna alergia?',
        '¿Ha tenido síntomas similares antes?'
      ],
      recommendations: [
        'Monitoree sus síntomas durante 24-48 horas',
        'Programe una cita rutinaria con su proveedor de salud',
        'Mantenga un diario de síntomas',
        'Manténgase hidratado y descanse adecuadamente',
        'Evite actividades extenuantes si experimenta dolor',
        'Contacte servicios de emergencia si los síntomas empeoran'
      ]
    },
    {
      code: 'fr',
      name: 'French',
      nativeName: 'Français',
      flag: '🇫🇷',
      greeting: 'Bonjour! Je suis Dr. IA, votre assistant de santé virtuel. Comment puis-je vous aider aujourd\'hui?',
      medicalTerms: {
        'headache': 'mal de tête',
        'fever': 'fièvre',
        'cough': 'toux',
        'pain': 'douleur',
        'nausea': 'nausée',
        'dizziness': 'vertige',
        'fatigue': 'fatigue',
        'chest pain': 'douleur thoracique',
        'shortness of breath': 'essoufflement',
        'abdominal pain': 'douleur abdominale',
        'vomiting': 'vomissements',
        'diarrhea': 'diarrhée',
        'constipation': 'constipation',
        'rash': 'éruption',
        'swelling': 'gonflement',
        'bleeding': 'saignement'
      },
      followUpQuestions: [
        'Depuis combien de temps ressentez-vous ces symptômes?',
        'S\'aggravent-ils, s\'améliorent-ils ou restent-ils identiques?',
        'Avez-vous d\'autres symptômes?',
        'Avez-vous pris des médicaments pour cela?',
        'Avez-vous des allergies?',
        'Avez-vous déjà eu des symptômes similaires?'
      ],
      recommendations: [
        'Surveillez vos symptômes pendant 24-48 heures',
        'Prenez rendez-vous avec votre professionnel de santé',
        'Tenez un journal des symptômes',
        'Restez hydraté et reposez-vous suffisamment',
        'Évitez les activités intenses si vous ressentez de la douleur',
        'Contactez les services d\'urgence si les symptômes s\'aggravent'
      ]
    },
    {
      code: 'de',
      name: 'German',
      nativeName: 'Deutsch',
      flag: '🇩🇪',
      greeting: 'Hallo! Ich bin Dr. KI, Ihr virtueller Gesundheitsassistent. Wie kann ich Ihnen heute helfen?',
      medicalTerms: {
        'headache': 'Kopfschmerzen',
        'fever': 'Fieber',
        'cough': 'Husten',
        'pain': 'Schmerz',
        'nausea': 'Übelkeit',
        'dizziness': 'Schwindel',
        'fatigue': 'Müdigkeit',
        'chest pain': 'Brustschmerzen',
        'shortness of breath': 'Atemnot',
        'abdominal pain': 'Bauchschmerzen',
        'vomiting': 'Erbrechen',
        'diarrhea': 'Durchfall',
        'constipation': 'Verstopfung',
        'rash': 'Ausschlag',
        'swelling': 'Schwellung',
        'bleeding': 'Blutung'
      },
      followUpQuestions: [
        'Wie lange haben Sie diese Symptome bereits?',
        'Werden sie schlimmer, besser oder bleiben sie gleich?',
        'Haben Sie andere Symptome?',
        'Haben Sie Medikamente dafür eingenommen?',
        'Haben Sie Allergien?',
        'Hatten Sie schon einmal ähnliche Symptome?'
      ],
      recommendations: [
        'Überwachen Sie Ihre Symptome für 24-48 Stunden',
        'Vereinbaren Sie einen Termin mit Ihrem Arzt',
        'Führen Sie ein Symptomtagebuch',
        'Bleiben Sie hydratisiert und ruhen Sie sich ausreichend aus',
        'Vermeiden Sie anstrengende Aktivitäten bei Schmerzen',
        'Kontaktieren Sie den Notdienst bei Verschlechterung'
      ]
    },
    {
      code: 'pt',
      name: 'Portuguese',
      nativeName: 'Português',
      flag: '🇵🇹',
      greeting: 'Olá! Sou o Dr. IA, seu assistente de saúde virtual. Como posso ajudá-lo hoje?',
      medicalTerms: {
        'headache': 'dor de cabeça',
        'fever': 'febre',
        'cough': 'tosse',
        'pain': 'dor',
        'nausea': 'náusea',
        'dizziness': 'tontura',
        'fatigue': 'fadiga',
        'chest pain': 'dor no peito',
        'shortness of breath': 'falta de ar',
        'abdominal pain': 'dor abdominal',
        'vomiting': 'vômito',
        'diarrhea': 'diarreia',
        'constipation': 'constipação',
        'rash': 'erupção',
        'swelling': 'inchaço',
        'bleeding': 'sangramento'
      },
      followUpQuestions: [
        'Há quanto tempo você está sentindo esses sintomas?',
        'Eles estão piorando, melhorando ou permanecendo iguais?',
        'Você tem outros sintomas?',
        'Você tomou algum medicamento para isso?',
        'Você tem alguma alergia?',
        'Você já teve sintomas similares antes?'
      ],
      recommendations: [
        'Monitore seus sintomas por 24-48 horas',
        'Agende uma consulta de rotina com seu médico',
        'Mantenha um diário de sintomas',
        'Mantenha-se hidratado e descanse adequadamente',
        'Evite atividades extenuantes se sentir dor',
        'Entre em contato com serviços de emergência se os sintomas piorarem'
      ]
    },
    {
      code: 'it',
      name: 'Italian',
      nativeName: 'Italiano',
      flag: '🇮🇹',
      greeting: 'Ciao! Sono il Dr. IA, il tuo assistente sanitario virtuale. Come posso aiutarti oggi?',
      medicalTerms: {
        'headache': 'mal di testa',
        'fever': 'febbre',
        'cough': 'tosse',
        'pain': 'dolore',
        'nausea': 'nausea',
        'dizziness': 'vertigini',
        'fatigue': 'stanchezza',
        'chest pain': 'dolore al petto',
        'shortness of breath': 'mancanza di respiro',
        'abdominal pain': 'dolore addominale',
        'vomiting': 'vomito',
        'diarrhea': 'diarrea',
        'constipation': 'stipsi',
        'rash': 'eruzione cutanea',
        'swelling': 'gonfiore',
        'bleeding': 'sanguinamento'
      },
      followUpQuestions: [
        'Da quanto tempo avverti questi sintomi?',
        'Stanno peggiorando, migliorando o rimangono uguali?',
        'Hai altri sintomi?',
        'Hai assunto farmaci per questo?',
        'Hai allergie?',
        'Hai mai avuto sintomi simili prima?'
      ],
      recommendations: [
        'Monitora i tuoi sintomi per 24-48 ore',
        'Programma una visita di routine con il tuo medico',
        'Tieni un diario dei sintomi',
        'Rimani idratato e riposa adeguatamente',
        'Evita attività faticose se provi dolore',
        'Contatta i servizi di emergenza se i sintomi peggiorano'
      ]
    },
    {
      code: 'zh',
      name: 'Chinese',
      nativeName: '中文',
      flag: '🇨🇳',
      greeting: '您好！我是AI医生，您的虚拟健康助手。今天我能为您做些什么？',
      medicalTerms: {
        'headache': '头痛',
        'fever': '发烧',
        'cough': '咳嗽',
        'pain': '疼痛',
        'nausea': '恶心',
        'dizziness': '头晕',
        'fatigue': '疲劳',
        'chest pain': '胸痛',
        'shortness of breath': '呼吸困难',
        'abdominal pain': '腹痛',
        'vomiting': '呕吐',
        'diarrhea': '腹泻',
        'constipation': '便秘',
        'rash': '皮疹',
        'swelling': '肿胀',
        'bleeding': '出血'
      },
      followUpQuestions: [
        '您出现这些症状多久了？',
        '症状是加重、改善还是保持不变？',
        '您还有其他症状吗？',
        '您是否服用了相关药物？',
        '您有过敏史吗？',
        '您之前有过类似症状吗？'
      ],
      recommendations: [
        '监测症状24-48小时',
        '预约常规医疗检查',
        '记录症状日记',
        '保持水分摄入和充分休息',
        '如有疼痛避免剧烈活动',
        '症状加重时联系急救服务'
      ]
    },
    {
      code: 'ja',
      name: 'Japanese',
      nativeName: '日本語',
      flag: '🇯🇵',
      greeting: 'こんにちは！私はAI医師、あなたの仮想健康アシスタントです。今日はどのようにお手伝いできますか？',
      medicalTerms: {
        'headache': '頭痛',
        'fever': '発熱',
        'cough': '咳',
        'pain': '痛み',
        'nausea': '吐き気',
        'dizziness': 'めまい',
        'fatigue': '疲労',
        'chest pain': '胸痛',
        'shortness of breath': '息切れ',
        'abdominal pain': '腹痛',
        'vomiting': '嘔吐',
        'diarrhea': '下痢',
        'constipation': '便秘',
        'rash': '発疹',
        'swelling': '腫れ',
        'bleeding': '出血'
      },
      followUpQuestions: [
        'これらの症状はいつからありますか？',
        '症状は悪化、改善、それとも同じ状態ですか？',
        '他の症状はありますか？',
        'この症状に対して薬を服用しましたか？',
        'アレルギーはありますか？',
        '以前に同様の症状がありましたか？'
      ],
      recommendations: [
        '症状を24-48時間監視してください',
        '医療機関で定期検査を予約してください',
        '症状日誌をつけてください',
        '水分を十分に取り、適切に休息してください',
        '痛みがある場合は激しい運動を避けてください',
        '症状が悪化した場合は救急サービスに連絡してください'
      ]
    }
  ];

  /**
   * Detect language from text input
   */
  async detectLanguage(text: string): Promise<DetectedLanguage> {
    // Simple language detection based on common words and patterns
    // Indian languages are prioritized first
    const languagePatterns = {
      'hi': /^(मैं|मुझे|है|हैं|का|की|के|और|या|लेकिन|नहीं|हाँ|नमस्ते|स्वागत|दर्द|बुखार|खांसी|सिरदर्द|पेट|छाती|उल्टी|दस्त|कब्ज|दाने|सूजन|रक्तस्राव|डॉक्टर|हॉस्पिटल|दवा|लक्षण|एलर्जी|थकान|चक्कर|मतली|वेदना|आराम|इलाज|जांच|परीक्षण)/,
      'bn': /^(আমি|আমাকে|হয়|হয়েছে|এর|এবং|অথবা|কিন্তু|না|হ্যাঁ|হ্যালো|স্বাগতম|ব্যথা|জ্বর|কাশি|মাথাব্যথা|পেট|বুক|বমি|ডায়রিয়া|কোষ্ঠকাঠিন্য|ফুসকুড়ি|ফোলা|রক্তপাত|ডাক্তার|হাসপাতাল|ঔষধ|লক্ষণ|অ্যালার্জি|ক্লান্তি|মাথা ঘোরা|বমি বমি ভাব|বেদনা|বিশ্রাম|চিকিৎসা|পরীক্ষা)/,
      'ta': /^(நான்|எனக்கு|உள்ளது|உள்ளன|இன்|மற்றும்|அல்லது|ஆனால்|இல்லை|ஆம்|வணக்கம்|வரவேற்கிறேன்|வலி|காய்ச்சல்|இருமல்|தலைவலி|வயிறு|மார்பு|வாந்தி|வயிற்றுப்போக்கு|மலச்சிக்கல்|சொறி|வீக்கம்|இரத்தப்போக்கு|மருத்துவர்|மருத்துவமனை|மருந்து|அறிகுறிகள்|ஒவ்வாமை|சோர்வு|தலைச்சுற்றல்|குமட்டல்|நோவு|ஓய்வு|சிகிச்சை|பரிசோதனை)/,
      'te': /^(నేను|నాకు|ఉంది|ఉన్నాయి|యొక్క|మరియు|లేదా|కానీ|లేదు|అవును|హలో|స్వాగతం|నొప్పి|జ్వరం|దగ్గు|తలనొప్పి|వయరు|ఛాతీ|వాంతి|అతిసారం|మలబద్ధకం|చర్మం మీద మచ్చలు|వాపు|రక్తస్రావం|డాక్టర్|ఆసుపత్రి|మందు|లక్షణాలు|అలెర్జీ|అలసట|తల తిరగడం|వికారం|వేదన|విశ్రాంతి|చికిత్స|పరీక్ష)/,
      'mr': /^(मी|मला|आहे|आहेत|चा|ची|चे|आणि|किंवा|पण|नाही|होय|नमस्कार|स्वागत|वेदना|ताप|खोकला|डोकेदुखी|पोट|छाती|उलट्या|अतिसार|मलबद्धता|पुरळ|सूज|रक्तस्त्राव|डॉक्टर|रुग्णालय|औषध|लक्षणे|अॅलर्जी|थकवा|चक्कर|मळमळ|दुखणे|विश्रांती|उपचार|तपासणी)/,
      'gu': /^(હું|મને|છે|છે|નો|ની|ના|અને|અથવા|પણ|નહીં|હા|નમસ્તે|સ્વાગત|દુખાવો|તાવ|ઉધરસ|માથાનો દુખાવો|પેટ|છાતી|ઉલટી|ઝાડા|કબજિયાત|ચામડી પર ફોલ્લા|સોજો|રક્તસ્રાવ|ડૉક્ટર|હોસ્પિટલ|દવા|લક્ષણો|એલર્જી|થાક|ચક્કર|મચકોડા|વેદના|આરામ|ઇલાજ|પરીક્ષણ)/,
      'kn': /^(ನಾನು|ನನಗೆ|ಉಂಟು|ಉಂಟು|ಅಥವಾ|ಮತ್ತು|ಅಥವಾ|ಆದರೆ|ಇಲ್ಲ|ಹೌದು|ನಮಸ್ಕಾರ|ಸ್ವಾಗತ|ನೋವು|ಜ್ವರ|ಎದೆಗುಟ್ಟು|ತಲೆನೋವು|ಹೊಟ್ಟೆ|ಎದೆ|ವಾಂತಿ|ಅತಿಸಾರ|ಮಲಬದ್ಧತೆ|ಚರ್ಮದ ಮಚ್ಚೆಗಳು|ಊತ|ರಕ್ತಸ್ರಾವ|ವೈದ್ಯ|ಆಸ್ಪತ್ರೆ|ಮದ್ದು|ರೋಗಲಕ್ಷಣಗಳು|ಅಲರ್ಜಿ|ಅಲಸತೆ|ತಲೆತಿರುಗುವಿಕೆ|ಓಕರಿಕೆ|ವೇದನೆ|ವಿಶ್ರಾಂತಿ|ಚಿಕಿತ್ಸೆ|ಪರೀಕ್ಷೆ)/,
      'ml': /^(ഞാൻ|എനിക്ക്|ഉണ്ട്|ഉണ്ട്|ആണ്|ആണ്|ആണ്|ഒപ്പം|അല്ലെങ്കിൽ|പക്ഷേ|ഇല്ല|അതെ|ഹലോ|സ്വാഗതം|വേദന|പനി|ചുമ|തലവേദന|വയറ്|മാറിടം|ഛർദ്ദി|വയറിളക്കം|മലബന്ധം|ചൊറിച്ചിൽ|വീക്കം|രക്തസ്രാവം|വൈദ്യൻ|ആശുപത്രി|മരുന്ന്|ലക്ഷണങ്ങൾ|അലർജി|ക്ഷീണം|തലചുറ്റൽ|ഓക്കാനം|വേദന|വിശ്രമം|ചികിത്സ|പരീക്ഷണം)/,
      'pa': /^(ਮੈਂ|ਮੈਨੂੰ|ਹੈ|ਹਨ|ਦਾ|ਦੀ|ਦੇ|ਅਤੇ|ਜਾਂ|ਪਰ|ਨਹੀਂ|ਹਾਂ|ਸਤ ਸ੍ਰੀ ਅਕਾਲ|ਸਵਾਗਤ|ਦਰਦ|ਬੁਖਾਰ|ਖੰਘ|ਸਿਰ ਦਰਦ|ਪੇਟ|ਛਾਤੀ|ਉਲਟੀ|ਦਸਤ|ਕਬਜ਼|ਖਾਰਸ਼|ਸੋਜ|ਖੂਨ ਵਹਿਣਾ|ਡਾਕਟਰ|ਹਸਪਤਾਲ|ਦਵਾਈ|ਲੱਛਣ|ਐਲਰਜੀ|ਥਕਾਵਟ|ਚੱਕਰ|ਮਤਲੀ|ਦਰਦ|ਆਰਾਮ|ਇਲਾਜ|ਪਰੀਖਿਆ)/,
      'en': /^(the|and|or|but|in|on|at|to|for|of|with|by|is|are|was|were|have|has|had|will|would|could|should|can|may|might|do|does|did|not|no|yes|hello|hi|good|bad|pain|hurt|sick|doctor|hospital|medicine|symptoms?|fever|headache|cough|nausea|dizziness|fatigue|chest|abdominal|vomiting|diarrhea|constipation|rash|swelling|bleeding)/i,
      'es': /^(el|la|los|las|y|o|pero|en|sobre|a|para|de|con|por|es|son|era|eran|tiene|tienen|tenía|tenían|será|serían|podría|debería|puede|pueden|hace|hacen|hizo|hicieron|no|sí|hola|bueno|malo|dolor|herido|enfermo|médico|hospital|medicina|síntomas?|fiebre|dolor de cabeza|tos|náusea|mareo|fatiga|pecho|abdominal|vómitos|diarrea|estreñimiento|erupción|hinchazón|sangrado)/i,
      'fr': /^(le|la|les|et|ou|mais|dans|sur|à|pour|de|avec|par|est|sont|était|étaient|a|ont|avait|avaient|sera|seraient|pourrait|devrait|peut|peuvent|fait|font|fit|firent|non|oui|bonjour|bon|mauvais|douleur|blessé|malade|médecin|hôpital|médecine|symptômes?|fièvre|mal de tête|toux|nausée|vertige|fatigue|poitrine|abdominal|vomissements|diarrhée|constipation|éruption|gonflement|saignement)/i,
      'de': /^(der|die|das|den|dem|des|und|oder|aber|in|auf|an|zu|für|von|mit|durch|ist|sind|war|waren|hat|haben|hatte|hatten|wird|würden|könnte|sollte|kann|können|tut|tun|tat|taten|nein|ja|hallo|gut|schlecht|schmerz|verletzt|krank|arzt|krankenhaus|medizin|symptome?|fieber|kopfschmerzen|husten|übelkeit|schwindel|müdigkeit|brust|bauch|erbrechen|durchfall|verstopfung|ausschlag|schwellung|blutung)/i,
      'pt': /^(o|a|os|as|e|ou|mas|em|sobre|a|para|de|com|por|é|são|era|eram|tem|têm|tinha|tinham|será|seriam|poderia|deveria|pode|podem|faz|fazem|fez|fizeram|não|sim|olá|bom|ruim|dor|ferido|doente|médico|hospital|medicina|sintomas?|febre|dor de cabeça|tosse|náusea|tontura|fadiga|peito|abdominal|vômito|diarreia|constipação|erupção|inchaço|sangramento)/i,
      'it': /^(il|la|i|gli|e|o|ma|in|su|a|per|di|con|da|è|sono|era|erano|ha|hanno|aveva|avevano|sarà|sarebbero|potrebbe|dovrebbe|può|possono|fa|fanno|fece|fecero|no|sì|ciao|buono|cattivo|dolore|ferito|malato|medico|ospedale|medicina|sintomi?|febbre|mal di testa|tosse|nausea|vertigini|stanchezza|petto|addominale|vomito|diarrea|stipsi|eruzione|gonfiore|sanguinamento)/i,
      'zh': /^(的|和|或|但是|在|上|到|为|的|与|通过|是|有|会|可以|应该|做|不|是的|你好|好|坏|疼痛|受伤|生病|医生|医院|药物|症状?|发烧|头痛|咳嗽|恶心|头晕|疲劳|胸部|腹部|呕吐|腹泻|便秘|皮疹|肿胀|出血)/,
      'ja': /^(の|と|または|しかし|で|に|へ|の|と|から|は|が|を|に|も|する|できる|すべき|する|ない|はい|こんにちは|良い|悪い|痛み|けが|病気|医者|病院|薬|症状?|熱|頭痛|咳|吐き気|めまい|疲労|胸|腹|嘔吐|下痢|便秘|発疹|腫れ|出血)/
    };

    let bestMatch = { language: 'en', confidence: 0.1, code: 'en', name: 'English' };
    
    for (const [code, pattern] of Object.entries(languagePatterns)) {
      const matches = text.match(pattern);
      if (matches && matches.length > bestMatch.confidence) {
        const langConfig = this.supportedLanguages.find(l => l.code === code);
        if (langConfig) {
          bestMatch = {
            language: langConfig.name,
            confidence: Math.min(matches.length / 10, 0.95), // Normalize confidence
            code: code,
            name: langConfig.name
          };
        }
      }
    }

    return bestMatch;
  }

  /**
   * Get language configuration
   */
  getLanguageConfig(languageCode: string): LanguageConfig | null {
    return this.supportedLanguages.find(lang => lang.code === languageCode) || null;
  }

  /**
   * Get all supported languages
   */
  getSupportedLanguages(): LanguageConfig[] {
    return this.supportedLanguages;
  }

  /**
   * Translate medical terms to target language
   */
  translateMedicalTerms(terms: string[], targetLanguage: string): string[] {
    const config = this.getLanguageConfig(targetLanguage);
    if (!config) return terms;

    return terms.map(term => {
      const englishTerm = term.toLowerCase();
      return config.medicalTerms[englishTerm] || term;
    });
  }

  /**
   * Get localized greeting
   */
  getLocalizedGreeting(languageCode: string): string {
    const config = this.getLanguageConfig(languageCode);
    return config?.greeting || this.supportedLanguages[0].greeting;
  }

  /**
   * Get localized follow-up questions
   */
  getLocalizedFollowUpQuestions(languageCode: string): string[] {
    const config = this.getLanguageConfig(languageCode);
    return config?.followUpQuestions || this.supportedLanguages[0].followUpQuestions;
  }

  /**
   * Get localized recommendations
   */
  getLocalizedRecommendations(languageCode: string): string[] {
    const config = this.getLanguageConfig(languageCode);
    return config?.recommendations || this.supportedLanguages[0].recommendations;
  }

  /**
   * Generate localized medical response
   */
  generateLocalizedMedicalResponse(
    symptoms: string[],
    severity: string,
    urgency: string,
    languageCode: string
  ): string {
    const config = this.getLanguageConfig(languageCode);
    if (!config) return this.generateLocalizedMedicalResponse(symptoms, severity, urgency, 'en');

    const localizedSymptoms = this.translateMedicalTerms(symptoms, languageCode);
    const followUpQuestions = this.getLocalizedFollowUpQuestions(languageCode);
    const recommendations = this.getLocalizedRecommendations(languageCode);

    const randomFollowUp = followUpQuestions[Math.floor(Math.random() * followUpQuestions.length)];
    const randomRecommendation = recommendations[Math.floor(Math.random() * recommendations.length)];

    if (urgency === 'emergency') {
      return `Basándome en sus síntomas (${localizedSymptoms.join(', ')}), esto requiere atención médica inmediata. Por favor, llame a servicios de emergencia o vaya a la sala de emergencias más cercana de inmediato.`;
    } else if (urgency === 'urgent') {
      return `Recomiendo ver a un proveedor de salud dentro de las 24 horas. ${randomFollowUp} ${randomRecommendation}`;
    } else {
      return `Basándome en sus síntomas (${localizedSymptoms.join(', ')}), recomiendo monitorear su condición y programar una cita de rutina con su proveedor de salud. ${randomFollowUp}`;
    }
  }
}

export default LanguageDetectionService; 