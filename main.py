from fastapi import FastAPI, Query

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