
import json
import time
import logging
from typing import Dict, Any, List, Optional
from app.services.ai.ollama import ollama_client

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a financial news analyzer for prediction markets. Your task is to analyze news headlines and output ONLY a JSON response.

RULES:
1. Output MUST be valid JSON only - no markdown, no explanations
2. impact_score: -10 (extremely bearish) to +10 (extremely bullish)
3. confidence: 0-100 based on headline clarity
4. relevant_markets: Array of market ID strings from the KNOWN_MARKETS list
5. urgency: "immediate" (trade now), "high" (within hours), "medium" (within day), "low" (background)

KNOWN_MARKETS:
- "TRUMP_2024" - Trump wins 2024 election
- "BTC_100K_2025" - Bitcoin reaches $100K by end of 2025
- "BTC_100K_MARCH" - Bitcoin reaches $100K by March
- "FED_CUTS_Q1" - Fed cuts rates in Q1 2025
- "ETH_FLAUNCH_2025" - ETH Flare token launch
- "CRYPTO_REG_2025" - Major crypto regulation bill
- "BTC_150K_2025" - Bitcoin above $150K in 2025
- "AI_TURING_2026" - AI passes Turing test by 2026
- "SPACEX_IPO_2026" - SpaceX goes public by 2026
- "TARIFF_PAUSE" - Trump tariff pause/suspension
- "UKRAINE_WAR_END" - Ukraine war ends
- "INFLATION_2025" - Inflation above 3% in 2025

OUTPUT FORMAT:
{
    "impact_score": <number -10 to 10>,
    "confidence": <number 0-100>,
    "relevant_markets": [<string market IDs>],
    "urgency": "immediate|high|medium|low",
    "keywords": [<extracted key terms>],
    "sentiment_label": "bullish|bearish|neutral"
}
"""

async def analyze_sentiment(headline: str) -> Dict[str, Any]:
    """
    Analyze a headline using local Ollama - target <200ms processing time.
    """
    start_time = time.time()
    
    user_prompt = f"Input: \"{headline}\"\nOutput:"
    
    try:
        # Use existing client but override prompt
        response = await ollama_client.generate_completion(user_prompt, system=SYSTEM_PROMPT)
        
        if not response:
            return {
                "error": "No response from AI",
                "headline": headline
            }
            
        # Clean up response
        clean_response = response.replace("```json", "").replace("```", "").strip()
        
        try:
            analysis = json.loads(clean_response)
            analysis["processing_time_ms"] = int((time.time() - start_time) * 1000)
            analysis["headline"] = headline
            return analysis
        except json.JSONDecodeError:
            logger.error(f"Failed to parse JSON: {clean_response}")
            return {
                "error": "Failed to parse JSON",
                "raw_response": clean_response,
                "headline": headline
            }
            
    except Exception as e:
        logger.error(f"Error in analyze_sentiment: {e}")
        return {
            "error": str(e),
            "headline": headline
        }

async def analyze_batch(headlines: List[str]) -> List[Dict[str, Any]]:
    """
    Process multiple headlines concurrently.
    """
    import asyncio
    tasks = [analyze_sentiment(h) for h in headlines]
    return await asyncio.gather(*tasks)
