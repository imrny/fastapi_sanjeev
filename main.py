import random
from typing import Optional

from fastapi import Body, FastAPI, HTTPException, Response, status
from pydantic import BaseModel


app = FastAPI()

class Post(BaseModel):
    title: str
    content: str
    published: bool = True
    rating: Optional[int] = None  # Optional field with a default value of None

my_posts = [{"id": 1, "title": "Post 1", "content": "Content of post 1", "published": True, "rating": 5},
            {"id": 2, "title": "Post 2", "content": "Content of post 2", "published": False, "rating": None}]

@app.get("/")
def read_root():
    return {"Hello": "World"}

@app.get("/posts")
def get_posts():
    return {"posts": my_posts}

@app.get("/posts/{id}")
def get_post(id: int, response: Response):
    post = next((post for post in my_posts if post["id"] == id), None)  # Find the post with the given ID. next() returns the first matching post or None if no match is found.
    if post is None:
        #response.status_code = 404  # Set the response status code to 404 (Not Found)
        #response.status_code = status.HTTP_404_NOT_FOUND  # Set the response status code to 404 (Not Found) using the status module
        #return {"error": "Post not found"}  # Return an error message if the post is not found
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")  # Raise an HTTPException with a 404 status code and a detail message
    return {"post": post}  # Return the found post

@app.post("/posts", status_code=status.HTTP_201_CREATED)  # Set the response status code to 201 (Created)
#def create_post(payload: dict = Body(...)):    # Extract the payload from the request body
def create_post(post: Post):    # post is an instance of the Post model, which will automatically validate the incoming data and post is a dictionary-like object that contains the data sent in the request body.
    #print(post)
    #print(post.model_dump())  # Convert the Pydantic model instance to a dictionary
    new_post = post.model_dump()  # Convert the Pydantic model instance to a dictionary
    #new_post["id"] = len(my_posts) + 1  # Assign a new ID to the post
    #new_post["id"] = random.randint(1, 1000000)  # Assign a random ID to the post
    new_post["id"] = random.randrange(1, 1000000)  # Assign a random ID to the post
    my_posts.append(new_post)  # Append the new post to the list of posts
    return {"message": "Post created successfully", "post": new_post}

@app.put("/posts/{id}")
def update_post(id: int, updated_post: Post):
    index = next((i for i, post in enumerate(my_posts) if post["id"] == id), None)  # Find the index of the post with the given ID. next() returns the first matching index or None if no match is found.
    if index is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")  # Raise an HTTPException with a 404 status code and a detail message if the post is not found
    my_posts[index] = updated_post.model_dump()  # Update the post at the found index with the new data
    my_posts[index]["id"] = id  # Ensure the ID remains unchanged
    return {"message": "Post updated successfully", "post": my_posts[index]}  # Return a success message and the updated post

@app.delete("/posts/{id}", status_code=status.HTTP_204_NO_CONTENT)  # Set the response status code to 204 (No Content)
def delete_post(id: int):
    index = next((i for i, post in enumerate(my_posts) if post["id"] == id), None)  # Find the index of the post with the given ID. next() returns the first matching index or None if no match is found.
    if index is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")  # Raise an HTTPException with a 404 status code and a detail message if the post is not found
    my_posts.pop(index)  # Remove the post from the list of posts
    return Response(status_code=status.HTTP_204_NO_CONTENT)  # Return a response with a 204 status code (No Content)