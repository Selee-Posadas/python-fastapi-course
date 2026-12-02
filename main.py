from fastapi import FastAPI, Query, Body, HTTPException, Path
from pydantic import BaseModel, Field, field_validator, EmailStr
from typing import Optional, List, Union, Literal

app = FastAPI(title='Mini Blog')

BLOG_POSTS = [
    {"id": 1, "title": "Hola desde FastAPI",
        "content": "Mi primer post con FastAPI"},
    {"id": 2, "title": "Mi segundo Post con FastAPI",
        "content": "Mi segundo post con FastAPI blablabla"},
    {"id": 3, "title": "Django vs FastAPI",
        "content": "FastAPI es más rápido por x razones",
        "tags": [
            {"name": "Python"},
            {"name": "fastapi"},
            {"name": "Django"}
        ]},
    {"id": 4, "title": "Hola desde FastAPI",
        "content": "Mi primer post con FastAPI"},
    {"id": 5, "title": "Mi segundo Post con FastAPI",
        "content": "Mi segundo post con FastAPI blablabla"},
    {"id": 6, "title": "Django vs FastAPI",
        "content": "FastAPI es más rápido por x razones"},
    {"id": 7, "title": "Hola desde FastAPI",
        "content": "Mi primer post con FastAPI"},
    {"id": 8, "title": "Mi segundo Post con FastAPI",
        "content": "Mi segundo post con FastAPI blablabla"},
    {"id": 9, "title": "Django vs FastAPI",
        "content": "FastAPI es más rápido por x razones"},
    {"id": 10, "title": "Hola desde FastAPI",
        "content": "Mi primer post con FastAPI"},
    {"id": 11, "title": "Mi segundo Post con FastAPI",
        "content": "Mi segundo post con FastAPI blablabla"},
    {"id": 12, "title": "Django vs FastAPI",
        "content": "FastAPI es más rápido por x razones",
        "tags": [
            {"name": "Python"},
            {"name": "fastapi"},
            {"name": "Django"}
        ]},
    {"id": 13, "title": "Hola desde FastAPI",
        "content": "Mi primer post con FastAPI"},
    {"id": 14, "title": "Mi segundo Post con FastAPI",
        "content": "Mi segundo post con FastAPI blablabla"},
    {"id": 15, "title": "Django vs FastAPI",
        "content": "FastAPI es más rápido por x razones",
        "tags": [
            {"name": "Python"},
            {"name": "fastapi"},
            {"name": "Django"}
        ]},
]

class Tag(BaseModel):
    name: str = Field(..., min_length=2, max_length=30,
                      description='Nombre de la etiqueta')


class Author(BaseModel):
    name: str = Field(..., min_length=2, max_length=30,
                      description='Nombre del autor')
    email: EmailStr


class PostBase(BaseModel):
    title: str
    content: Optional[str]
    tags: Optional[List[Tag]] = Field(default_factory=list)  # []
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
    tags: Optional[List[Tag]] = Field(default_factory=list)
    author: Optional[Author]

    @field_validator('title')
    @classmethod
    def not_allowed_title(cls, value: str) -> str:
        if 'spam' in value.lower():
            raise ValueError('El titulo no puede contener la palabra: "spam"')
        return value


class PostUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=3, max_length=100)
    content: Optional[str] = None


class PostPublic(PostBase):
    id: int


class PostSummary(BaseModel):
    id: int
    title: str


class PaginatedPost(BaseModel):
    page: int
    per_page: int
    total: int
    total_pages: int
    has_prev: bool
    has_next: bool
    order_by: Literal['id', 'title']
    direction: Literal['asc', 'desc']
    search: Optional[str] = None
    items: List[PostPublic]


@app.get('/')
def home():
    return {'message': 'Welcome to the Mini Blog!'}

# Como quiero traer los datos


@app.get('/posts', response_model=PaginatedPost)
def list_posts(query: Optional[str] = Query(
    default=None,
    description='Search query for title blog posts',
    alias='search',
    min_length=3,
    max_length=50,
    pattern=r"^[\w\sáéíóúÁÉÍÓÚüÜ-]+$"
),
    per_page: int = Query(
        10, ge=1, le=50, description='Numeros de resultados de (1-50).'
),
    page: int = Query(
        1, ge=1, description='Numero de Pagina.'
),
    order_by: Literal['id', 'title'] = Query(
        'id', description='Campo de orden.'
),
    direction: Literal['asc', 'desc'] = Query(
        'asc', description='Direccion de orden.'
)
):
    results = BLOG_POSTS
    if query:
        results = [post for post in results if query.lower(
        ) in post['title'].lower()]  # list comprehension

    total = len(results)
    total_pages = (total // per_page) if total > 0 else 0

    if total_pages == 0:
        current_page = 1
    else:
        current_page = min(page, total_pages)

    results = sorted(
        results, key=lambda post: post[order_by], reverse=(direction == 'desc'))

    if total_pages == 0:
        items = []
    else:
        start = (current_page - 1) * per_page
        items = results[start: start + per_page]

    has_prev = current_page > 1
    has_next = current_page < total_pages if total_pages > 0 else False

    return PaginatedPost(
        page=current_page,
        per_page=per_page,
        total=total,
        total_pages=total_pages,
        has_prev=has_prev,
        has_next=has_next,
        order_by=order_by,
        direction=direction,
        search=query,
        items=items
    )


@app.get('/posts/by-tags', response_model=List[PostPublic])
def filter_by_tags(
    tags: List[str] = Query(
        ...,
        min_length=2,
        description='Una o mas etiquetas'
    )
):
    tags_lower = [tag.lower() for tag in tags]
    return [
        post for post in BLOG_POSTS if any(tag['name'].lower() in tags_lower for tag in post.get('tags', []))
    ]


@app.get('/posts/{post_id}', response_model=Union[PostPublic, PostSummary], response_description='Post Encontrado')
def get_post(post_id: int = Path(
    ...,
    ge=1,
    title='ID del post',
    description='Identificador del post. Debe ser mayor a 1',
    example=1
), include_content: bool = Query(
    default=True, description='Get Post with content'
)):
    for post in BLOG_POSTS:
        if post['id'] == post_id:
            if not include_content:
                return {'id': post['id'], 'title': post['title']}
            return post
    return HTTPException(status_code=404, detail='Post no encontrado')


@app.post('/posts', response_model=PostPublic, response_description='Post Creado!')
def create_post(post: PostCreate):
    new_id = (BLOG_POSTS[-1]['id'] + 1) if BLOG_POSTS else 1
    new_post = {'id': new_id,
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
            playload = data.model_dump(exclude_unset=True)
            if 'title' in playload:
                post['title'] = data['title']
            if 'content' in playload:
                post['content'] = data['content']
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
