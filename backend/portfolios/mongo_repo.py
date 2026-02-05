# portfolios/mongo_repo.py
from django.conf import settings
from bson import ObjectId

class PortfolioRepository:
    collection = settings.mongo_db["portfolios"]

    @classmethod
    def create_portfolio(cls, data: dict):
        """Insert a new portfolio document"""
        result = cls.collection.insert_one(data)
        return str(result.inserted_id)

    @classmethod
    def get_portfolio(cls, portfolio_id: str):
        """Fetch a single portfolio by its Mongo ObjectId"""
        return cls.collection.find_one({"_id": ObjectId(portfolio_id)})

    @classmethod
    def list_user_portfolios(cls, user_id: str):
        """Fetch all portfolios of a given user"""
        return list(cls.collection.find({"user_id": user_id}))

    @classmethod
    def delete_portfolio(cls, portfolio_id: str):
        """Delete a portfolio by its Mongo ObjectId"""
        cls.collection.delete_one({"_id": ObjectId(portfolio_id)})
