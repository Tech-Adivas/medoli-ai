"""
AI Conversation Service
Handles real-time AI conversations with multiple AI models
"""

import asyncio
import json
import base64
import os
from typing import Dict, List, Any, AsyncGenerator, Optional
from datetime import datetime, timedelta
import structlog

import openai
import anthropic
from langchain.chat_models import ChatOpenAI, ChatAnthropic
from langchain.schema import HumanMessage, AIMessage, SystemMessage
from langchain.memory import ConversationBufferWindowMemory
from langchain.embeddings import OpenAIEmbeddings
from langchain.vectorstores import Chroma
from langchain.retrievers import ContextualCompressionRetriever
from langchain.retrievers.document_compressors import LLMChainExtractor

from app.core.config import settings
from app.models.conversation import ConversationMessage, AIResponse, ConversationContext
from app.models.user import User, UserCreate, UserLogin
from app.database import get_db
from app.core.security import hash_password, verify_password, create_token
from app.core.encryption import encrypt_data, decrypt_data

logger = structlog.get_logger()

class AIConversationService:
    """AI Conversation Service with multiple AI models and conversation memory"""
    
    def __init__(self):
        self.openai_client = None
        self.anthropic_client = None
        self.chat_model = None
        self.embeddings = None
        self.vector_store = None
        self.conversation_memories: Dict[str, ConversationBufferWindowMemory] = {}
        self.user_contexts: Dict[str, ConversationContext] = {}
        self.initialized = False
        
        # Medical knowledge base
        self.medical_knowledge = {
            "symptoms": {},
            "diseases": {},
            "medications": {},
            "procedures": {},
            "nutrition": {}
        }
        
        # Multi-language support
        self.language_models = {
            "en": "gpt-4",
            "hi": "gpt-4",  # Hindi
            "ta": "gpt-4",  # Tamil
            "te": "gpt-4",  # Telugu
            "bn": "gpt-4",  # Bengali
            "mr": "gpt-4",  # Marathi
            "gu": "gpt-4",  # Gujarati
            "kn": "gpt-4",  # Kannada
            "ml": "gpt-4",  # Malayalam
            "pa": "gpt-4",  # Punjabi
            "or": "gpt-4",  # Odia
            "as": "gpt-4"   # Assamese
        }
    
    async def initialize(self):
        """Initialize AI models and services"""
        try:
            logger.info("Initializing AI Conversation Service")
            
            # Initialize OpenAI client with fallback for testing
            openai_key = getattr(settings, 'OPENAI_API_KEY', None) or os.getenv('OPENAI_API_KEY')
            anthropic_key = getattr(settings, 'ANTHROPIC_API_KEY', None) or os.getenv('ANTHROPIC_API_KEY')
            
            if openai_key:
                self.openai_client = openai.AsyncOpenAI(
                    api_key=openai_key,
                    base_url=getattr(settings, 'OPENAI_BASE_URL', None)
                )
                
                # Initialize LangChain chat model
                self.chat_model = ChatOpenAI(
                    model_name="gpt-4",
                    temperature=0.7,
                    max_tokens=1000,
                    openai_api_key=openai_key
                )
                
                # Initialize embeddings
                self.embeddings = OpenAIEmbeddings(
                    openai_api_key=openai_key
                )
            else:
                logger.warning("OpenAI API key not found, using mock responses for testing")
                self.openai_client = None
                self.chat_model = None
                self.embeddings = None
            
            # Initialize Anthropic client
            if anthropic_key:
                self.anthropic_client = anthropic.AsyncAnthropic(
                    api_key=anthropic_key
                )
            else:
                logger.warning("Anthropic API key not found, using mock responses for testing")
                self.anthropic_client = None
            
            # Initialize vector store for medical knowledge
            await self._initialize_medical_knowledge()
            
            # Load conversation templates
            await self._load_conversation_templates()
            
            self.initialized = True
            logger.info("AI Conversation Service initialized successfully")
            
        except Exception as e:
            logger.error("Failed to initialize AI Conversation Service", error=str(e))
            raise
    
    async def _initialize_medical_knowledge(self):
        """Initialize medical knowledge base"""
        try:
            # Load medical knowledge from various sources
            medical_sources = [
                "pubmed_articles",
                "clinical_guidelines", 
                "drug_database",
                "symptom_checker",
                "nutrition_database"
            ]
            
            for source in medical_sources:
                await self._load_medical_source(source)
            
            # Create vector store for semantic search
            texts = []
            metadatas = []
            
            for category, items in self.medical_knowledge.items():
                for item_id, item_data in items.items():
                    texts.append(item_data.get("description", ""))
                    metadatas.append({
                        "category": category,
                        "id": item_id,
                        "source": item_data.get("source", "")
                    })
            
            if texts:
                self.vector_store = Chroma.from_texts(
                    texts=texts,
                    metadatas=metadatas,
                    embedding=self.embeddings
                )
            
            logger.info("Medical knowledge base initialized")
            
        except Exception as e:
            logger.error("Failed to initialize medical knowledge", error=str(e))
    
    async def _load_medical_source(self, source: str):
        """Load medical data from a specific source"""
        # This would integrate with medical databases, APIs, etc.
        # For now, we'll use placeholder data
        pass
    
    async def _load_conversation_templates(self):
        """Load conversation templates for different scenarios"""
        self.conversation_templates = {
            "greeting": {
                "en": "Hello! I'm Medora, your AI healthcare assistant. How can I help you today?",
                "hi": "नमस्ते! मैं मेदोरा हूं, आपकी AI स्वास्थ्य सहायक। मैं आज आपकी कैसे मदद कर सकती हूं?",
                "ta": "வணக்கம்! நான் மெடோரா, உங்கள் AI சுகாதார உதவியாளர். இன்று நான் உங்களுக்கு எப்படி உதவ முடியும்?",
                "te": "నమస్కారం! నేను మెదోరా, మీ AI ఆరోగ్య సహాయకుడు. నేను ఈరోజు మీకు ఎలా సహాయం చేయగలను?",
                "bn": "হ্যালো! আমি মেদোরা, আপনার AI স্বাস্থ্য সহকারী। আজ আমি আপনাকে কীভাবে সাহায্য করতে পারি?",
                "mr": "नमस्कार! मी मेदोरा आहे, तुमची AI आरोग्य सहाय्यक. आज मी तुमची कशी मदत करू शकते?",
                "gu": "નમસ્તે! હું મેદોરા છું, તમારી AI સ્વાસ્થ્ય સહાયક. આજે હું તમારી કેવી રીતે મદદ કરી શકું છું?",
                "kn": "ನಮಸ್ಕಾರ! ನಾನು ಮೆದೋರಾ, ನಿಮ್ಮ AI ಆರೋಗ್ಯ ಸಹಾಯಕ. ಇಂದು ನಾನು ನಿಮಗೆ ಹೇಗೆ ಸಹಾಯ ಮಾಡಬಹುದು?",
                "ml": "നമസ്കാരം! ഞാൻ മെദോര, നിങ്ങളുടെ AI ആരോഗ്യ സഹായി. ഇന്ന് ഞാൻ നിങ്ങളെ എങ്ങനെ സഹായിക്കാം?",
                "pa": "ਸਤ ਸ੍ਰੀ ਅਕਾਲ! ਮੈਂ ਮੇਦੋਰਾ ਹਾਂ, ਤੁਹਾਡੀ AI ਸਿਹਤ ਸਹਾਇਕ। ਅੱਜ ਮੈਂ ਤੁਹਾਡੀ ਕਿਵੇਂ ਮਦਦ ਕਰ ਸਕਦਾ ਹਾਂ?",
                "or": "ନମସ୍କାର! ମୁଁ ମେଦୋରା, ତୁମର AI ସ୍ୱାସ୍ଥ୍ୟ ସହାୟକ। ଆଜି ମୁଁ ତୁମକୁ କିପରି ସହାୟତା କରିପାରେ?",
                "as": "নমস্কাৰ! মই মেদোৰা, আপোনাৰ AI স্বাস্থ্য সহায়ক। আজি মই আপোনাক কেনেকৈ সহায় কৰিব পাৰোঁ?"
            },
            "symptom_analysis": {
                "en": "I understand you're experiencing symptoms. Let me help you analyze them. Please describe your symptoms in detail.",
                "hi": "मैं समझता हूं कि आप लक्षणों का अनुभव कर रहे हैं। मुझे उनका विश्लेषण करने में मदद करें। कृपया अपने लक्षणों का विस्तार से वर्णन करें।",
                "ta": "நீங்கள் அறிகுறிகளை அனுபவிக்கிறீர்கள் என்பதை நான் புரிந்துகொள்கிறேன். அவற்றை பகுப்பாய்வு செய்ய எனக்கு உதவுங்கள். தயவுசெய்து உங்கள் அறிகுறிகளை விரிவாக விவரிக்கவும்.",
                "te": "మీరు లక్షణాలను అనుభవిస్తున్నారని నేను అర్థం చేసుకుంటున్నాను. వాటిని విశ్లేషించడానికి నాకు సహాయం చేయండి. దయచేసి మీ లక్షణాలను వివరంగా వివరించండి.",
                "bn": "আমি বুঝতে পারছি আপনি লক্ষণগুলি অনুভব করছেন। আমাকে সেগুলি বিশ্লেষণ করতে সাহায্য করুন। অনুগ্রহ করে আপনার লক্ষণগুলি বিস্তারিতভাবে বর্ণনা করুন।",
                "mr": "मी समजतो की तुम्ही लक्षणे अनुभवत आहात. त्यांचे विश्लेषण करण्यात मला मदत करा. कृपया तुमची लक्षणे तपशीलवार वर्णन करा.",
                "gu": "હું સમજું છું કે તમે લક્ષણોનો અનુભવ કરી રહ્યા છો. તેમનું વિશ્લેષણ કરવામાં મને મદદ કરો. કૃપા કરીને તમારા લક્ષણોનું વિગતવાર વર્ણન કરો.",
                "kn": "ನೀವು ರೋಗಲಕ್ಷಣಗಳನ್ನು ಅನುಭವಿಸುತ್ತಿದ್ದೀರಿ ಎಂದು ನಾನು ಅರ್ಥಮಾಡಿಕೊಳ್ಳುತ್ತೇನೆ. ಅವುಗಳನ್ನು ವಿಶ್ಲೇಷಿಸಲು ನನಗೆ ಸಹಾಯ ಮಾಡಿ. ದಯವಿಟ್ಟು ನಿಮ್ಮ ರೋಗಲಕ್ಷಣಗಳನ್ನು ವಿವರವಾಗಿ ವಿವರಿಸಿ.",
                "ml": "നിങ്ങൾ ലക്ഷണങ്ങൾ അനുഭവിക്കുന്നുണ്ടെന്ന് ഞാൻ മനസ്സിലാക്കുന്നു. അവ വിശകലനം ചെയ്യാൻ എന്നെ സഹായിക്കൂ. ദയവായി നിങ്ങളുടെ ലക്ഷണങ്ങൾ വിശദമായി വിവരിക്കുക.",
                "pa": "ਮੈਂ ਸਮਝਦਾ ਹਾਂ ਕਿ ਤੁਸੀਂ ਲੱਛਣਾਂ ਦਾ ਅਨੁਭਵ ਕਰ ਰਹੇ ਹੋ। ਮੈਨੂੰ ਉਹਨਾਂ ਦਾ ਵਿਸ਼ਲੇਸ਼ਣ ਕਰਨ ਵਿੱਚ ਮਦਦ ਕਰੋ। ਕਿਰਪਾ ਕਰਕੇ ਆਪਣੇ ਲੱਛਣਾਂ ਦਾ ਵਿਸਤ੍ਰਿਤ ਵੇਰਵਾ ਦਿਓ।",
                "or": "ମୁଁ ବୁଝୁଛି ଯେ ଆପଣ ଲକ୍ଷଣଗୁଡ଼ିକ ଅନୁଭବ କରୁଛନ୍ତି। ସେଗୁଡ଼ିକର ବିଶ୍ଳେଷଣ କରିବାରେ ମୋତେ ସହାୟତା କରନ୍ତୁ। ଦୟାକରି ଆପଣଙ୍କ ଲକ୍ଷଣଗୁଡ଼ିକ ବିସ୍ତୃତ ଭାବରେ ବର୍ଣ୍ଣନା କରନ୍ତୁ।",
                "as": "মই বুজিছোঁ যে আপুনি লক্ষণবোৰ অনুভৱ কৰিছে। সেইবোৰ বিশ্লেষণ কৰাত মোক সহায় কৰক। অনুগ্ৰহ কৰি আপোনাৰ লক্ষণবোৰ বিস্তৃতভাৱে বৰ্ণনা কৰক।"
            },
            "emergency": {
                "en": "This appears to be a medical emergency. Please seek immediate medical attention or call emergency services.",
                "hi": "यह एक चिकित्सीय आपातकाल प्रतीत होता है। कृपया तुरंत चिकित्सा सहायता लें या आपातकालीन सेवाओं को कॉल करें।",
                "ta": "இது ஒரு மருத்துவ அவசரநிலை போல் தெரிகிறது. தயவுசெய்து உடனடி மருத்துவ உதவியை நாடுங்கள் அல்லது அவசர சேவைகளை அழைக்கவும்.",
                "te": "ఇది వైద్య అత్యవసర పరిస్థితిగా కనిపిస్తుంది. దయచేసి వెంటనే వైద్య సహాయం పొందండి లేదా అత్యవసర సేవలను కాల్ చేయండి.",
                "bn": "এটি একটি চিকিৎসা জরুরি অবস্থা বলে মনে হচ্ছে। অনুগ্রহ করে অবিলম্বে চিকিৎসা সহায়তা নিন বা জরুরি সেবা কল করুন।",
                "mr": "हे वैद्यकीय आणीबाणी वाटते. कृपया लगेच वैद्यकीय मदत घ्या किंवा आणीबाणी सेवा कॉल करा.",
                "gu": "આ એક તબીબી કટોકટી જણાય છે. કૃપા કરીને તરત જ તબીબી સહાય લો અથવા કટોકટી સેવાઓ કૉલ કરો.",
                "kn": "ಇದು ವೈದ್ಯಕೀಯ ತುರ್ತು ಪರಿಸ್ಥಿತಿಯಾಗಿ ಕಾಣುತ್ತದೆ. ದಯವಿಟ್ಟು ತಕ್ಷಣ ವೈದ್ಯಕೀಯ ಸಹಾಯ ಪಡೆಯಿರಿ ಅಥವಾ ತ ುರ್ತು ಸೇವೆಗಳನ್ನು ಕರೆ ಮಾಡಿ.",
                "ml": "ഇത് ഒരു മെഡിക്കൽ അടിയന്തിരാവസ്ഥയായി തോന്നുന്നു. ദയവായി ഉടൻ തന്നെ മെഡിക്കൽ സഹായം തേടുക അല്ലെങ്കിൽ അടിയന്തിര സേവനങ്ങൾ വിളിക്കുക.",
                "pa": "ਇਹ ਇੱਕ ਮੈਡੀਕਲ ਐਮਰਜੈਂਸੀ ਵਰਗਾ ਲੱਗਦਾ ਹੈ। ਕਿਰਪਾ ਕਰਕੇ ਤੁਰੰਤ ਮੈਡੀਕਲ ਸਹਾਇਤਾ ਲਓ ਜਾਂ ਐਮਰਜੈਂਸੀ ਸੇਵਾਵਾਂ ਨੂੰ ਕਾਲ ਕਰੋ।",
                "or": "ଏହା ଏକ ଚିକିତ୍ସା ଜରୁରୀକାଳୀନ ପରିସ୍ଥିତି ପରି ଦେଖାଯାଉଛି। ଦୟାକରି ତୁରନ୍ତ ଚିକିତ୍ସା ସହାୟତା ନିଅନ୍ତୁ କିମ୍ବା ଜରୁରୀକାଳୀନ ସେବା କଲ୍ କରନ୍ତୁ।",
                "as": "এইটো এটা চিকিৎসা জৰুৰীকালীন পৰিস্থিতি যেন লাগিছে। অনুগ্ৰহ কৰি তৎক্ষণাত চিকিৎসা সহায় লওক বা জৰুৰীকালীন সেৱা কল কৰক।"
            }
        }
    
    def is_initialized(self) -> bool:
        """Check if service is initialized"""
        return self.initialized
    
    async def create_user(self, user_data: UserCreate) -> User:
        """Create new user with encrypted data"""
        try:
            # Encrypt sensitive data
            encrypted_email = encrypt_data(user_data.email)
            encrypted_phone = encrypt_data(user_data.phone_number) if user_data.phone_number else None
            encrypted_address = encrypt_data(user_data.address) if user_data.address else None
            
            # Hash password
            hashed_password = hash_password(user_data.password)
            
            # Create user
            user = User(
                username=user_data.username,
                email=encrypted_email,
                phone_number=encrypted_phone,
                address=encrypted_address,
                hashed_password=hashed_password,
                full_name=user_data.full_name,
                role=user_data.role,
                preferred_language=user_data.preferred_language
            )
            
            # Save to database
            db = await get_db()
            db.add(user)
            await db.commit()
            await db.refresh(user)
            
            return user
            
        except Exception as e:
            logger.error("Failed to create user", error=str(e))
            raise
    
    async def authenticate_user(self, user_data: UserLogin) -> str:
        """Authenticate user and return JWT token"""
        try:
            db = await get_db()
            
            # Find user by email
            user = await db.query(User).filter(User.email == encrypt_data(user_data.email)).first()
            
            if not user or not verify_password(user_data.password, user.hashed_password):
                raise ValueError("Invalid credentials")
            
            # Create JWT token
            token = create_token({"sub": user.id})
            
            return token
            
        except Exception as e:
            logger.error("Authentication failed", error=str(e))
            raise
    
    async def process_message(
        self, 
        user_id: str, 
        message: str, 
        language: str = "en",
        context: Dict[str, Any] = None
    ) -> AIResponse:
        """Process user message and return AI response"""
        try:
            # Get or create conversation memory
            memory = self._get_conversation_memory(user_id)
            
            # Get user context
            user_context = self._get_user_context(user_id)
            
            # Analyze message intent
            intent = await self._analyze_intent(message, language)
            
            # Get relevant medical knowledge
            medical_context = await self._get_medical_context(message, language)
            
            # Build system prompt
            system_prompt = self._build_system_prompt(
                user_context=user_context,
                medical_context=medical_context,
                language=language,
                intent=intent
            )
            
            # Create conversation messages
            messages = [
                SystemMessage(content=system_prompt),
                *memory.chat_memory.messages,
                HumanMessage(content=message)
            ]
            
            # Get AI response
            if self.chat_model:
                response = await self.chat_model.agenerate([messages])
                ai_message = response.generations[0][0].text
            else:
                ai_message = f"Mock AI response for testing: I understand your message '{message}' in {language}. This is a test response from Medora AI healthcare assistant."
            
            # Update memory
            memory.chat_memory.add_user_message(message)
            memory.chat_memory.add_ai_message(ai_message)
            
            # Update user context
            await self._update_user_context(user_id, message, ai_message, intent)
            
            # Create response object
            ai_response = AIResponse(
                response=ai_message,
                confidence=0.95,
                intent=intent,
                medical_context=medical_context,
                language=language,
                timestamp=datetime.utcnow()
            )
            
            return ai_response
            
        except Exception as e:
            logger.error("Failed to process message", error=str(e))
            raise
    
    async def stream_response(
        self, 
        user_id: str, 
        message: str, 
        language: str = "en",
        context: Dict[str, Any] = None
    ) -> AsyncGenerator[str, None]:
        """Stream AI response in real-time"""
        try:
            # Get conversation memory
            memory = self._get_conversation_memory(user_id)
            
            # Build system prompt
            system_prompt = self._build_system_prompt(
                user_context=self._get_user_context(user_id),
                medical_context=await self._get_medical_context(message, language),
                language=language,
                intent=await self._analyze_intent(message, language)
            )
            
            # Create messages
            messages = [
                SystemMessage(content=system_prompt),
                *memory.chat_memory.messages,
                HumanMessage(content=message)
            ]
            
            # Stream response
            async for chunk in self.chat_model.astream(messages):
                if chunk.content:
                    yield chunk.content
                    
        except Exception as e:
            logger.error("Failed to stream response", error=str(e))
            yield f"Error: {str(e)}"
    
    async def _analyze_intent(self, message: str, language: str) -> str:
        """Analyze user message intent"""
        try:
            # Use AI to analyze intent
            intent_prompt = f"""
            Analyze the intent of this message: "{message}"
            Language: {language}
            
            Possible intents:
            - greeting
            - symptom_analysis
            - medical_question
            - nutrition_advice
            - emergency
            - general_health
            - appointment
            - medication
            - other
            
            Return only the intent category.
            """
            
            if self.openai_client:
                response = await self.openai_client.chat.completions.create(
                    model="gpt-4",
                    messages=[{"role": "user", "content": intent_prompt}],
                    max_tokens=50,
                    temperature=0.1
                )
                
                return response.choices[0].message.content.strip().lower()
            else:
                # Mock intent analysis for testing
                if "emergency" in message.lower() or "urgent" in message.lower():
                    return "emergency"
                elif "symptom" in message.lower() or "pain" in message.lower():
                    return "symptom_analysis"
                elif "nutrition" in message.lower() or "diet" in message.lower():
                    return "nutrition_advice"
                else:
                    return "general_health"
            
        except Exception as e:
            logger.error("Failed to analyze intent", error=str(e))
            return "general_health"
    
    async def _get_medical_context(self, message: str, language: str) -> Dict[str, Any]:
        """Get relevant medical context for the message"""
        try:
            if not self.vector_store:
                return {}
            
            # Search for relevant medical information
            docs = self.vector_store.similarity_search(message, k=3)
            
            context = {
                "relevant_conditions": [],
                "symptoms": [],
                "medications": [],
                "recommendations": []
            }
            
            for doc in docs:
                metadata = doc.metadata
                if metadata.get("category") == "symptoms":
                    context["symptoms"].append(doc.page_content)
                elif metadata.get("category") == "diseases":
                    context["relevant_conditions"].append(doc.page_content)
                elif metadata.get("category") == "medications":
                    context["medications"].append(doc.page_content)
                elif metadata.get("category") == "nutrition":
                    context["recommendations"].append(doc.page_content)
            
            return context
            
        except Exception as e:
            logger.error("Failed to get medical context", error=str(e))
            return {}
    
    def _build_system_prompt(
        self, 
        user_context: ConversationContext,
        medical_context: Dict[str, Any],
        language: str,
        intent: str
    ) -> str:
        """Build system prompt for AI conversation"""
        
        # Base prompt
        prompt = f"""
        You are Medora, an AI healthcare assistant designed for rural areas in India. 
        You communicate in {language} and provide medical guidance, symptom analysis, and health advice.
        
        IMPORTANT GUIDELINES:
        1. Always prioritize patient safety
        2. For emergencies, immediately direct to medical professionals
        3. Provide evidence-based medical information
        4. Be culturally sensitive and use simple language
        5. Maintain HIPAA/DPDP/GDPR compliance
        6. Never provide definitive diagnoses, only guidance
        7. Always recommend consulting healthcare professionals for serious concerns
        
        User Context:
        - Language: {language}
        - Previous conversations: {len(user_context.conversation_history)} messages
        - Health profile: {user_context.health_profile}
        
        Medical Context:
        - Relevant symptoms: {medical_context.get('symptoms', [])}
        - Related conditions: {medical_context.get('relevant_conditions', [])}
        - Medications: {medical_context.get('medications', [])}
        
        Intent: {intent}
        
        Respond in {language} with appropriate medical guidance.
        """
        
        return prompt
    
    def _get_conversation_memory(self, user_id: str) -> ConversationBufferWindowMemory:
        """Get or create conversation memory for user"""
        if user_id not in self.conversation_memories:
            self.conversation_memories[user_id] = ConversationBufferWindowMemory(
                k=10,  # Remember last 10 exchanges
                return_messages=True
            )
        return self.conversation_memories[user_id]
    
    def _get_user_context(self, user_id: str) -> ConversationContext:
        """Get or create user context"""
        if user_id not in self.user_contexts:
            self.user_contexts[user_id] = ConversationContext(
                user_id=user_id,
                conversation_history=[],
                health_profile={},
                preferences={}
            )
        return self.user_contexts[user_id]
    
    async def _update_user_context(
        self, 
        user_id: str, 
        user_message: str, 
        ai_response: str, 
        intent: str
    ):
        """Update user context with new conversation"""
        context = self._get_user_context(user_id)
        
        # Add to conversation history
        context.conversation_history.append({
            "user_message": user_message,
            "ai_response": ai_response,
            "intent": intent,
            "timestamp": datetime.utcnow().isoformat()
        })
        
        # Keep only last 50 conversations
        if len(context.conversation_history) > 50:
            context.conversation_history = context.conversation_history[-50:]
    
    async def is_admin(self, user_id: str) -> bool:
        """Check if user is admin"""
        try:
            db = await get_db()
            user = await db.query(User).filter(User.id == user_id).first()
            return user and user.role == "admin"
        except Exception:
            return False
    
    async def delete_user_data(self, user_id: str):
        """Delete user data for GDPR compliance"""
        try:
            # Remove from memory
            if user_id in self.conversation_memories:
                del self.conversation_memories[user_id]
            
            if user_id in self.user_contexts:
                del self.user_contexts[user_id]
            
            # Anonymize database records
            db = await get_db()
            user = await db.query(User).filter(User.id == user_id).first()
            if user:
                user.email = "deleted@example.com"
                user.phone_number = None
                user.address = None
                user.full_name = "Deleted User"
                await db.commit()
            
            logger.info("User data deleted", user_id=user_id)
            
        except Exception as e:
            logger.error("Failed to delete user data", error=str(e))
            raise      