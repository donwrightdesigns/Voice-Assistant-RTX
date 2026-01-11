#!/usr/bin/env python3
"""
Direct Ollama LLM Client - No LangChain Dependencies
Supports conversation memory and streaming responses
"""

import requests
import json
from typing import List, Dict, Optional, Generator
import logging

logger = logging.getLogger(__name__)


class OllamaClient:
    """Simple, direct Ollama client with conversation memory"""
    
    def __init__(self, base_url: str = "http://localhost:11434", model: str = "mistral:7b", 
                 system_prompt: Optional[str] = None):
        """
        Initialize Ollama client
        
        Args:
            base_url: Ollama server URL
            model: Model name (e.g., "mistral:7b", "mixtral:8x7b", "qwen2.5:32b")
            system_prompt: System prompt for the assistant
        """
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.system_prompt = system_prompt or "You are a helpful AI assistant. Keep responses concise."
        self.conversation_history: List[Dict[str, str]] = []
        
        # Initialize with system prompt
        self.conversation_history.append({
            "role": "system",
            "content": self.system_prompt
        })
    
    def test_connection(self) -> bool:
        """
        Test if Ollama server is accessible
        
        Returns:
            True if server is reachable
        """
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=3)
            if response.status_code == 200:
                logger.info(f"✅ Ollama server connected at {self.base_url}")
                return True
            else:
                logger.error(f"❌ Ollama server responded with status {response.status_code}")
                return False
        except requests.exceptions.RequestException as e:
            logger.error(f"❌ Cannot reach Ollama server at {self.base_url}: {e}")
            return False
    
    def add_message(self, role: str, content: str):
        """Add a message to conversation history"""
        self.conversation_history.append({
            "role": role,
            "content": content
        })
    
    def clear_history(self):
        """Clear conversation history except system prompt"""
        self.conversation_history = [self.conversation_history[0]]
    
    def reset_conversation(self):
        """Reset conversation history (alias for clear_history)"""
        self.clear_history()
        logger.info("Conversation history reset")
    
    def get_history(self) -> List[Dict[str, str]]:
        """Get current conversation history"""
        return self.conversation_history.copy()
    
    def chat(self, user_message: str, add_to_history: bool = True) -> str:
        """
        Send a message and get response (non-streaming)
        
        Args:
            user_message: User's message
            add_to_history: Whether to add messages to history
            
        Returns:
            Assistant's response text
        """
        if add_to_history:
            self.add_message("user", user_message)
        
        try:
            response = requests.post(
                f"{self.base_url}/api/chat",
                json={
                    "model": self.model,
                    "messages": self.conversation_history,
                    "stream": False
                },
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                assistant_message = result.get("message", {}).get("content", "")
                
                if add_to_history and assistant_message:
                    self.add_message("assistant", assistant_message)
                
                return assistant_message
            else:
                logger.error(f"Ollama API error: {response.status_code}")
                return "Sorry, I encountered an error processing your request."
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Ollama request failed: {e}")
            return "Sorry, I couldn't connect to the AI service."
    
    def chat_stream(self, user_message: str, add_to_history: bool = True) -> Generator[str, None, None]:
        """
        Send a message and get streaming response
        
        Args:
            user_message: User's message
            add_to_history: Whether to add messages to history
            
        Yields:
            Chunks of assistant's response
        """
        if add_to_history:
            self.add_message("user", user_message)
        
        full_response = ""
        
        try:
            response = requests.post(
                f"{self.base_url}/api/chat",
                json={
                    "model": self.model,
                    "messages": self.conversation_history,
                    "stream": True
                },
                stream=True,
                timeout=60
            )
            
            if response.status_code == 200:
                for line in response.iter_lines():
                    if line:
                        try:
                            chunk_data = json.loads(line)
                            if "message" in chunk_data:
                                content = chunk_data["message"].get("content", "")
                                if content:
                                    full_response += content
                                    yield content
                        except json.JSONDecodeError:
                            continue
                
                # Add complete response to history
                if add_to_history and full_response:
                    self.add_message("assistant", full_response)
            else:
                logger.error(f"Ollama API error: {response.status_code}")
                yield "Sorry, I encountered an error processing your request."
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Ollama request failed: {e}")
            yield "Sorry, I couldn't connect to the AI service."
    
    def chat_with_image(self, user_message: str, image_base64: str, add_to_history: bool = True) -> str:
        """
        Send a message with an image (for vision models)
        
        Args:
            user_message: User's message
            image_base64: Base64-encoded image
            add_to_history: Whether to add messages to history
            
        Returns:
            Assistant's response text
        """
        if add_to_history:
            self.add_message("user", user_message)
        
        try:
            response = requests.post(
                f"{self.base_url}/api/chat",
                json={
                    "model": self.model,
                    "messages": self.conversation_history[:-1] + [{
                        "role": "user",
                        "content": user_message,
                        "images": [image_base64]
                    }],
                    "stream": False
                },
                timeout=90
            )
            
            if response.status_code == 200:
                result = response.json()
                assistant_message = result.get("message", {}).get("content", "")
                
                if add_to_history and assistant_message:
                    self.add_message("assistant", assistant_message)
                
                return assistant_message
            else:
                logger.error(f"Ollama API error: {response.status_code}")
                return "Sorry, I encountered an error processing your request."
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Ollama request failed: {e}")
            return "Sorry, I couldn't connect to the AI service."


def test_ollama():
    """Test Ollama client"""
    print("Testing Ollama Client...")
    
    # Create client
    client = OllamaClient(model="mistral:7b")
    
    # Test connection
    if not client.test_connection():
        print("Failed to connect to Ollama. Make sure it's running at http://localhost:11434")
        return
    
    # Test chat
    print("\nTesting chat...")
    response = client.chat("Hello! What's 2+2?")
    print(f"Response: {response}")
    
    # Test streaming
    print("\nTesting streaming...")
    print("Response: ", end="", flush=True)
    for chunk in client.chat_stream("Tell me a very short joke"):
        print(chunk, end="", flush=True)
    print("\n")
    
    print("✅ Ollama client test complete!")


if __name__ == "__main__":
    test_ollama()
