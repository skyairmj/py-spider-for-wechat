import json
import os
from utils.batch_scraper import BatchScraperThread, create_batch_config

def load_config(config_file='config.json'):
    """Load configuration from JSON file"""
    try:
        with open(config_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: Config file '{config_file}' not found.")
        return None
    except json.JSONDecodeError:
        print(f"Error: Invalid JSON in config file '{config_file}'.")
        return None
    except Exception as e:
        print(f"Error loading config: {str(e)}")
        return None

def on_progress(batch_id, current, total):
    print(f"Progress: {current}/{total} articles processed")

def on_complete(batch_id, total_articles):
    print(f"Completed! Processed {total_articles} articles")

def on_error(account, error_message):
    print(f"Error processing {account}: {error_message}")

def main():
    # Load configuration
    config = load_config()
    if not config:
        print("Failed to load configuration. Exiting.")
        return

    # Create and configure the scraper
    try:
        scraper = BatchScraperThread(create_batch_config(
            accounts=config.get('accounts', []),
            start_date=config.get('start_date'),
            end_date=config.get('end_date'),
            token=config.get('token', ''),
            headers=config.get('headers', {}),
            output_dir=config.get('output_dir', './output'),
            use_database=config.get('use_database', True),
            db_file=config.get('db_file', 'wechat_articles.db')
        ))

        # Set up event handlers
        scraper.progress_updated.connect(on_progress)
        scraper.batch_completed.connect(on_complete)
        scraper.error_occurred.connect(on_error)

        # Start scraping
        print("Starting WeChat scraping process...")
        scraper.start()
        scraper.wait()  # Wait for completion

    except Exception as e:
        print(f"An error occurred: {str(e)}")

if __name__ == "__main__":
    main()