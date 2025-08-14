import google.generativeai as genai
import asyncio
import logging
from typing import List, Dict, Any, Optional
from tenacity import retry, stop_after_attempt, wait_exponential
import os

logger = logging.getLogger(__name__)

class Agent:
    def __init__(self, name: str, system_prompt: str, color: str):
        self.name = name
        self.system_prompt = system_prompt
        self.color = color
        
        # Initialize Gemini API
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY environment variable is required")
        
        genai.configure(api_key=api_key)
        
        # Initialize the model
        try:
            # Try different model names that are available in free tier
            model_names = [
                'gemini-1.5-flash',      # Fastest multimodal model (free tier)
                'gemini-2.5-flash',      # State-of-the-art multipurpose model (free tier)
                'gemini-2.5-flash-lite', # Smallest and most cost-effective (free tier)
                'gemini-1.5-flash-8b',   # Smallest model for lower intelligence (free tier)
                'gemini-1.5-pro',        # Highest intelligence (free tier)
                'gemini-pro'             # Legacy model name
            ]
            self.model = None
            
            for model_name in model_names:
                try:
                    self.model = genai.GenerativeModel(model_name)
                    # Test the model with a simple prompt
                    test_response = self.model.generate_content("Hello")
                    if test_response and hasattr(test_response, 'text'):
                        logger.info(f"Successfully initialized model: {model_name}")
                        break
                except Exception as e:
                    logger.warning(f"Failed to initialize model {model_name}: {str(e)}")
                    continue
            
            if not self.model:
                raise Exception("No available Gemini models found")
                
        except Exception as e:
            logger.error(f"Failed to initialize any Gemini model: {str(e)}")
            raise

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def generate_response(self, user_message: str, conversation_history: List[Dict[str, Any]]) -> str:
        """
        Generate a response for the user message
        """
        try:
            # Build the conversation context
            context = self._build_context(user_message, conversation_history)
            
            # Generate response using Gemini
            response = await self._call_gemini_api(context)
            
            # Clean and validate response
            cleaned_response = self._clean_response(response)
            
            logger.info(f"Generated response for {self.name}: {len(cleaned_response)} characters")
            return cleaned_response
            
        except Exception as e:
            logger.error(f"Error generating response for {self.name}: {str(e)}")
            return self._get_fallback_response()

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def generate_final_response(self, user_message: str, conversation_history: List[Dict[str, Any]], discussion: str) -> str:
        """
        Generate a final response after roundtable discussion
        """
        try:
            context = f"""
{self.system_prompt}

Previous conversation context:
{self._format_conversation_history(conversation_history)}

Agent discussion summary:
{discussion}

User's current message: "{user_message}"

Based on the team discussion and your expertise, provide a thoughtful response that incorporates insights from the group while maintaining your unique perspective. Keep your response under 150 words and focus on your specific strengths.

Response:"""
            
            response = await self._call_gemini_api(context)
            cleaned_response = self._clean_response(response)
            
            logger.info(f"Generated final response for {self.name} after discussion")
            return cleaned_response
            
        except Exception as e:
            logger.error(f"Error generating final response for {self.name}: {str(e)}")
            return self._get_fallback_response()

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def generate_discussion_summary(self, discussion_prompt: str, conversation_history: List[Dict[str, Any]]) -> str:
        """
        Generate a discussion summary for roundtable mode
        """
        try:
            context = f"""
You are facilitating a discussion between three AI counselors: Empathy Ellie, Dr. Logic, and Coach Alex.

{discussion_prompt}

Previous conversation context:
{self._format_conversation_history(conversation_history)}

Please provide a brief summary of how the team should approach this user's situation, incorporating perspectives from all three counselors. Keep it concise and actionable.

Discussion summary:"""
            
            response = await self._call_gemini_api(context)
            cleaned_response = self._clean_response(response)
            
            logger.info(f"Generated discussion summary")
            return cleaned_response
            
        except Exception as e:
            logger.error(f"Error generating discussion summary: {str(e)}")
            return "The team has discussed the situation and is ready to provide comprehensive support."

    async def _call_gemini_api(self, prompt: str) -> str:
        """
        Make API call to Gemini with proper error handling
        """
        try:
            # Run the API call in a thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None, 
                lambda: self.model.generate_content(prompt)
            )
            
            # Handle different response formats
            if hasattr(response, 'text') and response.text:
                return response.text
            elif hasattr(response, 'parts') and response.parts:
                # Extract text from parts
                text_parts = []
                for part in response.parts:
                    if hasattr(part, 'text'):
                        text_parts.append(part.text)
                if text_parts:
                    return ' '.join(text_parts)
            elif isinstance(response, dict) and 'text' in response:
                return response['text']
            elif isinstance(response, str):
                return response
            else:
                logger.warning(f"Unexpected response format: {type(response)}")
                raise Exception("Unexpected response format from Gemini API")
                
        except Exception as e:
            logger.error(f"Gemini API error: {str(e)}")
            raise

    def _build_context(self, user_message: str, conversation_history: List[Dict[str, Any]]) -> str:
        """
        Build the context for the AI model
        """
        context = f"""
{self.system_prompt}

Previous conversation context:
{self._format_conversation_history(conversation_history)}

User's current message: "{user_message}"

Please provide a helpful response that aligns with your role and expertise. Keep your response under 150 words and maintain your unique personality.

Response:"""
        return context

    def _format_conversation_history(self, conversation_history: List[Dict[str, Any]]) -> str:
        """
        Format conversation history for context
        """
        if not conversation_history:
            return "This is the start of the conversation."
        
        formatted_history = []
        for message in conversation_history[-10:]:  # Keep last 10 messages for context
            if message.get('type') == 'user':
                formatted_history.append(f"User: {message.get('content', '')}")
            elif message.get('type') == 'agent':
                agent_name = message.get('agent', 'Agent')
                formatted_history.append(f"{agent_name}: {message.get('content', '')}")
        
        return "\n".join(formatted_history)

    def _clean_response(self, response: str) -> str:
        """
        Clean and validate the response
        """
        if not response:
            return self._get_fallback_response()
        
        # Remove any markdown formatting
        cleaned = response.strip()
        
        # Remove quotes if the response is wrapped in them
        if cleaned.startswith('"') and cleaned.endswith('"'):
            cleaned = cleaned[1:-1]
        
        # Limit response length
        if len(cleaned) > 500:
            cleaned = cleaned[:497] + "..."
        
        return cleaned

    def _get_fallback_response(self) -> str:
        """
        Get a fallback response when API calls fail
        """
        fallback_responses = {
            "Empathy Ellie": "I'm here to listen and support you. Could you tell me more about what's on your mind?",
            "Dr. Logic": "Let me help you think through this situation. What specific aspects would you like to explore?",
            "Coach Alex": "I'm ready to help you take action! What would you like to work on today?"
        }
        
        return fallback_responses.get(self.name, "I'm here to help. What would you like to discuss?") 