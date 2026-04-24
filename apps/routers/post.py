from .. import models, schemas, utils, oauth2
from fastapi import FastAPI, Response, status, HTTPException, Depends, APIRouter
from sqlalchemy.orm import Session
from sqlalchemy import func  
# func.count()
from ..database import engine, get_dbsession, get_db
from typing import Optional, List

# app = FastAPI() # don't do this; use APIRouter

router = APIRouter(
    prefix="/posts",  # /posts/{id} => /{id}
    tags=["Posts"]  # structure API Documentation
)

# get all posts
# @router.get("/", response_model=List[schemas.Post])
@router.get("/", response_model=List[schemas.PostOut])
def get_posts(db: Session = Depends(get_dbsession),
               current_user: int = Depends(oauth2.get_current_user),
               limit: int = 10, skip: int = 0, search: Optional[str] = ""):  
    

    # limit(), skip(), contains() -> query parameters
    # posts = db.query(models.Post).filter(models.Post.title.contains(search)).limit(limit).offset(skip)

    # posts = db.query(models.Post).filter(models.Post.user_id == current_user.id).all()  # do this if u want posts of one user only
    
    # select posts.*, count(votes.post_id) as vote_count from 
    # posts left join votes on posts.id = votes.post_id group by posts.id;

    # in SQL, left join is outer by default whereas,
    # in SQLAlchemy,left join is inner by default so u need to specify that it is outer by using isouter=True attribute
    posts = db.query(models.Post, func.count(models.Vote.post_id).label("votes_count")).join(models.Vote, models.Vote.post_id == models.Post.id, isouter=True).group_by(models.Post.id).filter(models.Post.title.contains(search)).limit(limit).offset(skip).all()

    print(f"\n\n\n Posts: {posts}\n\n\n")

    return [{"post": post, "votes": votes} for post, votes in posts]


# get latest post
@router.get("/latest", response_model=schemas.PostOut)
def get_latest_post(db: Session = Depends(get_dbsession), current_user: int = Depends(oauth2.get_current_user)):
    # latest_post = my_posts[len(my_posts) - 1]  #Duh! my_posts is an array 
    # return {"latest_post": latest_post}

    # ==== Using SQLAlchemy ====
    latest_post = db.query(models.Post, func.count(models.Vote.post_id).label("votes_count")).join(models.Vote, models.Vote.post_id == models.Post.id, isouter=True).group_by(models.Post.id).order_by(models.Post.created_at.desc()).first()

    post_obj, votes_count = latest_post
    return {"post": post_obj, "votes": votes_count}


@router.get("/{id}", response_model=schemas.PostOut)
def get_post(id:int, conn = Depends(get_db), db: Session = Depends(get_dbsession), 
                 current_user: int = Depends(oauth2.get_current_user)):
    # with conn.cursor(row_factory=dict_row) as cur:
    #     cur.execute("""SELECT * FROM posts WHERE id = %s """, (str(id),))  # the id should be string
    #     post = cur.fetchone()
    #     if not post:
    #         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
    #                             detail=f"Post with id = {id} wasn't found.")
    #     return {"detail": post}

    # ==== Using SQLAlchemy ====
    # post = db.query(models.Post).filter(models.Post.id == id).first()

    result = db.query(models.Post, func.count(models.Vote.post_id).label("votes_count")).join(models.Vote, models.Vote.post_id == models.Post.id, isouter=True).group_by(models.Post.id).filter(models.Post.id == id).first()

    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Post with id = {id} wasn't found.")
    # uncomment this if u want only the logined user's id's post to be accessed
    # if post.user_id != current_user.id:
    #     raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
    #                         detail="Not authorized to perform requested action.")

    post_obj, votes_count = result
    return {"post": post_obj, "votes": votes_count}


# create post
@router.post("/", status_code=status.HTTP_201_CREATED, response_model=schemas.Post)
def create_posts(post: schemas.PostCreate, db: Session = Depends(get_dbsession), 
                 current_user: int = Depends(oauth2.get_current_user)):
    # with conn.cursor(row_factory=dict_row) as cur:
    #     cur.execute("""INSERT INTO posts (title, content, published) VALUES (%s, %s, %s) RETURNING * """, (post.title, post.content, post.published))    
    #     new_post = cur.fetchone()  # stores value since we used RETURNING *
    #     conn.commit()
    #     return {"data": new_post}
    
    # ==== Using SQLAlchemy ====
    # new_post = models.Post(  # this is gonna be inefficient as our models in real-life can contain many fields
    #     title=post.title, content=post.content, published=post.published)
    print("Current User = ", current_user.email)
    new_post = models.Post(user_id=current_user.id, **post.model_dump())
    db.add(new_post)
    db.commit()
    db.refresh(new_post)  # similar to RETURNING *
    return new_post


# delete a post
@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)  # use status code 204 when an item is deleted
def delete_post(id: int, conn = Depends(get_db), db: Session = Depends(get_dbsession), 
                 current_user: int = Depends(oauth2.get_current_user)):
    # with conn.cursor(row_factory=dict_row) as cur:
    #     cur.execute("""DELETE FROM posts WHERE id = %s returning * """, (str(id),))
    #     deleted_post = cur.fetchone()
    #     conn.commit()

    #     if deleted_post == None:
    #         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
    #                             detail=f"Post with id = {id} doesn't exist.")
    #     return Response(status_code=status.HTTP_204_NO_CONTENT)

    # ==== Using SQLAlchemy ====
    post_query = db.query(models.Post).filter(models.Post.id == id)  # note that this is a query and not an actual post

    post = post_query.first()
    if post == None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Post with id = {id} doesn't exist.")
    
    if post.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Not authorized to perform requested action.")

    post_query.delete(synchronize_session=False)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# update a post (put method: u need to mention all the content inside the post)
@router.put("/{id}", response_model=schemas.Post)
def update_post(id: int, post: schemas.PostCreate, conn = Depends(get_db), db:Session = Depends(get_dbsession), 
                 current_user: int = Depends(oauth2.get_current_user)):
    # with conn.cursor(row_factory=dict_row) as cur:
    #     cur.execute("""UPDATE posts SET title = %s, content = %s WHERE id = %s RETURNING * """, (post.title, post.content, str(id)))
    #     updated_post = cur.fetchone()
    #     conn.commit()
    #     if updated_post == None:
    #         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
    #                             detail=f"Post with id = {id} wasn't found")

    #     return {"Updated data": updated_post}
    
    # ==== Using SQLAlchemy ====
    post_query = db.query(models.Post).filter(models.Post.id == id)  # it's a query and not a post
    post_to_update = post_query.first()
    if post_to_update == None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Post with id = {id} wasn't found")
    if post_to_update.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Not authorized to perform requested action.")
    post_query.update(post.model_dump(), synchronize_session=False)
    db.commit() 
    return post_query.first()

