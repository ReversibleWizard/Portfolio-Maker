from core import settings as core_settings
from bson import ObjectId

agents_collection = core_settings.mongo_db["agents"]

class AgentTask:
    """
    Mongo abstraction for storing agent task requests and results.
    """

    @staticmethod
    def create(user_id, agent_type, input_data, status="pending"):
        doc = {
            "user_id": str(user_id),
            "agent_type": agent_type,
            "input_data": input_data,
            "status": status,
            "output_data": None # Explicitly initialize output_data
        }
        result = agents_collection.insert_one(doc)
        return str(result.inserted_id)

    @staticmethod
    def update_status(task_id, status, output_data=None):
        update = {"status": status}
        if output_data is not None:
            update["output_data"] = output_data
        agents_collection.update_one({"_id": ObjectId(task_id)}, {"$set": update})

    @staticmethod
    def find_by_id(task_id):
        return agents_collection.find_one({"_id": ObjectId(task_id)})