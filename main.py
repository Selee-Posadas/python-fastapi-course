from fastapi import FastAPI, Query, Body, HTTPException
from pydantic import BaseModel, Field, field_validator, EmailStr
from typing import Optional, List, Union

app = FastAPI(title='Mini Blog')

BLOG_POSTS = [
    { 'id': 1, 'title': 'First Post', 'content': 'This is the content of the first post.'},
    { 'id': 2, 'title': 'Second Post', 'content': 'This is the content of the second post.'},
    { 'id': 3, 'title': 'Third Post', 'content': 'This is the content of the third post.'}
]

class Tag(BaseModel):
    name: str = Field(..., min_length=2, max_length=30, description='Nombre de la etiqueta')

class Author(BaseModel):
    name: str = Field(..., min_length=2, max_length=30, description='Nombre del autor')
    email: EmailStr

class PostBase(BaseModel):
    title: str
    content: Optional[str]
    tags: Optional[List[Tag]] = []
    author: Optional[Author] = None
class PostCreate(BaseModel):
    title: str = Field(
        ...,
        min_lenght=3,
        max_lenght=100,
        description='Titulo del post(min.3, max.100)',
        examples=['Mi primer post con FastApi']
    )
    content: Optional[str] = Field(
        default='Contenido No Disponible',
        min_lenght=10,
        description='Descripcion del post(min. 10 caracteres)',
        examples=['Contenido del post con FastApi']
    )
    tags: Optional[List[Tag]] = []
    author: Optional[Author]
    
    @field_validator('title')
    @classmethod
    def not_allowed_title(cls, value:str) -> str:
        if 'spam' in value.lower():
            raise ValueError('El titulo no puede contener la palabra: "spam"')
        return value

class PostUpdate(BaseModel):
    title: str
    content: Optional[str] = None
    
class PostPublic(PostBase):
    id: int
class PostSummary(BaseModel):
    id: int
    title: str


@app.get('/')
def home():
    return {'message': 'Welcome to the Mini Blog!'}

#Como quiero traer los datos
@app.get('/posts', response_model=List[PostPublic])
def list_posts(query: str | None = Query(default = None, description = 'Search query for title blog posts')):
    if query:
        results = [post for post in BLOG_POSTS if query.lower() in post['title'].lower()] #list comprehension
        # for post in BLOG_POSTS:
        #     if query.lower() in post['title'].lower():
        #         results.append(post)
        return results
        
    return BLOG_POSTS

#Que dato quiero
#path parameter
@app.get('/posts/{post_id}', response_model=Union[PostPublic, PostSummary], response_description='Post Encontrado')
def get_post(post_id: int, include_content: bool = Query(default = True, description = 'Get Post with content')):
    for post in BLOG_POSTS:
        if post['id'] == post_id:
            if not include_content:
                return {'id': post['id'], 'title': post['title']} 
            return post
    return HTTPException(status_code=404, detail='Post no encontrado')

@app.post('/posts', response_model=PostPublic, response_description='Post Creado!')
def create_post(post: PostCreate):
    new_id = (BLOG_POSTS[-1]['id'] + 1) if BLOG_POSTS else 1
    new_post = { 'id': new_id,
                'title': post.title,
                'content': post.content,
                'tags': [tag.model_dump() for tag in post.tags],
                'author': post.author.model_dump() if post.author else None
                }
    BLOG_POSTS.append(new_post)
    return new_post

@app.put('/posts/{post_id}',  response_model=PostPublic, response_description='Post Actualizado!', response_model_exclude_none=True)
def update_post(post_id: int, data: PostUpdate):
    for post in BLOG_POSTS:
        if post_id == post['id']:
            playload = data.model_dump(exclude_unset = True)
            if 'title' in playload: post['title'] = data['title']
            if 'content' in playload: post['content'] = data['content']
            return post
    raise HTTPException(status_code=404, detail='Post no encontrado')

@app.delete('/posts/{post_id}', status_code=204)
def delete_post(post_id: int):
    if not post_id:
        return {'error': 'ID requerido.'}
    for index, post in enumerate(BLOG_POSTS):
        if post_id == post['id']:
            BLOG_POSTS.pop(index)
            return
    raise HTTPException(status_code=404, detail='Post no encontrado')