import json
import logging
import time
import re
from typing import Optional
import requests
from app.config import settings

logger = logging.getLogger(__name__)


class OllamaClient:
    """Client for interacting with Ollama LLM with retry/backoff logic"""

    def __init__(self, base_url: str = None, model: str = None):
        self.base_url = base_url or settings.ollama_base_url
        self.model = model or settings.ollama_model
        self.generate_url = f"{self.base_url}/api/generate"

    def is_available(self) -> bool:
        """Check if Ollama service is available"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Ollama connection failed: {e}")
            return False

    def generate(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.3,
        top_p: float = 0.9,
        timeout: int = 30,
        attempts: int = 3,
        backoff_factor: float = 2.0,
        initial_delay: float = 1.0,
    ) -> dict:
        """
        Generate response from Ollama with retries and exponential backoff.

        Args:
            prompt: The user prompt
            system: System prompt to guide the model
            temperature: Creativity level (0.0 - 1.0)
            top_p: Diversity parameter
            timeout: Request timeout in seconds for each attempt
            attempts: Number of retry attempts (default 3)
            backoff_factor: Multiplier for exponential backoff
            initial_delay: Initial backoff delay in seconds

        Returns:
            dict with 'response', 'done', and metadata or error key
        """
        full_prompt = f"{system}\n{prompt}" if system else prompt

        logger.info(f"Ollama generate request: model={self.model}, timeout={timeout}, attempts={attempts}")

        payload = {
            "model": self.model,
            "prompt": full_prompt,
            "stream": False,
            "temperature": temperature,
            "top_p": top_p,
        }

        delay = initial_delay
        last_exception = None

        for attempt in range(1, attempts + 1):
            try:
                logger.info(f"Ollama attempt {attempt}/{attempts} - sending request")
                response = requests.post(self.generate_url, json=payload, timeout=timeout)

                if response.status_code == 200:
                    result = response.json()
                    logger.info(f"Ollama response received (keys={list(result.keys())})")
                    logger.debug(f"Ollama response: {result}")
                    return result

                # Retry on server errors (5xx)
                if 500 <= response.status_code < 600:
                    logger.warning(f"Ollama returned server error {response.status_code}. Attempt {attempt}/{attempts}")
                    last_exception = Exception(f"Status {response.status_code}: {response.text}")
                else:
                    # For client errors, don't retry
                    logger.error(f"Ollama returned status {response.status_code}: {response.text}")
                    return {"response": "", "done": True, "error": f"Status {response.status_code}"}

            except requests.Timeout as e:
                logger.error(f"Ollama request timed out after {timeout}s (attempt {attempt}/{attempts})")
                last_exception = e
            except requests.RequestException as e:
                logger.error(f"Ollama request failed (attempt {attempt}/{attempts}): {e}")
                last_exception = e

            # If we're going to retry, wait with exponential backoff
            if attempt < attempts:
                logger.info(f"Retrying Ollama in {delay}s (attempt {attempt + 1}/{attempts})")
                time.sleep(delay)
                delay *= backoff_factor

        # All attempts failed
        err_msg = str(last_exception) if last_exception else "Unknown error"
        logger.error(f"Ollama generate failed after {attempts} attempts: {err_msg}")
        return {"response": "", "done": True, "error": err_msg}

    def extract_json_from_response(self, response_text: str) -> Optional[dict]:
        """
        Extract JSON from model response text, with light cleaning and safe evaluation of
        simple arithmetic expressions that the model sometimes emits (e.g., "5643 / 44").

        This function performs:
        - Locating the outermost JSON object
        - Removing trailing commas before object/array closing
        - Replacing simple arithmetic expressions outside string literals with their
          evaluated numeric result (only basic binary ops on numeric literals)
        - Attempting json.loads and returning the dict or None
        """
        try:
            # Find probable JSON substring
            start_idx = response_text.find('{')
            end_idx = response_text.rfind('}') + 1

            if start_idx == -1 or end_idx <= start_idx:
                return None

            json_str = response_text[start_idx:end_idx]

            # Remove trailing commas before } or ]
            json_str = re.sub(r",\s*(\}|\])", r"\1", json_str)

            # Replace simple arithmetic expressions outside string literals
            # Pattern: number [+-/*] number (integers or floats)
            arith_re = re.compile(r"(?P<a>\d+(?:\.\d+)?)\s*(?P<op>[+\-*/])\s*(?P<b>\d+(?:\.\d+)?)")

            def is_pos_inside_string(s: str, pos: int) -> bool:
                # Count unescaped double quotes before pos
                cnt = 0
                i = 0
                while i < pos:
                    if s[i] == '"':
                        # Count backslashes before this quote
                        j = i - 1
                        esc = 0
                        while j >= 0 and s[j] == '\\':
                            esc += 1
                            j -= 1
                        if esc % 2 == 0:
                            cnt += 1
                    i += 1
                return (cnt % 2) == 1

            # Find matches and replace only those outside strings
            new_parts = []
            last_idx = 0
            for m in arith_re.finditer(json_str):
                s_idx, e_idx = m.start(), m.end()
                if is_pos_inside_string(json_str, s_idx):
                    continue
                # append segment before match
                new_parts.append(json_str[last_idx:s_idx])
                a = float(m.group('a'))
                b = float(m.group('b'))
                op = m.group('op')
                try:
                    if op == '+':
                        val = a + b
                    elif op == '-':
                        val = a - b
                    elif op == '*':
                        val = a * b
                    else:
                        # division
                        val = a / b if b != 0 else 0
                except Exception:
                    val = 0

                # format numeric: integer if whole
                if abs(val - int(val)) < 1e-9:
                    rep = str(int(val))
                else:
                    rep = str(round(val, 6))

                new_parts.append(rep)
                last_idx = e_idx

            new_parts.append(json_str[last_idx:])
            cleaned = ''.join(new_parts)

            logger.info(f"Cleaned JSON for parsing (truncated): {cleaned[:500]}")

            # Final cleanup: ensure proper JSON quoting for unquoted keys/values is not attempted here
            # Attempt to load
            return json.loads(cleaned)

        except Exception as e:
            logger.error(f"Failed to parse JSON from response: {e}")

        return None


# Global client instance
ollama_client = OllamaClient()
