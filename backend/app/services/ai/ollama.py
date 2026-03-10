import httpx
import json
import logging
from typing import Optional, Dict, Any, List

logger = logging.getLogger(__name__)

class OllamaClient:
    def __init__(self, base_url: str = "http://localhost:11434", model: str = "minimax-m2.5:cloud"):
        self.base_url = base_url
        self.model = model
        self.client = httpx.AsyncClient(timeout=60.0)

    async def generate_completion(self, prompt: str, system: str = "") -> Optional[str]:
        """Generate a response from Ollama."""
        try:
            payload = {
                "model": self.model,
                "prompt": prompt,
                "system": system,
                "stream": False,
                "options": {
                    "temperature": 0.1,  # Low temp for deterministic analysis
                    "num_ctx": 4096
                }
            }
            response = await self.client.post(f"{self.base_url}/api/generate", json=payload)
            response.raise_for_status()
            
            result = response.json()
            return result.get("response", "").strip()

        except Exception as e:
            logger.error(f"Error calling Ollama: {e}")
            return None

    async def analyze_news_impact(self, headline: str, summary: str, market_questions: List[str]) -> Optional[Dict[str, Any]]:
        """
        Analyze news impact on specific markets.
        Returns a JSON object with analysis results.
        """
        system_prompt = """You are a financial analyst for prediction markets. 
        Analyze the given news article and determine if it has a SIGNIFICANT impact on any of the provided market questions.
        
        Output MUST be valid JSON with this structure:
        {
            "relevant_market_question": "Exact question text from list or null",
            "impact_direction": "bullish" | "bearish" | "neutral",
            "confidence": 0.0 to 1.0 (float),
            "reasoning": "Brief explanation",
            "suggested_action": "buy_yes" | "buy_no" | "none"
        }
        
        Rules:
        1. Only select a market if the news DIRECTLY affects its outcome.
        2. If no market is relevant, return null for relevant_market_question.
        3. Confidence should be low (<0.5) if the link is weak.
        """

        user_prompt = f"""
        NEWS ARTICLE:
        Headline: {headline}
        Summary: {summary}
        
        AVAILABLE MARKETS:
        {json.dumps(market_questions, indent=2)}
        
        Analyze impact:
        """

        response = await self.generate_completion(user_prompt, system=system_prompt)
        if not response:
            return None

        try:
            # Clean up response if it contains markdown code blocks
            clean_response = response.replace("```json", "").replace("```", "").strip()
            data = json.loads(clean_response)
            return data
        except json.JSONDecodeError:
            logger.error(f"Failed to parse AI response: {response}")
            return None

    async def ensure_model_pulled(self):
        """Check if model exists, pull if not."""
        try:
            # List models
            resp = await self.client.get(f"{self.base_url}/api/tags")
            if resp.status_code == 200:
                models = [m['name'] for m in resp.json().get('models', [])]
                if any(self.model in m for m in models):
                    return

            logger.info(f"Pulling model {self.model}...")
            # This might take a while, better to run in background or separate process
            # For now, we assume user has pulled it or we trigger a pull
            await self.client.post(f"{self.base_url}/api/pull", json={"name": self.model})
        except Exception as e:
            logger.warning(f"Could not verify/pull model: {e}")

# Singleton
ollama_client = OllamaClient()
