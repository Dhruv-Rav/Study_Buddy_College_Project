from pymongo import MongoClient

# MongoDB connection URI
MONGO_URI = "mongodb://localhost:27017/"

# Create a MongoClient instance
client = MongoClient(MONGO_URI)

# Access the StudyBuddy database
db = client.StudyBuddy

# Example: Access a collection named 'users'
users_collection = db.users

# Collections for Teacher profiles and Study Materials
teachers_collection = db.teachers
materials_collection = db.study_materials
