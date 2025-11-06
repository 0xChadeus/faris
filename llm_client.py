"""LLM client for email analysis using Ollama."""

import json
import logging
from typing import Dict, List, Any, Optional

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
    
    def analyze_email(self, email_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze an email and suggest tags/categories.
        
        Args:
            email_data: Parsed email dictionary with subject, from, body, etc.
            
        Returns:
            Dictionary with suggested tags, category, priority, and reasoning
        """
        prompt = self._build_analysis_prompt(email_data)
        
        try:
            response = self.client.chat(
                model=self.model,
                messages=[
                    {
                        'role': 'system',
                        'content': (
                            "You are an email organization assistant. Analyze emails and suggest "
                            "appropriate tags, categories, and priority levels. Always respond in "
                            "valid JSON format with the following structure:\n"
                            "{\n"
                            '  "tags": ["tag1", "tag2", ...],\n'
                            '  "category": "category_name",\n'
                            '  "priority": "high|medium|low",\n'
                            '  "summary": "brief summary",\n'
                            '  "reasoning": "explanation of tags and categorization"\n'
                            "}"
                        )
                    },
                    {
                        'role': 'user',
                        'content': prompt
                    }
                ],
                format='json',
                options={
                    'temperature': 0.3,  # Lower temperature for more consistent output
                }
            )
            
            content = response['message']['content']
            analysis = json.loads(content)
            
            # Validate response structure
            required_keys = ['tags', 'category', 'priority', 'summary', 'reasoning']
            if not all(key in analysis for key in required_keys):
                logger.warning(f"LLM response missing required keys: {content}")
                return self._get_default_analysis()
            
            logger.info(
                f"Analyzed email: category={analysis['category']}, "
                f"priority={analysis['priority']}, tags={analysis['tags']}"
            )
            return analysis
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {e}")
            return self._get_default_analysis()
        except Exception as e:
            logger.error(f"Error during email analysis: {e}")
            return self._get_default_analysis()
    
    def _build_analysis_prompt(self, email_data: Dict[str, Any]) -> str:
        """Build prompt for email analysis."""
        # Truncate body if too long
        body = email_data.get('body', '')[:1000]
        
        prompt = f"""Analyze the following email and suggest appropriate tags, category, and priority:

Subject: {email_data.get('subject', 'N/A')}
From: {email_data.get('from', 'N/A')}
To: {email_data.get('to', 'N/A')}
Snippet: {email_data.get('snippet', 'N/A')}

Body Preview:
{body}

Please categorize this email and suggest relevant tags. Common categories include:
- Work
- Personal
- Finance
- Shopping
- Social
- Newsletters
- Promotions
- Important
- Action Required

Consider the sender, subject, and content when determining priority (high/medium/low) and tags.
"""
        return prompt
    
    def _get_default_analysis(self) -> Dict[str, Any]:
        """Return default analysis when LLM fails."""
        return {
            'tags': ['unprocessed'],
            'category': 'General',
            'priority': 'medium',
            'summary': 'Unable to analyze',
            'reasoning': 'LLM analysis failed, using default values'
        }
    
    def batch_analyze_emails(
        self,
        emails: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Analyze multiple emails in batch.
        
        Args:
            emails: List of parsed email dictionaries
            
        Returns:
            List of analysis results corresponding to input emails
        """
        results = []
        for i, email in enumerate(emails):
            logger.info(f"Analyzing email {i+1}/{len(emails)}: {email.get('subject', 'N/A')}")
            analysis = self.analyze_email(email)
            results.append(analysis)
        
        return results
    
    def check_availability(self) -> bool:
        """
        Check if Ollama service is available.
        
        Returns:
            True if service is available, False otherwise
        """
        try:
            models = self.client.list()
            logger.info(f"Ollama service available. Models: {[m['name'] for m in models['models']]}")
            
            # Check if the configured model is available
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
    
    def suggest_custom_tags(
        self,
        existing_tags: List[str],
        email_context: str
    ) -> List[str]:
        """
        Suggest new custom tags based on email patterns.
        
        Args:
            existing_tags: Current set of tags in the system
            email_context: Context about recent emails
            
        Returns:
            List of suggested new tags
        """
        prompt = f"""Based on the following email patterns, suggest 3-5 new tags that would be useful for email organization.

Existing tags: {', '.join(existing_tags)}

Recent email patterns:
{email_context}

Suggest new tags that are:
1. Specific and useful
2. Not already in the existing tags
3. Relevant to the email patterns shown

Respond with a JSON array of tag names only, e.g.: ["tag1", "tag2", "tag3"]
"""
        
        try:
            response = self.client.chat(
                model=self.model,
                messages=[
                    {
                        'role': 'system',
                        'content': 'You are a helpful assistant that suggests email organization tags. Always respond with valid JSON arrays.'
                    },
                    {
                        'role': 'user',
                        'content': prompt
                    }
                ],
                format='json'
            )
            
            content = response['message']['content']
            suggestions = json.loads(content)
            
            if isinstance(suggestions, list):
                logger.info(f"Suggested new tags: {suggestions}")
                return suggestions
            else:
                logger.warning(f"Unexpected response format: {content}")
                return []
                
        except Exception as e:
            logger.error(f"Failed to suggest custom tags: {e}")
            return []

