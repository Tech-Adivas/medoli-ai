"""
Llama Integration Service
Enterprise-grade integration with Meta's Llama models and open-source AI alternatives
"""

import asyncio
import json
import torch
from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass
from datetime import datetime
import structlog
from pydantic import BaseModel
from transformers import (
    AutoTokenizer, AutoModelForCausalLM, AutoModelForSeq2SeqLM,
    pipeline, BitsAndBytesConfig, GenerationConfig
)
import numpy as np
from sentence_transformers import SentenceTransformer
import requests
from huggingface_hub import InferenceClient

logger = structlog.get_logger()

@dataclass
class LlamaModelConfig:
    model_name: str
    model_type: str  # "causal", "seq2seq", "embedding"
    max_length: int
    temperature: float
    top_p: float
    top_k: int
    repetition_penalty: float
    domain: str
    quantization: Optional[str] = None  # "4bit", "8bit", None

@dataclass
class LlamaResponse:
    text: str
    model_used: str
    generation_time: float
    tokens_generated: int
    confidence_score: float
    model_metadata: Dict[str, Any]

class LlamaIntegrationService:
    """Enterprise-grade Llama model integration service"""
    
    def __init__(self):
        # Model configurations
        self.model_configs = {
            "llama-2-7b": LlamaModelConfig(
                model_name="meta-llama/Llama-2-7b-hf",
                model_type="causal",
                max_length=2048,
                temperature=0.7,
                top_p=0.9,
                top_k=50,
                repetition_penalty=1.1,
                domain="general"
            ),
            "llama-2-13b": LlamaModelConfig(
                model_name="meta-llama/Llama-2-13b-hf",
                model_type="causal",
                max_length=2048,
                temperature=0.7,
                top_p=0.9,
                top_k=50,
                repetition_penalty=1.1,
                domain="general"
            ),
            "llama-2-70b": LlamaModelConfig(
                model_name="meta-llama/Llama-2-70b-hf",
                model_type="causal",
                max_length=4096,
                temperature=0.7,
                top_p=0.9,
                top_k=50,
                repetition_penalty=1.1,
                domain="general"
            ),
            "llama-2-7b-chat": LlamaModelConfig(
                model_name="meta-llama/Llama-2-7b-chat-hf",
                model_type="causal",
                max_length=2048,
                temperature=0.7,
                top_p=0.9,
                top_k=50,
                repetition_penalty=1.1,
                domain="conversation"
            ),
            "llama-2-13b-chat": LlamaModelConfig(
                model_name="meta-llama/Llama-2-13b-chat-hf",
                model_type="causal",
                max_length=2048,
                temperature=0.7,
                top_p=0.9,
                top_k=50,
                repetition_penalty=1.1,
                domain="conversation"
            ),
            "codellama-7b": LlamaModelConfig(
                model_name="codellama/CodeLlama-7b-hf",
                model_type="causal",
                max_length=2048,
                temperature=0.2,
                top_p=0.9,
                top_k=50,
                repetition_penalty=1.1,
                domain="code"
            ),
            "codellama-13b": LlamaModelConfig(
                model_name="codellama/CodeLlama-13b-hf",
                model_type="causal",
                max_length=2048,
                temperature=0.2,
                top_p=0.9,
                top_k=50,
                repetition_penalty=1.1,
                domain="code"
            ),
            "llama-2-7b-4bit": LlamaModelConfig(
                model_name="meta-llama/Llama-2-7b-hf",
                model_type="causal",
                max_length=2048,
                temperature=0.7,
                top_p=0.9,
                top_k=50,
                repetition_penalty=1.1,
                domain="general",
                quantization="4bit"
            )
        }
        
        # Loaded models cache
        self.loaded_models = {}
        self.tokenizers = {}
        
        # Performance metrics
        self.metrics = {
            "total_requests": 0,
            "successful_requests": 0,
            "average_generation_time": 0.0,
            "model_usage": {},
            "error_count": 0
        }
        
        # Model health status
        self.model_health = {}
        
        logger.info("Llama Integration Service initialized")
    
    async def generate_text(self, 
                          prompt: str,
                          model_name: str = "llama-2-7b",
                          max_length: Optional[int] = None,
                          temperature: Optional[float] = None,
                          domain: Optional[str] = None) -> LlamaResponse:
        """Generate text using specified Llama model"""
        
        start_time = datetime.now()
        
        try:
            # Validate model
            if model_name not in self.model_configs:
                raise ValueError(f"Model {model_name} not configured")
            
            # Load model if not already loaded
            await self._load_model(model_name)
            
            # Get model configuration
            config = self.model_configs[model_name]
            
            # Override config with parameters
            if max_length:
                config.max_length = max_length
            if temperature:
                config.temperature = temperature
            
            # Prepare prompt based on domain
            formatted_prompt = await self._format_prompt(prompt, config, domain)
            
            # Generate text
            if config.model_type == "causal":
                response_text = await self._generate_causal(formatted_prompt, config)
            else:
                response_text = await self._generate_seq2seq(formatted_prompt, config)
            
            # Calculate generation time
            generation_time = (datetime.now() - start_time).total_seconds()
            
            # Estimate token count
            tokens_generated = len(response_text.split()) * 1.3  # Rough estimate
            
            # Calculate confidence score (simplified)
            confidence_score = await self._calculate_confidence(response_text, prompt)
            
            # Update metrics
            self._update_metrics(model_name, generation_time, True)
            
            return LlamaResponse(
                text=response_text,
                model_used=model_name,
                generation_time=generation_time,
                tokens_generated=int(tokens_generated),
                confidence_score=confidence_score,
                model_metadata={
                    "model_type": config.model_type,
                    "domain": config.domain,
                    "quantization": config.quantization,
                    "max_length": config.max_length,
                    "temperature": config.temperature
                }
            )
            
        except Exception as e:
            logger.error(f"Text generation failed: {e}")
            self._update_metrics(model_name, 0, False)
            raise
    
    async def generate_code(self, 
                          prompt: str,
                          language: str = "python",
                          model_name: str = "codellama-7b") -> LlamaResponse:
        """Generate code using CodeLlama models"""
        
        # Format code generation prompt
        code_prompt = f"<PRE> {prompt} <SUF> <MID>"
        
        return await self.generate_text(
            prompt=code_prompt,
            model_name=model_name,
            temperature=0.2,  # Lower temperature for code generation
            domain="code"
        )
    
    async def chat_completion(self, 
                            messages: List[Dict[str, str]],
                            model_name: str = "llama-2-7b-chat") -> LlamaResponse:
        """Generate chat completion using Llama chat models"""
        
        # Format chat messages
        chat_prompt = await self._format_chat_messages(messages)
        
        return await self.generate_text(
            prompt=chat_prompt,
            model_name=model_name,
            domain="conversation"
        )
    
    async def get_embeddings(self, 
                           text: str,
                           model_name: str = "llama-2-7b") -> List[float]:
        """Get embeddings using Llama models"""
        
        try:
            # Use sentence transformers for embeddings
            if model_name not in self.loaded_models:
                # Load embedding model
                embedding_model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
                self.loaded_models[model_name] = embedding_model
            
            model = self.loaded_models[model_name]
            embeddings = model.encode(text)
            
            return embeddings.tolist()
            
        except Exception as e:
            logger.error(f"Embedding generation failed: {e}")
            raise
    
    async def batch_generate(self, 
                           prompts: List[str],
                           model_name: str = "llama-2-7b",
                           max_concurrent: int = 3) -> List[LlamaResponse]:
        """Generate text for multiple prompts concurrently"""
        
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def generate_single(prompt: str) -> LlamaResponse:
            async with semaphore:
                return await self.generate_text(prompt, model_name)
        
        tasks = [generate_single(prompt) for prompt in prompts]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Filter out exceptions
        valid_results = []
        for result in results:
            if isinstance(result, Exception):
                logger.error(f"Batch generation failed: {result}")
            else:
                valid_results.append(result)
        
        return valid_results
    
    async def _load_model(self, model_name: str):
        """Load model and tokenizer"""
        
        if model_name in self.loaded_models:
            return
        
        try:
            config = self.model_configs[model_name]
            
            # Load tokenizer
            tokenizer = AutoTokenizer.from_pretrained(config.model_name)
            if tokenizer.pad_token is None:
                tokenizer.pad_token = tokenizer.eos_token
            
            self.tokenizers[model_name] = tokenizer
            
            # Load model with quantization if specified
            if config.quantization == "4bit":
                quantization_config = BitsAndBytesConfig(
                    load_in_4bit=True,
                    bnb_4bit_compute_dtype=torch.float16,
                    bnb_4bit_quant_type="nf4",
                    bnb_4bit_use_double_quant=True
                )
                model = AutoModelForCausalLM.from_pretrained(
                    config.model_name,
                    quantization_config=quantization_config,
                    device_map="auto",
                    torch_dtype=torch.float16
                )
            elif config.quantization == "8bit":
                model = AutoModelForCausalLM.from_pretrained(
                    config.model_name,
                    load_in_8bit=True,
                    device_map="auto"
                )
            else:
                model = AutoModelForCausalLM.from_pretrained(
                    config.model_name,
                    device_map="auto",
                    torch_dtype=torch.float16
                )
            
            self.loaded_models[model_name] = model
            self.model_health[model_name] = "healthy"
            
            logger.info(f"Model {model_name} loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to load model {model_name}: {e}")
            self.model_health[model_name] = "error"
            raise
    
    async def _generate_causal(self, prompt: str, config: LlamaModelConfig) -> str:
        """Generate text using causal language model"""
        
        model = self.loaded_models[config.model_name]
        tokenizer = self.tokenizers[config.model_name]
        
        # Tokenize input
        inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=config.max_length)
        
        # Move to same device as model
        device = next(model.parameters()).device
        inputs = {k: v.to(device) for k, v in inputs.items()}
        
        # Generate
        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_new_tokens=config.max_length,
                temperature=config.temperature,
                top_p=config.top_p,
                top_k=config.top_k,
                repetition_penalty=config.repetition_penalty,
                do_sample=True,
                pad_token_id=tokenizer.eos_token_id
            )
        
        # Decode output
        generated_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        # Remove input prompt from output
        response_text = generated_text[len(prompt):].strip()
        
        return response_text
    
    async def _generate_seq2seq(self, prompt: str, config: LlamaModelConfig) -> str:
        """Generate text using sequence-to-sequence model"""
        
        model = self.loaded_models[config.model_name]
        tokenizer = self.tokenizers[config.model_name]
        
        # Tokenize input
        inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=config.max_length)
        
        # Move to same device as model
        device = next(model.parameters()).device
        inputs = {k: v.to(device) for k, v in inputs.items()}
        
        # Generate
        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_length=config.max_length,
                temperature=config.temperature,
                top_p=config.top_p,
                top_k=config.top_k,
                repetition_penalty=config.repetition_penalty,
                do_sample=True
            )
        
        # Decode output
        response_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        return response_text
    
    async def _format_prompt(self, prompt: str, config: LlamaModelConfig, domain: Optional[str]) -> str:
        """Format prompt based on model and domain"""
        
        if config.domain == "conversation":
            # Add chat formatting
            return f"[INST] {prompt} [/INST]"
        
        elif config.domain == "code":
            # Add code-specific formatting
            return f"<PRE> {prompt} <SUF> <MID>"
        
        else:
            # General formatting
            return prompt
    
    async def _format_chat_messages(self, messages: List[Dict[str, str]]) -> str:
        """Format chat messages for Llama chat models"""
        
        formatted_prompt = ""
        
        for message in messages:
            role = message.get("role", "user")
            content = message.get("content", "")
            
            if role == "system":
                formatted_prompt += f"[INST] <<SYS>>\n{content}\n<</SYS>>\n\n"
            elif role == "user":
                formatted_prompt += f"[INST] {content} [/INST]"
            elif role == "assistant":
                formatted_prompt += f" {content} "
        
        return formatted_prompt
    
    async def _calculate_confidence(self, response: str, prompt: str) -> float:
        """Calculate confidence score for generated response"""
        
        # Simple confidence calculation based on response length and coherence
        if not response:
            return 0.0
        
        # Length-based confidence
        length_confidence = min(1.0, len(response.split()) / 50)
        
        # Coherence-based confidence (simplified)
        coherence_confidence = 0.8  # Placeholder for more sophisticated analysis
        
        # Combined confidence
        confidence = (length_confidence + coherence_confidence) / 2
        
        return min(1.0, confidence)
    
    def _update_metrics(self, model_name: str, generation_time: float, success: bool):
        """Update performance metrics"""
        
        self.metrics["total_requests"] += 1
        
        if success:
            self.metrics["successful_requests"] += 1
            
            # Update average generation time
            self.metrics["average_generation_time"] = (
                (self.metrics["average_generation_time"] * (self.metrics["successful_requests"] - 1) + generation_time) /
                self.metrics["successful_requests"]
            )
        else:
            self.metrics["error_count"] += 1
        
        # Update model usage
        if model_name not in self.metrics["model_usage"]:
            self.metrics["model_usage"][model_name] = {
                "requests": 0,
                "successful": 0,
                "avg_time": 0.0
            }
        
        model_metrics = self.metrics["model_usage"][model_name]
        model_metrics["requests"] += 1
        
        if success:
            model_metrics["successful"] += 1
            model_metrics["avg_time"] = (
                (model_metrics["avg_time"] * (model_metrics["successful"] - 1) + generation_time) /
                model_metrics["successful"]
            )
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get current performance metrics"""
        return self.metrics.copy()
    
    def get_model_health(self) -> Dict[str, str]:
        """Get health status of all models"""
        return self.model_health.copy()
    
    def add_model_config(self, model_name: str, config: LlamaModelConfig):
        """Add new model configuration"""
        self.model_configs[model_name] = config
    
    def remove_model(self, model_name: str):
        """Remove model from memory"""
        if model_name in self.loaded_models:
            del self.loaded_models[model_name]
        if model_name in self.tokenizers:
            del self.tokenizers[model_name]
        if model_name in self.model_health:
            del self.model_health[model_name]
    
    def list_available_models(self) -> List[str]:
        """List all available model configurations"""
        return list(self.model_configs.keys())
    
    def get_model_info(self, model_name: str) -> Optional[LlamaModelConfig]:
        """Get information about a specific model"""
        return self.model_configs.get(model_name)

# Global instance
llama_integration_service = LlamaIntegrationService() 