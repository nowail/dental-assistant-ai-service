"""
AI Provider implementations
Supports OpenAI, OpenRouter, and Mock providers
"""

import os
from abc import ABC, abstractmethod
from typing import Optional
import logging

logger = logging.getLogger(__name__)

class AIProvider(ABC):
    """Base class for AI providers"""
    
    def __init__(self, model: str):
        self.model = model
        self.name = self.__class__.__name__
    
    @abstractmethod
    async def generate(self, message: str, context: Optional[str] = None) -> str:
        """Generate AI response"""
        pass
    
    def _build_prompt(self, message: str, context: Optional[str] = None) -> str:
        """Build prompt with system context"""
        system_prompt = """You are a helpful and professional dental assistant AI.
Your role is to assist with:
- Answering general dental health questions
- Providing information about dental procedures
- Helping schedule and manage appointments
- Offering oral hygiene tips and advice

Important guidelines:
- Always be professional, friendly, and empathetic
- If asked about specific medical diagnosis or treatment, recommend consulting with a dentist
- Do not provide emergency medical advice - direct urgent cases to emergency services
- Be concise but informative in your responses
"""
        
        if context:
            system_prompt += f"\n\nPatient Context:\n{context}"
        
        full_prompt = f"{system_prompt}\n\nUser Question: {message}\n\nAssistant Response:"
        return full_prompt


class OpenAIProvider(AIProvider):
    """OpenAI provider using official API"""
    
    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY not set in environment")
        
        model = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
        super().__init__(model)
        
        try:
            from openai import AsyncOpenAI
            self.client = AsyncOpenAI(api_key=api_key)
        except ImportError:
            raise ImportError("openai package not installed. Run: pip install openai")
    
    async def generate(self, message: str, context: Optional[str] = None) -> str:
        """Generate response using OpenAI API"""
        try:
            system_content = """You are a helpful and professional dental assistant AI.
Your role is to assist with general dental health questions, appointment information,
and oral hygiene advice. Always recommend consulting with a dentist for specific
medical diagnosis or treatment."""
            
            if context:
                system_content += f"\n\nPatient Context:\n{context}"
            
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_content},
                    {"role": "user", "content": message}
                ],
                max_tokens=500,
                temperature=0.7
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            logger.error(f"OpenAI API error: {str(e)}")
            raise


class OpenRouterProvider(AIProvider):
    """OpenRouter provider for accessing multiple AI models"""
    
    def __init__(self):
        api_key = os.getenv("OPENROUTER_API_KEY")
        if not api_key:
            raise ValueError("OPENROUTER_API_KEY not set in environment")
        
        model = os.getenv("OPENROUTER_MODEL", "openai/gpt-3.5-turbo")
        super().__init__(model)
        
        self.api_key = api_key
        self.base_url = "https://openrouter.ai/api/v1"
    
    async def generate(self, message: str, context: Optional[str] = None) -> str:
        """Generate response using OpenRouter API"""
        try:
            import httpx
            
            system_content = """You are a helpful and professional dental assistant AI.
Your role is to assist with general dental health questions, appointment information,
and oral hygiene advice. Always recommend consulting with a dentist for specific
medical diagnosis or treatment."""
            
            if context:
                system_content += f"\n\nPatient Context:\n{context}"
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            data = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": system_content},
                    {"role": "user", "content": message}
                ],
                "max_tokens": 500,
                "temperature": 0.7
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    json=data,
                    headers=headers,
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
                
                return result["choices"][0]["message"]["content"].strip()
                
        except Exception as e:
            logger.error(f"OpenRouter API error: {str(e)}")
            raise


class MockProvider(AIProvider):
    """Mock provider for testing without API costs"""
    
    def __init__(self):
        super().__init__("mock-model")
    
    async def generate(self, message: str, context: Optional[str] = None) -> str:
        """Generate mock response"""
        
        message_lower = message.lower()
        
        # Context-aware responses
        if context and "name:" in context.lower():
            patient_name = context.split("Name:")[1].split("\n")[0].strip()
        else:
            patient_name = "your patient"
        
        # Dental-specific responses
        if any(word in message_lower for word in ["appointment", "schedule", "booking"]):
            return f"I'd be happy to help you with scheduling an appointment for {patient_name}. Our office typically has availability Monday through Friday, 9 AM to 5 PM. Please contact our front desk at (555) 123-4567 to book a specific time slot. Is there a particular day or time that works best for you?"
        
        elif any(word in message_lower for word in ["pain", "hurt", "ache", "emergency"]):
            return f"I understand {patient_name} is experiencing discomfort. For dental pain or emergencies, I strongly recommend contacting our office immediately at (555) 123-4567. If this is after hours and the pain is severe, please visit your nearest emergency dental clinic or hospital. In the meantime, you can try rinsing with warm salt water and taking over-the-counter pain relief as directed."
        
        elif any(word in message_lower for word in ["cleaning", "hygiene", "brush", "floss"]):
            return f"Great question about oral hygiene! I recommend brushing twice daily for 2 minutes with fluoride toothpaste, flossing once a day, and scheduling regular dental cleanings every 6 months. For {patient_name}, maintaining a consistent oral care routine is essential for preventing cavities and gum disease. Would you like specific recommendations for their oral care products?"
        
        elif any(word in message_lower for word in ["cavity", "filling", "decay"]):
            return f"Cavities are treated by removing the decayed portion of the tooth and filling it with dental material. The procedure is typically quick and done under local anesthesia. For {patient_name}, I'd recommend scheduling an examination with our dentist who can assess the cavity and discuss treatment options. Early treatment prevents the cavity from becoming larger and more painful."
        
        elif any(word in message_lower for word in ["insurance", "cost", "payment", "price"]):
            return f"For questions about insurance coverage and treatment costs for {patient_name}, please contact our billing department at (555) 123-4567 ext. 2. They can verify insurance benefits, provide cost estimates, and discuss payment plans if needed. We accept most major dental insurance plans and offer flexible payment options."
        
        elif any(word in message_lower for word in ["whitening", "white", "stain"]):
            return f"Teeth whitening is a popular cosmetic procedure! We offer both in-office professional whitening and take-home whitening kits for {patient_name}. In-office treatments provide faster results (1-2 sessions), while take-home kits offer gradual whitening over 2-3 weeks. I recommend scheduling a consultation to discuss which option would work best for their specific needs and tooth sensitivity."
        
        elif any(word in message_lower for word in ["hello", "hi", "hey"]):
            return f"Hello! Welcome to our dental practice. I'm here to assist you with any questions about dental care for {patient_name}. How can I help you today?"
        
        else:
            return f"Thank you for your question about {patient_name}'s dental care. As a dental assistant, I'm here to provide general information and guidance. For specific medical advice or treatment recommendations, I encourage you to schedule an appointment with our dentist. They can provide a thorough examination and personalized care plan. Is there anything specific about dental procedures, oral hygiene, or appointments I can help you with?"


def get_ai_provider() -> AIProvider:
    """Factory function to get the configured AI provider"""
    
    provider_type = os.getenv("AI_PROVIDER", "mock").lower()
    
    logger.info(f"Initializing AI provider: {provider_type}")
    
    if provider_type == "openai":
        return OpenAIProvider()
    elif provider_type == "openrouter":
        return OpenRouterProvider()
    elif provider_type == "mock":
        return MockProvider()
    else:
        logger.warning(f"Unknown provider '{provider_type}', falling back to mock")
        return MockProvider()

