from fastapi import FastAPI, status, Depends, Request, HTTPException
from sqlalchemy.orm import Session
from typing import Annotated
from sqlalchemy import select, func, literal, union_all
from pydantic import BaseModel
from passlib.context import CryptContext
from backend.laya_service import classify
from backend.schemas import SavedItemCreate, SavedItemResponse, UserCreate, UserResponse, ClassificationResponse, ClassificationBase
from backend.database import Base, engine, get_db
import backend.db_models as db_models
from fastapi.middleware.cors import CORSMiddleware

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Base.metadata.drop_all(bind=engine)

Base.metadata.create_all(bind=engine)

app=FastAPI()

app.add_middleware(
    CORSMiddleware,

    allow_origins=["*"],

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"],
)

class Item(BaseModel):
    title:str
    url:str
    content:str


@app.get("/")
def root():
    return {"message" : "Hello World"}


@app.post("/api/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(user: UserCreate, db:Annotated[Session, Depends(get_db)]):
    existing_user = db.execute(select(db_models.User).where(db_models.User.email == user.email)).scalars().first()

    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")
    
    new_user = db_models.User(email=user.email, password=pwd_context.hash(user.password))
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@app.post('/api/saved_items', response_model=ClassificationResponse, status_code=status.HTTP_201_CREATED)
def add_saved_item(item: SavedItemCreate, db:Annotated[Session, Depends(get_db)]):
    user = db.execute(
        select(db_models.User).where(db_models.User.id == item.user_id)).scalars().first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id {item.user_id} not found",
        )

    new_item = db_models.SavedItems(title=item.title, description=item.description, url=item.url, user_id=item.user_id)
    db.add(new_item)
    db.commit()
    db.refresh(new_item)

    classify_result = classify(item.title, item.description, item.url)

    classification = db_models.Classification(topic=classify_result.get('topic'), subtopic=classify_result.get('subtopic'), depth=classify_result.get('depth'), saved_item_id=new_item.id)
    db.add(classification)
    db.commit()
    db.refresh(classification)

    return classification


@app.get('/api/users/{user_id}', response_model=UserResponse)
def get_user(user_id:int, db:Annotated[Session, Depends(get_db)]):
    existing_user = db.execute(select(db_models.User).where(db_models.User.id == user_id)).scalars().first()
    if not existing_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    return existing_user


@app.get('/api/users/{user_id}/saved_items', response_model=list[SavedItemResponse], status_code=status.HTTP_200_OK)
def get_saved_items_by_user(user_id:int, db:Annotated[Session, Depends(get_db)]):
    saved_items = db.execute(
        select(db_models.SavedItems).where(db_models.SavedItems.user_id == user_id)
    ).scalars().all()

    if not saved_items:
        existing_user = db.execute(select(db_models.User).where(db_models.User.id == user_id)).scalars().first()
        if not existing_user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"No saved items found for the user with id {user_id}")
 
    return saved_items


@app.get('/api/saved_items/{item_id}', response_model=SavedItemResponse, status_code=status.HTTP_200_OK)
def get_saved_items_by_id(item_id:int, db:Annotated[Session, Depends(get_db)]):
    saved_item = db.execute(select(db_models.SavedItems).where(db_models.SavedItems.id == item_id)).scalars().first()
    
    if not saved_item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Saved item with id {item_id} not found")

    return saved_item


@app.get('/api/saved_items/{item_id}/classification', response_model=ClassificationResponse, status_code=status.HTTP_200_OK)
def get_classification_by_id(item_id:int, db:Annotated[Session, Depends(get_db)]):
    classification = db.execute(select(db_models.Classification).where(db_models.Classification.saved_item_id == item_id)).scalars().first()
    
    if not classification:
        saved_item = db.execute(select(db_models.SavedItems).where(db_models.SavedItems.id == item_id)).scalars().first()
        if not saved_item:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Saved item with id {item_id} not found")

        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"classification with id {item_id} not found")

    return classification


@app.get('/api/users/{user_id}/topic_summary',status_code=status.HTTP_200_OK)
def get_topic_summary_by_user(user_id:int, db:Annotated[Session, Depends(get_db)]):
    existing_user = db.execute(select(db_models.User).where(db_models.User.id == user_id)).scalars().first()
    if not existing_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    topic_summary = db.execute(
        select(
            db_models.Classification.topic,
            func.count().label("topic_count"),
            db_models.User.id
        )
        .join(
            db_models.SavedItems,
            db_models.Classification.saved_item_id == db_models.SavedItems.id,
        )
        .join(
            db_models.User,
            db_models.SavedItems.user_id == db_models.User.id,
        )
        .where(
            db_models.User.id == user_id
        )
        .group_by(
            db_models.Classification.topic,
            db_models.User.id,
        )
    ).all()

    if not topic_summary:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"No classifications found for the user with id {user_id}")

    return topic_summary


@app.get('/api/users/{user_id}/insights', status_code=status.HTTP_200_OK)
def get_insights_by_user(user_id:int, db:Annotated[Session, Depends(get_db)]):
    existing_user = db.execute(select(db_models.User).where(db_models.User.id == user_id)).scalars().first()
    if not existing_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    user_classifications = (
        select(
            db_models.Classification.topic,
            db_models.Classification.subtopic,
        )
        .join(
            db_models.SavedItems,
            db_models.Classification.saved_item_id == db_models.SavedItems.id,
        )
        .where(
            db_models.SavedItems.user_id == user_id
        )
        .cte("user_classifications")
    )

    # Step 2: topic_ranked CTE
    topic_ranked = (
        select(
            user_classifications.c.topic,
            func.count().label("topic_count"),
            func.dense_rank()
            .over(
                order_by=func.count().desc()
            )
            .label("topic_rank"),
        )
        .group_by(
            user_classifications.c.topic
        )
        .cte("topic_ranked")
    )

    # Step 3: subtopic_ranked CTE
    subtopic_ranked = (
        select(
            user_classifications.c.subtopic,
            func.count().label("subtopic_count"),
            func.dense_rank()
            .over(
                order_by=func.count().desc()
            )
            .label("subtopic_rank"),
        )
        .group_by(
            user_classifications.c.subtopic
        )
        .cte("subtopic_ranked")
    )

    # Step 4: top topics
    top_topics = (
        select(
            literal("TOPIC").label("type"),
            topic_ranked.c.topic.label("name"),
            topic_ranked.c.topic_count.label("count"),
        )
        .where(
            topic_ranked.c.topic_rank == 1
        )
    )

    # Step 5: top subtopics
    top_subtopics = (
        select(
            literal("SUBTOPIC").label("type"),
            subtopic_ranked.c.subtopic.label("name"),
            subtopic_ranked.c.subtopic_count.label("count"),
        )
        .where(
            subtopic_ranked.c.subtopic_rank == 1
        )
    )

    stmt = union_all(
        top_topics,
        top_subtopics,
    )

    result = db.execute(stmt).all()

    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"No classifications found for the user with id {user_id}")

    return result

