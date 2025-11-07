"""LLM client for generating email drafts using Ollama."""

import json
import logging
from typing import Dict, Any, Optional

import ollama

from config import settings

logger = logging.getLogger(__name__)


class LLMClient:
    """Client for interacting with local LLM via Ollama."""
    
    def __init__(self, host: Optional[str] = None, model: Optional[str] = None):
        """
        Initialize LLM client.
        
        Args:
            host: Ollama server host (defaults to settings)
            model: Model name to use (defaults to settings)
        """
        self.host = host or settings.ollama_host
        self.model = model or settings.ollama_model
        self.client = ollama.Client(host=self.host)
        logger.info(f"Initialized LLM client with model '{self.model}' at {self.host}")
    
    def generate_draft(
        self,
        email_data: Dict[str, Any],
        prompt: str,
        context: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate a draft response for an email using a custom prompt.
        
        Args:
            email_data: Parsed email dictionary with subject, from, body, etc.
            prompt: Custom user prompt for how to respond
            context: Optional additional context for the LLM
            
        Returns:
            Dictionary with draft_body, suggested_subject, and labels
        """
        system_prompt = self._build_system_prompt()
        user_prompt = self._build_user_prompt(email_data, prompt, context)
        
        try:
            response = self.client.chat(
                model=self.model,
                messages=[
                    {'role': 'system', 'content': system_prompt},
                    {'role': 'user', 'content': user_prompt}
                ],
                format='json',
                options={'temperature': 0.7}
            )
            
            content = response['message']['content']
            result = json.loads(content)
            
            # Validate response structure
            if 'draft_body' not in result:
                logger.warning(f"LLM response missing draft_body: {content}")
                return self._get_default_response(email_data)
            
            logger.info(f"Generated draft for email: {email_data.get('subject', 'No subject')}")
            return result
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {e}")
            return self._get_default_response(email_data)
        except Exception as e:
            logger.error(f"Error during draft generation: {e}")
            return self._get_default_response(email_data)
    
    def _build_system_prompt(self) -> str:
        """Build system prompt for draft generation."""
        return """You are an email assistant that generates draft responses.

Always respond in valid JSON format with this structure:
{
  "draft_body": "The email response body in plain text",
  "suggested_subject": "Re: Original Subject",
  "labels": ["label1", "label2"],
  "reasoning": "Brief explanation of the response approach"
}

Guidelines:
- Keep responses professional and concise
- Match the tone of the original email
- Use proper email formatting with greetings and signatures
- Suggest relevant labels for categorization
- Follow the user's prompt instructions carefully
"""
    
    def _build_user_prompt(
        self,
        email_data: Dict[str, Any],
        user_prompt: str,
        context: Optional[str] = None
    ) -> str:
        """Build user prompt with email context."""
        body = email_data.get('body', '')[:2000]  # Limit body length
        
        prompt = f"""Original Email:
Subject: {email_data.get('subject', 'N/A')}
From: {email_data.get('from', 'N/A')}
To: {email_data.get('to', 'N/A')}

Body:
{body}

---

User Instructions: {user_prompt}
"""
        
        if context:
            prompt += f"\n\nAdditional Context: {context}"
        
        prompt += "\n\nGenerate a draft response following the user's instructions."
        return prompt
    
    def _get_default_response(self, email_data: Dict[str, Any]) -> Dict[str, Any]:
        """Return default response when LLM fails."""
        subject = email_data.get('subject', 'No subject')
        return {
            'draft_body': f"[Draft generation failed. Please respond manually.]",
            'suggested_subject': f"Re: {subject}",
            'labels': ['needs-attention'],
            'reasoning': 'LLM generation failed, manual intervention required'
        }
    
    def suggest_labels(
        self,
        email_data: Dict[str, Any],
        custom_rules: Optional[str] = None
    ) -> list[str]:
        """
        Suggest labels for an email based on content.
        
        Args:
            email_data: Parsed email dictionary
            custom_rules: Optional custom rules for label suggestion
            
        Returns:
            List of suggested label names
        """
        rules_text = custom_rules or "Suggest appropriate labels based on email content and sender."
        
        prompt = f"""Email:
Subject: {email_data.get('subject', 'N/A')}
From: {email_data.get('from', 'N/A')}
Body: {email_data.get('body', '')[:1000]}

Rules: {rules_text}

Respond with a JSON array of label names only, e.g.: ["label1", "label2"]
"""
        
        try:
            response = self.client.chat(
                model=self.model,
                messages=[
                    {
                        'role': 'system',
                        'content': 'You suggest email labels. Always respond with valid JSON arrays.'
                    },
                    {'role': 'user', 'content': prompt}
                ],
                format='json'
            )
            
            content = response['message']['content']
            labels = json.loads(content)
            
            if isinstance(labels, list):
                logger.info(f"Suggested labels: {labels}")
                return labels
            else:
                logger.warning(f"Unexpected label response format: {content}")
                return ['unlabeled']
                
        except Exception as e:
            logger.error(f"Failed to suggest labels: {e}")
            return ['unlabeled']
    
    def check_availability(self) -> bool:
        """
        Check if Ollama service is available.
        
        Returns:
            True if service is available, False otherwise
        """
        try:
            models = self.client.list()
            logger.info(f"Ollama service available. Models: {[m['name'] for m in models['models']]}")
            
            model_names = [m['name'] for m in models['models']]
            if not any(self.model in name for name in model_names):
                logger.warning(
                    f"Configured model '{self.model}' not found. "
                    f"Available models: {model_names}"
                )
                return False
            
            return True
        except Exception as e:
            logger.error(f"Ollama service unavailable: {e}")
            return False
