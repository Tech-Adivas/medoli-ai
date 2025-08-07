"""
AI Services for Pasaar Marketplace
Vision AI, Voice AI, and GPT Assistant
"""

import asyncio
import logging
import base64
import io
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime

import openai
from PIL import Image
import numpy as np
import cv2
from google.cloud import vision
import azure.cognitiveservices.speech as speechsdk
from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification

from app.core.config import settings
from app.models.product import ProductCategory, Condition, ProductAIData, ProductVoiceData

logger = logging.getLogger(__name__)

# Global AI clients
openai_client: Optional[openai.AsyncOpenAI] = None
vision_client: Optional[vision.ImageAnnotatorClient] = None
speech_config: Optional[speechsdk.SpeechConfig] = None
speech_synthesizer: Optional[speechsdk.SpeechSynthesizer] = None

# NLP models
sentiment_analyzer: Optional[pipeline] = None
language_detector: Optional[pipeline] = None
text_classifier: Optional[pipeline] = None


async def init_ai_services():
    """Initialize all AI services"""
    global openai_client, vision_client, speech_config, speech_synthesizer
    global sentiment_analyzer, language_detector, text_classifier
    
    try:
        # Initialize OpenAI
        if settings.OPENAI_API_KEY:
            openai_client = openai.AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
            logger.info("✅ OpenAI client initialized")
        
        # Initialize Google Vision AI
        if settings.GOOGLE_VISION_API_KEY:
            vision_client = vision.ImageAnnotatorClient()
            logger.info("✅ Google Vision AI client initialized")
        
        # Initialize Azure Speech Services
        if settings.AZURE_SPEECH_KEY and settings.AZURE_SPEECH_REGION:
            speech_config = speechsdk.SpeechConfig(
                subscription=settings.AZURE_SPEECH_KEY,
                region=settings.AZURE_SPEECH_REGION
            )
            speech_synthesizer = speechsdk.SpeechSynthesizer(speech_config=speech_config)
            logger.info("✅ Azure Speech Services initialized")
        
        # Initialize NLP models
        await init_nlp_models()
        
        logger.info("✅ All AI services initialized successfully")
        
    except Exception as e:
        logger.error(f"❌ Failed to initialize AI services: {e}")
        raise


async def init_nlp_models():
    """Initialize NLP models"""
    global sentiment_analyzer, language_detector, text_classifier
    
    try:
        # Sentiment analysis for reviews and feedback
        sentiment_analyzer = pipeline("sentiment-analysis", model="cardiffnlp/twitter-roberta-base-sentiment-latest")
        
        # Language detection for multi-language support
        language_detector = pipeline("text-classification", model="papluca/xlm-roberta-base-language-detection")
        
        # Text classification for product categorization
        text_classifier = pipeline("text-classification", model="facebook/bart-large-mnli")
        
        logger.info("✅ NLP models loaded successfully")
        
    except Exception as e:
        logger.error(f"❌ Failed to load NLP models: {e}")


class VisionAIService:
    """Vision AI service for image analysis"""
    
    @staticmethod
    async def analyze_product_image(image_data: str) -> Dict[str, Any]:
        """Analyze product image and extract information"""
        try:
            # Decode base64 image
            image_bytes = base64.b64decode(image_data)
            image = Image.open(io.BytesIO(image_bytes))
            
            # Convert to OpenCV format
            cv_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
            
            # Analyze with Google Vision AI
            if vision_client:
                vision_results = await VisionAIService._analyze_with_google_vision(image_bytes)
            else:
                vision_results = await VisionAIService._analyze_with_opencv(cv_image)
            
            # Extract product information
            product_info = await VisionAIService._extract_product_info(vision_results, cv_image)
            
            return product_info
            
        except Exception as e:
            logger.error(f"❌ Vision AI analysis failed: {e}")
            return {}
    
    @staticmethod
    async def _analyze_with_google_vision(image_bytes: bytes) -> Dict[str, Any]:
        """Analyze image with Google Vision AI"""
        try:
            image = vision.Image(content=image_bytes)
            
            # Perform multiple analyses
            response = vision_client.annotate_image({
                'image': image,
                'features': [
                    {'type_': vision.Feature.Type.LABEL_DETECTION},
                    {'type_': vision.Feature.Type.TEXT_DETECTION},
                    {'type_': vision.Feature.Type.OBJECT_LOCALIZATION},
                    {'type_': vision.Feature.Type.IMAGE_PROPERTIES},
                    {'type_': vision.Feature.Type.SAFE_SEARCH_DETECTION},
                ]
            })
            
            return {
                'labels': [label.description for label in response.label_annotations],
                'text': [text.description for text in response.text_annotations],
                'objects': [obj.name for obj in response.localized_object_annotations],
                'colors': response.image_properties_annotation.dominant_colors.colors,
                'safe_search': response.safe_search_annotation
            }
            
        except Exception as e:
            logger.error(f"❌ Google Vision AI analysis failed: {e}")
            return {}
    
    @staticmethod
    async def _analyze_with_opencv(cv_image) -> Dict[str, Any]:
        """Analyze image with OpenCV (fallback)"""
        try:
            # Basic image analysis
            gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
            
            # Edge detection
            edges = cv2.Canny(gray, 50, 150)
            
            # Color analysis
            hsv = cv2.cvtColor(cv_image, cv2.COLOR_BGR2HSV)
            color_hist = cv2.calcHist([hsv], [0, 1], None, [180, 256], [0, 180, 0, 256])
            
            return {
                'edges': edges,
                'color_histogram': color_hist,
                'image_size': cv_image.shape
            }
            
        except Exception as e:
            logger.error(f"❌ OpenCV analysis failed: {e}")
            return {}
    
    @staticmethod
    async def _extract_product_info(vision_results: Dict[str, Any], cv_image) -> Dict[str, Any]:
        """Extract product information from vision analysis"""
        try:
            # Use GPT to interpret vision results
            if openai_client:
                prompt = f"""
                Analyze this product image and provide:
                1. Product title (suggest a catchy title)
                2. Product category (electronics, fashion, home_garden, vehicles, books_media, sports_leisure, beauty_health, toys_games, pets, services, food_beverages, agriculture, crafts_handmade, other)
                3. Product condition (new, like_new, excellent, good, fair, poor)
                4. Estimated price range in INR
                5. Key features and specifications
                6. Quality score (0-100)
                
                Vision analysis results: {vision_results}
                
                Provide response in JSON format.
                """
                
                response = await openai_client.chat.completions.create(
                    model=settings.AI_MODEL_NAME,
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=500,
                    temperature=0.3
                )
                
                # Parse GPT response
                content = response.choices[0].message.content
                # Extract JSON from response
                import json
                import re
                
                json_match = re.search(r'\{.*\}', content, re.DOTALL)
                if json_match:
                    return json.loads(json_match.group())
            
            # Fallback to basic analysis
            return {
                'title': 'Product',
                'category': 'other',
                'condition': 'good',
                'price_range': {'min': 100, 'max': 1000},
                'features': [],
                'quality_score': 70
            }
            
        except Exception as e:
            logger.error(f"❌ Product info extraction failed: {e}")
            return {}


class VoiceAIService:
    """Voice AI service for speech processing"""
    
    @staticmethod
    async def speech_to_text(audio_data: bytes, language: str = "en-IN") -> Dict[str, Any]:
        """Convert speech to text"""
        try:
            if speech_config:
                # Use Azure Speech Services
                return await VoiceAIService._azure_speech_to_text(audio_data, language)
            else:
                # Fallback to local processing
                return await VoiceAIService._local_speech_to_text(audio_data, language)
                
        except Exception as e:
            logger.error(f"❌ Speech-to-text failed: {e}")
            return {"text": "", "confidence": 0.0, "language": language}
    
    @staticmethod
    async def text_to_speech(text: str, language: str = "en-IN", voice: str = "en-IN-NeerjaNeural") -> bytes:
        """Convert text to speech"""
        try:
            if speech_synthesizer:
                # Use Azure Speech Services
                return await VoiceAIService._azure_text_to_speech(text, language, voice)
            else:
                # Fallback to local TTS
                return await VoiceAIService._local_text_to_speech(text, language)
                
        except Exception as e:
            logger.error(f"❌ Text-to-speech failed: {e}")
            return b""
    
    @staticmethod
    async def _azure_speech_to_text(audio_data: bytes, language: str) -> Dict[str, Any]:
        """Azure Speech-to-Text"""
        try:
            # Configure speech recognition
            speech_recognizer = speechsdk.SpeechRecognizer(
                speech_config=speech_config,
                audio_config=speechsdk.AudioConfig(stream=speechsdk.AudioDataStream(audio_data))
            )
            
            # Recognize speech
            result = speech_recognizer.recognize_once()
            
            if result.reason == speechsdk.ResultReason.RecognizedSpeech:
                return {
                    "text": result.text,
                    "confidence": result.properties.get(speechsdk.PropertyId.SpeechServiceResponse_JsonResult),
                    "language": language
                }
            else:
                return {"text": "", "confidence": 0.0, "language": language}
                
        except Exception as e:
            logger.error(f"❌ Azure Speech-to-Text failed: {e}")
            return {"text": "", "confidence": 0.0, "language": language}
    
    @staticmethod
    async def _azure_text_to_speech(text: str, language: str, voice: str) -> bytes:
        """Azure Text-to-Speech"""
        try:
            # Configure speech synthesis
            speech_config.speech_synthesis_voice_name = voice
            
            # Synthesize speech
            result = speech_synthesizer.speak_text_async(text).get()
            
            if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
                return result.audio_data
            else:
                return b""
                
        except Exception as e:
            logger.error(f"❌ Azure Text-to-Speech failed: {e}")
            return b""
    
    @staticmethod
    async def _local_speech_to_text(audio_data: bytes, language: str) -> Dict[str, Any]:
        """Local Speech-to-Text (fallback)"""
        # Implement local STT using librosa or other libraries
        return {"text": "", "confidence": 0.0, "language": language}
    
    @staticmethod
    async def _local_text_to_speech(text: str, language: str) -> bytes:
        """Local Text-to-Speech (fallback)"""
        # Implement local TTS using gTTS or other libraries
        return b""
    
    @staticmethod
    async def detect_language(audio_data: bytes) -> str:
        """Detect language from audio"""
        try:
            # Use Azure Speech Services for language detection
            if speech_config:
                speech_recognizer = speechsdk.SpeechRecognizer(
                    speech_config=speech_config,
                    audio_config=speechsdk.AudioConfig(stream=speechsdk.AudioDataStream(audio_data))
                )
                
                # Auto-detect language
                result = speech_recognizer.recognize_once()
                
                if result.reason == speechsdk.ResultReason.RecognizedSpeech:
                    # Extract language from result
                    return result.properties.get(speechsdk.PropertyId.SpeechServiceConnection_EndSilenceTimeoutMs, "en-IN")
            
            return "en-IN"
            
        except Exception as e:
            logger.error(f"❌ Language detection failed: {e}")
            return "en-IN"


class GPTAssistantService:
    """GPT Assistant for marketplace guidance"""
    
    @staticmethod
    async def get_price_suggestion(product_info: Dict[str, Any], market_data: Dict[str, Any]) -> Dict[str, Any]:
        """Get AI-powered price suggestion"""
        try:
            if not openai_client:
                return {"suggested_price": 0, "confidence": 0.0}
            
            prompt = f"""
            Analyze this product and suggest a fair price in INR:
            
            Product Info: {product_info}
            Market Data: {market_data}
            
            Consider:
            - Product condition and age
            - Market demand and supply
            - Similar product prices
            - Seasonal factors
            - Location-based pricing
            
            Provide response in JSON format with:
            - suggested_price: float
            - confidence: float (0-1)
            - reasoning: string
            - price_range: {{min: float, max: float}}
            """
            
            response = await openai_client.chat.completions.create(
                model=settings.AI_MODEL_NAME,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=300,
                temperature=0.3
            )
            
            content = response.choices[0].message.content
            import json
            import re
            
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            
            return {"suggested_price": 0, "confidence": 0.0}
            
        except Exception as e:
            logger.error(f"❌ Price suggestion failed: {e}")
            return {"suggested_price": 0, "confidence": 0.0}
    
    @staticmethod
    async def get_negotiation_help(product_info: Dict[str, Any], buyer_message: str) -> Dict[str, Any]:
        """Get AI-powered negotiation assistance"""
        try:
            if not openai_client:
                return {"suggestion": "", "confidence": 0.0}
            
            prompt = f"""
            Help with negotiation for this product:
            
            Product: {product_info}
            Buyer Message: {buyer_message}
            
            Provide negotiation advice in JSON format with:
            - suggestion: string (response suggestion)
            - confidence: float (0-1)
            - reasoning: string
            - counter_offer: float (if applicable)
            """
            
            response = await openai_client.chat.completions.create(
                model=settings.AI_MODEL_NAME,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=200,
                temperature=0.7
            )
            
            content = response.choices[0].message.content
            import json
            import re
            
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            
            return {"suggestion": "", "confidence": 0.0}
            
        except Exception as e:
            logger.error(f"❌ Negotiation help failed: {e}")
            return {"suggestion": "", "confidence": 0.0}
    
    @staticmethod
    async def get_product_description_suggestion(product_info: Dict[str, Any]) -> str:
        """Get AI-powered product description suggestion"""
        try:
            if not openai_client:
                return ""
            
            prompt = f"""
            Create an engaging product description for:
            {product_info}
            
            Make it:
            - Compelling and detailed
            - Highlight key features
            - Include relevant specifications
            - Use appropriate language for Indian market
            - Keep it under 200 words
            """
            
            response = await openai_client.chat.completions.create(
                model=settings.AI_MODEL_NAME,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=200,
                temperature=0.8
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            logger.error(f"❌ Description suggestion failed: {e}")
            return ""
    
    @staticmethod
    async def analyze_sentiment(text: str) -> Dict[str, Any]:
        """Analyze sentiment of text"""
        try:
            if sentiment_analyzer:
                result = sentiment_analyzer(text)
                return {
                    "sentiment": result[0]["label"],
                    "confidence": result[0]["score"],
                    "text": text
                }
            else:
                return {"sentiment": "neutral", "confidence": 0.5, "text": text}
                
        except Exception as e:
            logger.error(f"❌ Sentiment analysis failed: {e}")
            return {"sentiment": "neutral", "confidence": 0.5, "text": text}


class AIServiceManager:
    """Main AI service manager"""
    
    @staticmethod
    async def process_product_image(image_data: str) -> ProductAIData:
        """Process product image and extract AI data"""
        try:
            # Analyze image
            vision_results = await VisionAIService.analyze_product_image(image_data)
            
            # Create AI data object
            ai_data = ProductAIData(
                product_id="",  # Will be set by caller
                ai_title=vision_results.get("title", ""),
                ai_description=vision_results.get("description", ""),
                ai_category=vision_results.get("category", "other"),
                ai_price_suggestion=vision_results.get("price_range", {}).get("suggested", 0),
                ai_quality_score=vision_results.get("quality_score", 70),
                ai_tags=vision_results.get("features", []),
                confidence_scores={
                    "title": 0.8,
                    "category": 0.7,
                    "price": 0.6,
                    "quality": 0.75
                },
                processed_at=datetime.utcnow()
            )
            
            return ai_data
            
        except Exception as e:
            logger.error(f"❌ Product image processing failed: {e}")
            return ProductAIData(
                product_id="",
                ai_title="",
                ai_description="",
                ai_category="other",
                ai_price_suggestion=0,
                ai_quality_score=50,
                ai_tags=[],
                confidence_scores={},
                processed_at=datetime.utcnow()
            )
    
    @staticmethod
    async def process_voice_data(audio_data: bytes, language: str = "en-IN") -> ProductVoiceData:
        """Process voice data and extract text"""
        try:
            # Convert speech to text
            stt_result = await VoiceAIService.speech_to_text(audio_data, language)
            
            # Create voice data object
            voice_data = ProductVoiceData(
                product_id="",  # Will be set by caller
                voice_title=stt_result.get("text", ""),
                voice_description=stt_result.get("text", ""),
                voice_language=stt_result.get("language", language),
                voice_quality_score=stt_result.get("confidence", 0.0),
                transcription_confidence=stt_result.get("confidence", 0.0),
                processed_at=datetime.utcnow()
            )
            
            return voice_data
            
        except Exception as e:
            logger.error(f"❌ Voice data processing failed: {e}")
            return ProductVoiceData(
                product_id="",
                voice_title="",
                voice_description="",
                voice_language=language,
                voice_quality_score=0.0,
                transcription_confidence=0.0,
                processed_at=datetime.utcnow()
            )
    
    @staticmethod
    async def get_ai_assistance(user_query: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Get AI assistance for user queries"""
        try:
            if not openai_client:
                return {"response": "AI service not available", "confidence": 0.0}
            
            prompt = f"""
            You are Pasaar AI Assistant, helping users with marketplace queries.
            
            User Query: {user_query}
            Context: {context}
            
            Provide helpful, accurate, and friendly assistance.
            Focus on marketplace-related topics like buying, selling, pricing, safety, etc.
            """
            
            response = await openai_client.chat.completions.create(
                model=settings.AI_MODEL_NAME,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=300,
                temperature=0.7
            )
            
            return {
                "response": response.choices[0].message.content,
                "confidence": 0.9,
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"❌ AI assistance failed: {e}")
            return {"response": "Sorry, I'm having trouble right now.", "confidence": 0.0}