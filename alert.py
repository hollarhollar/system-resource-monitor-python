import os
from dotenv import load_dotenv

from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError

load_dotenv()

SLACK_BOT_TOKEN = os.getenv("SLACK_BOT_TOKEN")
CHANNEL_ID = os.getenv("CHANNEL_ID")

client = WebClient(token=SLACK_BOT_TOKEN)

def send_image(
    channel_id=CHANNEL_ID,
    file="system_status.png",
    title="System Status Graph",
    initial_comment="Here is the latest system resource usage graph."
):
    # Add code to send image to Slack
    pass

def send_log(channel_id=CHANNEL_ID, entry=None):
    try:
        response = client.chat_postMessage(channel=channel_id, text=entry)
        return response
    except SlackApiError as e:
        print(f"Error sending message: {e.response['error']}")
        return None
    except Exception as e:
        print(f"Unexpected error sending log: {e}")
        return None

def fetch_log(channel_id=CHANNEL_ID):
    try:
        response = client.conversations_history(channel=channel_id, limit=1)
        messages = response.get("messages", [])
        
        if not messages:
            return None

        message = messages[0]
        message = message.get("text", "")
        return message
    except SlackApiError as e:
        print(f"Error fetching messages: {e.response['error']}")
        return None
    except Exception as e:
        print(e)
        return None

def save_log(entry):
    if entry:
        with open("log.txt", "a", encoding="utf-8") as log_file:
            log_file.write(entry + "\n")
        print("Latest message saved to log.txt")
    else:
        print("No message found.")
