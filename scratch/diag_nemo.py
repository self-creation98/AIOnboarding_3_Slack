
import time
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

start = time.time()
logger.info("Importing RailsConfig...")
from nemoguardrails import LLMRails, RailsConfig
logger.info(f"Imported in {time.time() - start:.2f}s")

config_path = os.path.join("src", "backend", "rag", "guardrails_config")
logger.info(f"Loading config from {config_path}...")
start_init = time.time()
rails_config = RailsConfig.from_path(config_path)
logger.info(f"Config loaded in {time.time() - start_init:.2f}s")

logger.info("Initializing LLMRails (this might take a while)...")
start_rails = time.time()
guardrails = LLMRails(rails_config)
logger.info(f"LLMRails initialized in {time.time() - start_rails:.2f}s")

print(f"\nTotal time: {time.time() - start:.2f}s")
