from pymongo import MongoClient
import datetime
import os
import dotenv

dotenv.load_dotenv()
db_user = os.environ.get('MONGO_ROOT_USERNAME')
db_password = os.environ.get('MONGO_ROOT_PASSWORD')
connection_string = f'mongodb://{db_user}:{db_password}@intellectus-mongodb:27017/'

def get_users_by_username(username):
    client = MongoClient(connection_string)
    db = client["Intellectus"]
    users = db["Users"]
    user = users.find_one({"username": username})
    client.close()
    return user

def get_users_by_user_id(user_id):
    if not user_id:
        return None
    else:
        client = MongoClient(connection_string)
        db = client["Intellectus"]
        users = db["Users"]
        user = users.find_one({"user_id": user_id})
        client.close()
        return user

def create_user(user):
    if not user:
        return False
    else:
        client = MongoClient(connection_string)
        db = client["Intellectus"]
        users = db["Users"]
        #Add user to the user collection in the database
        users.insert_one(user)
        #create the user their own collection
        collection = db[user['user_id']]
        collection.insert_one({
            "time_of_account_creation": datetime.datetime.now(datetime.timezone.utc)
        })
        client.close()
        return True

def add_metadata(user_id, metadata):
    client = MongoClient(connection_string)
    db = client["Intellectus"]
    collection = db[user_id]
    collection.insert_one(metadata)
    client.close()

def get_metadata(user_id, topic):
    client = MongoClient(connection_string)
    db = client["Intellectus"]
    collection = db[user_id]
    entry = collection.find_one({
        "Entry_Type": "metadata",
        "topic": topic
    })
    return entry