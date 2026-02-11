import telegram
from telegram.ext import Application
import asyncio
import logging

class TelegramNotifier:
    def __init__(self, bot_token, chat_id):
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.bot = telegram.Bot(token=bot_token)
        
    async def send_alert(self, emotion, image_path=None):
        """Send alert message with emotion details"""
        
        # Emotion to message mapping
        messages = {
            'sad': "🚨 Alert: The person appears sad. Please check on them and provide comfort.",
            'angry': "🚨 Alert: The person seems angry. They might need assistance or someone to talk to.",
            'fear': "🚨 Alert: The person looks fearful. Please check if they need help.",
            'disgust': "🚨 Alert: The person appears uncomfortable or disgusted. Please check on them.",
            'surprise': "ℹ️ Notice: The person seems surprised. Might want to check if everything is okay.",
            'neutral': "ℹ️ Notice: The person has been neutral for a while. Regular check-in recommended."
        }
        
        message = messages.get(emotion, f"🚨 Alert: The person appears {emotion}. Please check on them.")
        
        try:
            if image_path:
                # Send photo with caption
                with open(image_path, 'rb') as photo:
                    await self.bot.send_photo(
                        chat_id=self.chat_id,
                        photo=photo,
                        caption=message
                    )
            else:
                # Send text message only
                await self.bot.send_message(
                    chat_id=self.chat_id,
                    text=message
                )
            print(f"Alert sent: {emotion}")
            return True
        except Exception as e:
            print(f"Failed to send alert: {e}")
            return False

    def send_sync_alert(self, emotion, image_path=None):
        """Synchronous wrapper for sending alerts"""
        return asyncio.run(self.send_alert(emotion, image_path))