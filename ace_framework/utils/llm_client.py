"""LLM client wrapper for Groq API"""
import json
from typing import Dict, Any, Optional
from groq import Groq
import logging

logger = logging.getLogger(__name__)


class LLMClient:
    """Wrapper for Groq API calls"""
    
    def __init__(self, api_key: str, model_name: str = "llama-3.3-70b-versatile"):
        self.client = Groq(api_key=api_key)
        self.model_name = model_name
    
    def generate(
        self,
        prompt: str,
        temperature: float = 0.3,
        max_tokens: int = 1000,
        response_format: str = "json"
    ) -> Optional[Dict[str, Any]]:
        """
        Generate completion from prompt
        
        Args:
            prompt: Input prompt
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            response_format: Expected format ('json' or 'text')
            
        Returns:
            Parsed response or None on error
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            content = response.choices[0].message.content
            
            if response_format == "json":
                return json.loads(content)
            else:
                return {"content": content}
                
        except json.JSONDecodeError as e:
            logger.error(f"JSON decode error: {e}")
            logger.error(f"Raw response: {content}")
            return None
        except Exception as e:
            logger.error(f"LLM generation error: {e}")
            return None
    
    def generate_with_retry(
        self,
        prompt: str,
        max_retries: int = 3,
        **kwargs
    ) -> Optional[Dict[str, Any]]:
        """Generate with automatic retry on failure"""
        for attempt in range(max_retries):
            result = self.generate(prompt, **kwargs)
            if result is not None:
                return result
            logger.warning(f"Retry {attempt + 1}/{max_retries}")
        
        logger.error("All retry attempts failed")
        return None