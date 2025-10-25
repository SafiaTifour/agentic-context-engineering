"""Generator agent - generates answers using playbook"""
from typing import Dict, Any
from .base_agent import BaseAgent
from ..models.playbook import Playbook


class Generator(BaseAgent):
    """Generates answers using current playbook"""
    
    def _build_prompt(self, question: str, context: str, playbook: Playbook) -> str:
        """Build generation prompt"""
        playbook_text = playbook.get_formatted_playbook()
        
        return f"""You are an expert at answering multi-hop reasoning questions.

{playbook_text}

Question: {question}

Supporting Context: {context}

Instructions:
1. Carefully read ALL the strategies in the playbook above and identify which ones apply to this question
2. Break down the question into sub-questions if needed
3. Extract relevant facts from the context
4. Apply the most helpful strategies from the playbook
5. Reason through each step carefully
6. Provide a concise, direct answer (typically 1-5 words)

IMPORTANT: 
- Your final_answer should be SHORT and DIRECT (just the answer, no explanation)
- List the strategy IDs you used in used_bullet_ids
- If the playbook is empty, use your best reasoning

Respond in JSON format:
{{
    "reasoning": "Your detailed step-by-step reasoning showing how you applied strategies",
    "used_bullet_ids": ["ctx-00001", "ctx-00002"],
    "final_answer": "Short direct answer here"
}}
"""
    
    def _parse_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """Parse generation response"""
        return {
            "reasoning": response.get("reasoning", ""),
            "used_bullet_ids": response.get("used_bullet_ids", []),
            "final_answer": response.get("final_answer", "")
        }
    
    def _get_error_response(self) -> Dict[str, Any]:
        """Get error response for generation"""
        return {
            "reasoning": "Error in generation",
            "used_bullet_ids": [],
            "final_answer": "Unable to generate answer"
        }
    
    def generate(self, question: str, context: str, playbook: Playbook) -> Dict[str, Any]:
        """
        Generate answer with reasoning
        
        Args:
            question: Question to answer
            context: Supporting context
            playbook: Current playbook
            
        Returns:
            Dictionary with reasoning, used_bullet_ids, and final_answer
        """
        return self.execute(question=question, context=context, playbook=playbook)