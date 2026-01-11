#!/usr/bin/env python3
"""
Voice Assistant RTX - Main Entry Point
LangChain-free implementation with Ollama-only focus
"""

import argparse
import asyncio
import sys
from pathlib import Path

# Add script directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

from src.pipeline import VoiceAssistantPipeline
from src.config_loader import load_config


def main():
    parser = argparse.ArgumentParser(
        description="Voice Assistant RTX - Local AI voice assistant with Ollama"
    )
    parser.add_argument(
        "--profile",
        choices=["smooth", "vision", "balanced", "power"],
        default=None,
        help="Model profile: smooth (3B), vision (8B), balanced (12B), power (24B)",
    )
    parser.add_argument(
        "--device",
        choices=["cpu", "cuda"],
        default=None,
        help="Compute device for STT/TTS (default: auto-detect)",
    )
    parser.add_argument(
        "--mode",
        choices=["hotkey", "wake", "vad"],
        default=None,
        help="Interaction mode (default: from config.yaml)",
    )
    
    args = parser.parse_args()
    
    # Override config if CLI args provided
    if args.profile or args.device or args.mode:
        # Load config to modify
        project_root = Path(__file__).parent
        cfg, cfg_path = load_config(project_root)
        
        if args.profile:
            if "llm" not in cfg:
                cfg["llm"] = {}
            if "ollama" not in cfg["llm"]:
                cfg["llm"]["ollama"] = {}
            cfg["llm"]["ollama"]["active_profile"] = args.profile
            print(f"Using model profile: {args.profile}")
        
        if args.device:
            if "stt" not in cfg:
                cfg["stt"] = {}
            cfg["stt"]["device"] = args.device
            print(f"Using device: {args.device}")
        
        if args.mode:
            cfg["mode"] = args.mode
            print(f"Using mode: {args.mode}")
        
        # Save modified config temporarily
        import yaml
        with open(cfg_path, "w") as f:
            yaml.dump(cfg, f, default_flow_style=False)
    
    # Run the pipeline
    try:
        pipeline = VoiceAssistantPipeline()
        asyncio.run(pipeline.run())
    except KeyboardInterrupt:
        print("\n✅ Goodbye!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()