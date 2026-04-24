'''
Path will be at "/vote"
The user id will be extracted from the JWT token
The body will contain the id of the post the user is voting on as well as the direction of the vote.
{
    post_id: 1432
    vote_dir: 0
}
a vote direction of 1 means we want to add a vote/like the post,
a vote direction of 0 means we want to delete/undo a vote
'''

from .. import models, schemas, utils, oauth2, database
from fastapi import FastAPI, Response, status, HTTPException, Depends, APIRouter
from sqlalchemy.orm import Session
# from ..database import engine, get_dbsession, get_db
from typing import Optional, List

router = APIRouter(
    prefix="/vote",
    tags=['Vote']
)

@router.post("/", status_code=status.HTTP_201_CREATED)
def vote(vote: schemas.Vote, db: Session = Depends(database.get_dbsession), current_user: int = Depends(oauth2.get_current_user)):

    post = db.query(models.Post).filter(models.Post.id == vote.post_id).first()

    if not post: # if post doesn't exist..
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Post with id = {vote.post_id} does not exist")

    vote_query = db.query(models.Vote).filter(models.Vote.post_id == vote.post_id, models.Vote.user_id == current_user.id)
    found_vote = vote_query.first()

    if (vote.dir == 1):
        if found_vote:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"User {current_user.id} has already voted on post {vote.post_id}")
        new_vote = models.Vote(post_id = vote.post_id, user_id = current_user.id)
        db.add(new_vote)
        db.commit()
        return {"message": "Successfully added vote"}
    
    # if the user provided a direction of 0, it means they want to delete a pre-existing vote 
    else:
        if not found_vote:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Vote does not exist")
        
        vote_query.delete(synchronize_session=False)
        db.commit()

        return {"message": "successfully deleted vote."}


