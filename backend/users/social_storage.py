# backend/users/social_storage.py
from datetime import datetime
from core import settings as core_settings  # you already use this pattern
mongo_db = core_settings.mongo_db

linkedin_collection = mongo_db["linkedin_profiles"]
github_collection   = mongo_db["github_profiles"]
leetcode_collection = mongo_db["leetcode_profiles"]

def save_social_data(collection, user_id, profile_url, data):
    """
    Replace (upsert) the stored social data for a user.
    """
    collection.update_one(
        {"user_id": user_id},
        {
            "$set": {
                "user_id": user_id,
                "profile_url": profile_url,
                "data": data,
                "last_updated": datetime.utcnow()
            }
        },
        upsert=True,
    )

def get_social_data(collection, user_id):
    return collection.find_one({"user_id": user_id})

# small convenience wrappers:
def save_linkedin(user_id, url, data): save_social_data(linkedin_collection, user_id, url, data)
def get_linkedin(user_id): return get_social_data(linkedin_collection, user_id)

def save_github(user_id, url, data): save_social_data(github_collection, user_id, url, data)
def get_github(user_id): return get_social_data(github_collection, user_id)

def save_leetcode(user_id, url, data): save_social_data(leetcode_collection, user_id, url, data)
def get_leetcode(user_id): return get_social_data(leetcode_collection, user_id)
