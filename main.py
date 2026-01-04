from fastapi import FastAPI, HTTPException
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel
import os
from bson import ObjectId
from dotenv import load_dotenv
from typing import Optional, Any, Dict

load_dotenv()  # Load environment variables from .env file

MONGO_URI = os.getenv("MONGO_URI")
client = AsyncIOMotorClient(MONGO_URI)
db = client["euron"]
euron_data = db["euron_coll"]

app = FastAPI()

class eurondata(BaseModel):
    name: str
    phone: int
    city: str
    course: str

@app.post("/euron/insert")
async def euron_data_insert_helper(data:eurondata):
    result = await euron_data.insert_one(data.dict())
    return {"Message": "Data inserted successfully", "id": str(result.inserted_id)}

def euron_helper(doc):
    doc["id"] = str(doc["_id"])
    del doc["_id"]
    return doc

@app.get("/euron/getdata")
async def get_euron_data():
    iterms = []
    cursor = euron_data.find({})
    async for document in cursor:
        iterms.append(euron_helper(document))
    return iterms


def validate_object_id(id: str) -> ObjectId:
    if not ObjectId.is_valid(id):
        raise HTTPException(status_code=400, detail="Invalid ObjectId format")
    return ObjectId(id)


# ---------- 1️⃣ Full Update (PUT) ----------

@app.put("/euron/update/{id}")
async def full_update_euron_data(id: str, data: eurondata):
    """
    Full update: replaces all fields for the document with this id.
    If document doesn't exist, return 404.
    """
    object_id = validate_object_id(id)

    # `data.dict()` is the new full document (except _id)
    result = await euron_data.update_one(
        {"_id": object_id},
        {"$set": data.dict()}
    )

    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Document not found")

    # Return the updated document
    updated_doc = await euron_data.find_one({"_id": object_id})
    return euron_helper(updated_doc)

# ---------- 2️⃣ Partial Update (PATCH) ----------

class EuronDataUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[int] = None
    city: Optional[str] = None
    course: Optional[str] = None


@app.patch("/euron/update/{id}")
async def partial_update_euron_data(id: str, data: EuronDataUpdate):
    """
    Partial update: only updates the fields that are provided in the body.
    """
    object_id = validate_object_id(id)

    # Remove fields that are None so we only update provided ones
    update_data = {k: v for k, v in data.dict().items() if v is not None}

    if not update_data:
        raise HTTPException(status_code=400, detail="No fields provided for update")

    result = await euron_data.update_one(
        {"_id": object_id},
        {"$set": update_data}
    )

    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Document not found")

    updated_doc = await euron_data.find_one({"_id": object_id})
    return euron_helper(updated_doc)


# ---------- 3️⃣ Delete Operation (DELETE) ----------

@app.delete("/euron/delete/{id}")
async def delete_euron_data(id: str):
    """
    Delete a document by id.
    """
    object_id = validate_object_id(id)

    result = await euron_data.delete_one({"_id": object_id})

    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Document not found")

    return {"Message": "Document deleted successfully", "id": id}