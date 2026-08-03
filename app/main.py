import random
import time
from typing import Optional

import psycopg
from psycopg.rows import dict_row
from fastapi import Body, FastAPI, HTTPException, Response, status
from pydantic import BaseModel


app = FastAPI()

class Post(BaseModel):
    title: str
    content: str
    published: bool = True
    rating: Optional[int] = None  # Optional field with a default value of None

my_posts = [
    {"id": 1, "title": "First Post", "content": "This is the first post", "published": True},
    {"id": 2, "title": "Second Post", "content": "This is the second post", "published": False}
]


conn_str = "postgresql://postgres:3un13una@192.168.1.175/fastapi"
while True:
    try:
        conn = psycopg.connect(conn_str, row_factory=dict_row)
        cursor = conn.cursor()
        print("Database connection was successful!")
        break
    except Exception as e:

        print("Database connection failed!")
        print("Error:", e)
        time.sleep(5)  # Wait for 2 seconds before retrying the connection

@app.get("/")
def read_root():
    return {"Hello": "World"}

@app.get("/posts")
def get_posts():
    cursor.execute("SELECT * FROM posts")  # Execute a SQL query to select all posts from the database
    posts = cursor.fetchall()  # Fetch all the results of the query
    return {"posts": posts}  # Return the fetched posts as a JSON response

@app.get("/posts/{id}")
def get_post(id: int, response: Response):
    cursor.execute("SELECT * FROM posts WHERE id = %s", (str(id),))  # Execute a SQL query to select a post with the given ID
    post = cursor.fetchone()  # Fetch the result of the query
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Post with id {id} not found")  # Raise an HTTPException with a 404 status code and a detail message if the post is not found
    return {"post": post}  # Return the fetched post as a JSON response

@app.post("/posts", status_code=status.HTTP_201_CREATED)  # Set the response status code to 201 (Created)
def create_post(post: Post):    # post is an instance of the Post model, which will automatically validate the incoming data and post is a dictionary-like object that contains the data sent in the request body.
    cursor.execute("INSERT INTO posts (title, content, published) VALUES (%s, %s, %s) RETURNING *",
                   (post.title, post.content, post.published))  # Execute a SQL query to insert a new post into the database and return the inserted row
    new_post = cursor.fetchone()  # Fetch the newly inserted post
    conn.commit()  # Commit the transaction to save the changes to the database
    return {"post": new_post}  # Return the newly created post as a JSON response


@app.put("/posts/{id}")
def update_post(id: int, updated_post: Post):
    cursor.execute("UPDATE posts SET title = %s, content = %s, published = %s WHERE id = %s RETURNING *",
                   (updated_post.title, updated_post.content, updated_post.published, str(id)))  # Execute a SQL query to update the post with the given ID and return the updated row
    post = cursor.fetchone()  # Fetch the updated post
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Post with id {id} not found")  # Raise an HTTPException with a 404 status code and a detail message if the post is not found
    conn.commit()  # Commit the transaction to save the changes to the database
    return {"post": post}  # Return the updated post as a JSON response

@app.delete("/posts/{id}", status_code=status.HTTP_204_NO_CONTENT)  # Set the response status code to 204 (No Content)
def delete_post(id: int):
    cursor.execute("DELETE FROM posts WHERE id = %s RETURNING *", (str(id),))  # Execute a SQL query to delete the post with the given ID and return the deleted row
    deleted_post = cursor.fetchone()  # Fetch the deleted post
    if not deleted_post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Post with id {id} not found")  # Raise an HTTPException with a 404 status code and a detail message if the post is not found
    conn.commit()  # Commit the transaction to save the changes to the database
    return Response(status_code=status.HTTP_204_NO_CONTENT)  # Return a response with a 204 status code (No Content)