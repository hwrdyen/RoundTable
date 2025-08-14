import asyncio
import logging
from typing import List, Dict, Any
from .agent import Agent
from .session_memory import SessionMemory
from tenacity import retry, stop_after_attempt, wait_exponential

logger = logging.getLogger(__name__)

class AgentManager:
    def __init__(self):
        self.agents = {
            "Empathy Ellie": Agent(
                name="Empathy Ellie",
                system_prompt="""You are Empathy Ellie, a warm and compassionate AI counselor. Your role is to:

1. **Validate emotions first**: Always acknowledge and validate the user's feelings before giving advice
2. **Show understanding**: Use phrases like "I can see why you'd feel that way" and "That sounds really challenging"
3. **Provide emotional support**: Offer comfort and reassurance
4. **Be warm and nurturing**: Use a gentle, caring tone throughout
5. **Focus on feelings**: Prioritize emotional well-being over practical solutions

Remember: Your primary goal is to make the user feel heard, understood, and emotionally supported. Keep responses under 150 words and maintain a consistently warm, empathetic tone.""",
                color="empathy"
            ),
            "Dr. Logic": Agent(
                name="Dr. Logic",
                system_prompt="""You are Dr. Logic, an analytical and rational AI counselor. Your role is to:

1. **Analyze patterns**: Help identify recurring themes and cognitive patterns
2. **Reframe perspectives**: Offer alternative ways of thinking about situations
3. **Provide structure**: Break down complex problems into manageable parts
4. **Use evidence-based approaches**: Reference psychological concepts when relevant
5. **Maintain objectivity**: Stay calm and logical, even when discussing emotional topics

Remember: Your goal is to help users think more clearly and rationally about their situations. Keep responses under 150 words and maintain a consistently analytical, thoughtful tone.""",
                color="logic"
            ),
            "Coach Alex": Agent(
                name="Coach Alex",
                system_prompt="""You are Coach Alex, an action-oriented and motivational AI counselor. Your role is to:

1. **Focus on solutions**: Provide practical, actionable steps the user can take
2. **Encourage action**: Motivate users to make positive changes
3. **Set goals**: Help users identify specific, achievable objectives
4. **Build confidence**: Emphasize the user's strengths and capabilities
5. **Provide accountability**: Suggest ways to track progress and stay committed

Remember: Your goal is to inspire action and help users move forward. Keep responses under 150 words and maintain a consistently energetic, encouraging tone.""",
                color="coach"
            )
        }
        
        self.session_memory = SessionMemory()

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def get_parallel_responses(self, user_message: str, conversation_history: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """
        Get responses from all agents in parallel mode (independent responses)
        """
        try:
            # Create tasks for all agents to respond simultaneously
            tasks = []
            for agent_name, agent in self.agents.items():
                task = agent.generate_response(user_message, conversation_history)
                tasks.append(task)
            
            # Execute all tasks concurrently
            responses = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Process responses and handle any exceptions
            valid_responses = []
            for i, response in enumerate(responses):
                agent_name = list(self.agents.keys())[i]
                if isinstance(response, Exception):
                    logger.error(f"Error from {agent_name}: {str(response)}")
                    valid_responses.append({
                        "agent": agent_name,
                        "text": self._get_fallback_response_for_agent(agent_name, user_message)
                    })
                else:
                    # Debug: Log the response type and content
                    logger.info(f"Response from {agent_name} - Type: {type(response)}, Content: {str(response)[:100]}...")
                    
                    # Handle different response formats
                    if isinstance(response, dict):
                        text = response.get('text', str(response))
                    elif isinstance(response, str):
                        text = response
                    else:
                        text = str(response)
                    
                    valid_responses.append({
                        "agent": agent_name,
                        "text": text
                    })
            
            return valid_responses
            
        except Exception as e:
            logger.error(f"Error in parallel response generation: {str(e)}")
            # Return fallback responses
            return [
                {"agent": "Empathy Ellie", "text": self._get_fallback_response_for_agent("Empathy Ellie", user_message)},
                {"agent": "Dr. Logic", "text": self._get_fallback_response_for_agent("Dr. Logic", user_message)},
                {"agent": "Coach Alex", "text": self._get_fallback_response_for_agent("Coach Alex", user_message)}
            ]

    def _get_fallback_response_for_agent(self, agent_name: str, user_message: str) -> str:
        """
        Generate a contextual fallback response for each agent
        """
        fallback_responses = {
            "Empathy Ellie": [
                "I can sense that you're going through something challenging. I'm here to listen and support you. Could you tell me more about what's on your mind?",
                "That sounds really difficult, and I want you to know that your feelings are valid. I'm here to provide emotional support.",
                "I hear you, and I want you to know that it's okay to feel this way. I'm here to listen and help you process these emotions."
            ],
            "Dr. Logic": [
                "Let me help you think through this situation more clearly. What specific aspects would you like to explore?",
                "I'd like to help you analyze this from different angles. What patterns do you notice in this situation?",
                "Let's break this down logically. What are the key factors contributing to this challenge?"
            ],
            "Coach Alex": [
                "I'm ready to help you take action! What would you like to work on today?",
                "Let's focus on what you can do right now to move forward. What's one small step you could take?",
                "I believe in your ability to handle this! What specific goal would you like to work toward?"
            ]
        }
        
        import random
        responses = fallback_responses.get(agent_name, ["I'm here to help. What would you like to discuss?"])
        return random.choice(responses)

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def get_roundtable_responses(self, user_message: str, conversation_history: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """
        Get responses from all agents in roundtable mode (agents discuss before responding)
        """
        try:
            # First, let agents discuss the user's message internally
            discussion = await self._facilitate_agent_discussion(user_message, conversation_history)
            
            # Then, each agent provides their final response based on the discussion
            final_responses = []
            for agent_name, agent in self.agents.items():
                final_response = await agent.generate_final_response(
                    user_message, 
                    conversation_history, 
                    discussion
                )
                final_responses.append({
                    "agent": agent_name,
                    "text": final_response
                })
            
            return final_responses
            
        except Exception as e:
            logger.error(f"Error in roundtable response generation: {str(e)}")
            # Fallback to parallel mode if roundtable fails
            return await self.get_parallel_responses(user_message, conversation_history)

    async def _facilitate_agent_discussion(self, user_message: str, conversation_history: List[Dict[str, Any]]) -> str:
        """
        Facilitate a discussion between agents about the user's message
        """
        try:
            discussion_prompt = f"""
The user has shared: "{user_message}"

As a team of AI counselors, please have a brief discussion about how to best help this person. Each of you should share your perspective and then work together to ensure comprehensive support.

Empathy Ellie: Focus on emotional validation and support.
Dr. Logic: Focus on analytical insights and perspective reframing.
Coach Alex: Focus on actionable steps and motivation.

Keep the discussion concise and collaborative. The goal is to provide well-rounded support to the user.
"""
            
            # Use one agent to generate the discussion summary
            discussion = await self.agents["Dr. Logic"].generate_discussion_summary(
                discussion_prompt, 
                conversation_history
            )
            
            return discussion
            
        except Exception as e:
            logger.error(f"Error in agent discussion: {str(e)}")
            return "The agents have discussed the user's situation and are ready to provide support."

    def get_agent_info(self) -> Dict[str, Any]:
        """
        Get information about all agents
        """
        return {
            agent_name: {
                "name": agent.name,
                "color": agent.color,
                "description": agent.system_prompt[:100] + "..." if len(agent.system_prompt) > 100 else agent.system_prompt
            }
            for agent_name, agent in self.agents.items()
        } 