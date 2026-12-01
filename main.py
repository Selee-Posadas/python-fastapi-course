from fastapi import FastAPI, Query, Body, HTTPException

app = FastAPI(title='Mini Blog')

BLOG_POSTS = [
    { 'id': 1, 'title': 'First Post', 'content': 'This is the content of the first post.'},
    { 'id': 2, 'title': 'Second Post', 'content': 'This is the content of the second post.'},
    { 'id': 3, 'title': 'Third Post', 'content': 'This is the content of the third post.'}
]

@app.get('/')
def home():
    return {'message': 'Welcome to the Mini Blog!'}

#Como quiero traer los datos
@app.get('/posts')
def list_posts(query: str | None = Query(default = None, description = 'Search query for title blog posts')):
    if query:
        results = [post for post in BLOG_POSTS if query.lower() in post['title'].lower()] #list comprehension
        # for post in BLOG_POSTS:
        #     if query.lower() in post['title'].lower():
        #         results.append(post)
        return {'data': results, 'query': query}
        
    return {'data': BLOG_POSTS}

#Que dato quiero
#path parameter
@app.get('/posts/{post_id}')
def get_post(post_id: int, include_content: bool = Query(default = True, description = 'Get Post with content')):
    for post in BLOG_POSTS:
        if post['id'] == post_id:
            if not include_content:
                return {'id': post['id'], 'title': post['title']} 
            return {'data': post}
    return {'error': 'Post no encontrado'}

@app.post('/posts')
def create_post(post: dict = Body(...)):
    if 'title' not in post or 'content' not in post:
        return {'error': 'Title y Content son requeridos.'}
    if not str(post['title']).strip():
        return {'error': 'El titulo no puede estar vacio.'}
    
    new_id = (BLOG_POSTS[-1]['id'] + 1) if BLOG_POSTS else 1
    new_post = { 'id': new_id, 'title': post['title'], 'content': post['content']}
    BLOG_POSTS.append(new_post)
    return {'message': 'Post creado!', 'data': new_post}

@app.put('/posts/{post_id}')
def update_post(post_id: int, data: dict = Body(...)):
    if not post_id:
        return {'error': 'ID requerido.'}
    for post in BLOG_POSTS:
        if post_id == post['id']:
            if 'title' in data: 
                post['title'] = data['title']
            if 'content' in data: 
                post['content'] = data['content']
            return {'message': 'Post actualizado!', 'data': post}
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