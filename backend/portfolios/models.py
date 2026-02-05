from django.conf import settings
from bson import ObjectId
from core import settings as core_settings

# Reference to MongoDB collection
portfolio_collection = core_settings.mongo_db["portfolios"]

class Portfolio:
    """
    Portfolio document abstraction (not a Django ORM model).
    """

    # --- ORM-like methods --- #
    @classmethod
    def objects(cls):
        """Mimics Django's objects manager but works with MongoDB."""
        return cls

    @classmethod
    def all(cls):
        return list(portfolio_collection.find({}))

    @classmethod
    def filter_by_user(cls, user_id):
        return list(portfolio_collection.find({"user_id": str(user_id)}))

    @classmethod
    def get(cls, portfolio_id):
        return portfolio_collection.find_one({"_id": ObjectId(portfolio_id)})

    @classmethod
    def create(cls, user_id, data):
        data["user_id"] = str(user_id)
        result = portfolio_collection.insert_one(data)
        return str(result.inserted_id)

    @classmethod
    def update(cls, portfolio_id, data):
        portfolio_collection.update_one(
            {"_id": ObjectId(portfolio_id)}, {"$set": data}
        )

    @classmethod
    def delete(cls, portfolio_id):
        portfolio_collection.delete_one({"_id": ObjectId(portfolio_id)})
