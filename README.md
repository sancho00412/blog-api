# Blog API

A blog REST API built with Django and Django REST Framework.

## ERD

![ERD](docs/erd.png)

- **User** — custom user, logs in with `email` (no `username`).
- **Category** — one category has many posts. If a category is deleted, posts stay (`SET_NULL`).
- **Tag** — many-to-many with posts.
- **Post** — has an author, a category, tags and a status (`draft` / `published`).
- **Comment** — belongs to a post and an author.

## Project structure

```
manage.py
requirements/        base.txt, dev.txt, prod.txt
logs/                log files (ignored by git)
docs/                erd.png
apps/
    auths/           custom User model, JWT authentication
    blog/            Category, Tag, Post, Comment
settings/
    .env             secrets (not in git, copy from .env.example)
    conf.py          reads .env with python-decouple
    base.py          shared settings
    urls.py, wsgi.py, asgi.py
    env/
        local.py     DEBUG=True, SQLite
        prod.py      DEBUG=False, PostgreSQL
```

`manage.py` reads `BLOG_ENV_ID` from `settings/.env` and uses `settings.env.local` or `settings.env.prod`.

Load order: `manage.py → settings/env/local.py → settings/base.py → settings/conf.py → settings/.env`.

## Setup

```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements/dev.txt

cp settings/.env.example settings/.env   # Windows: copy settings\.env.example settings\.env

python manage.py makemigrations auths blog
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Admin: http://127.0.0.1:8000/admin/

## Environment variables

All variables have the `BLOG_` prefix.

| Variable | Description |
|---|---|
| `BLOG_ENV_ID` | `local` or `prod` |
| `BLOG_SECRET_KEY` | Django secret key |
| `BLOG_POSTGRES_DB`, `BLOG_POSTGRES_USER`, `BLOG_POSTGRES_PASSWORD`, `BLOG_POSTGRES_HOST`, `BLOG_POSTGRES_PORT` | PostgreSQL (prod only) |

## JWT authentication

| Method | URL | Description |
|---|---|---|
| POST | `/api/auth/token/` | Get `access` and `refresh` tokens (`email`, `password`) |
| POST | `/api/auth/token/refresh/` | Get a new `access` token |
| POST | `/api/auth/token/verify/` | Check a token |

Use the token in the header: `Authorization: Bearer <access>`.

## Linter

```bash
ruff check .
```
## Seeding
'python manage.py seed --users 20 --posts 100 --comments 500'
Use '--clear' to delete old data first. Password for all seed users: 'seedpass123'

## Admin

The admin uses Django Unfold: http://127.0.0.1:8000/admin/

> Note: Part 2 (Admin) was submitted after the HW2 deadline. Part 1 (Seed) was on time.

| Dashboard | Post list with filters |
|---|---|
![Dashboard](docs/screenshots/dashboard.png) | ![Post list](docs/screenshots/post_list.png) |

| Post edit page | User list |
|---|---|
| ![Post edit](docs/screenshots/post_edit.png) | ![User list](docs/screenshots/user_list.png) |

## Queries
'apps/blog/queries.py' has 50 ORM queries. Run them with:
 
 ```
 python manage.py queries
 # all read queries (40-44 are skipped, they change data)

 python manage.py queries --number 31
 # only query 31
 python manage.py queries --number 6 --sql

 # also print the SQL

```
Example
```
$ python manage.py queries --number 31
#31 categories_with_post_count - 1 SQL query
  Career {'post_count': 14}
  Python {'post_count': 14}
  Databases {'post_count': 13}
  DevOps {'post_count': 13}
  Frontend {'post_count': 13}
  (8 rows)
```

After queries 40-44 run 'python manage.py seed --clear' to get fresh data.

### Screenshots

Run one query
![Query 31](docs/screenshots/queries_number.png)

Show the SQL
![Query 6 with SQL](docs/screenshots/queries_sql.png)

A number that does not exist gives an error:
![Error](docs/screenshots/queries_error.png)

## API
Base URLs: `/api/auths/v1/` and `/api/blog/v1/`.

| Method | URL | Auth | Description |
|---|---|---|---|
| POST | `/api/auths/v1/users/register` | No | Register a new user |
| POST | `/api/auths/v1/users/login` | No | Log in, tokens come in headers |
| POST | `/api/auths/v1/token/refresh` | No | Get a new access token |
| GET | `/api/auths/v1/users/me` | Yes | My profile |
| PATCH | `/api/auths/v1/users/me` | Yes | Update my profile (email can not change) |
| GET | `/api/blog/v1/categories` | No | All categories (cached) |
| GET | `/api/blog/v1/tags` | No | All tags (cached) |
| GET | `/api/blog/v1/posts` | No | Published posts, 10 per page (`?category=<slug>`,`?page=2`) |
| GET | `/api/blog/v1/posts/<id>` | No | One post |
| POST | `/api/blog/v1/posts` | Yes | Create a post |
| PATCH | `/api/blog/v1/posts/<id>` | Author | Update a post |
| DELETE | `/api/blog/v1/posts<id>` | Author or staff | Delete a post |
| GET | `/api/blog/v1/posts/<id>/comments` | No | Comments of a post |
| POST | `/api/blog/v1/posts/<id>/comments` | Yes | Add a comment |

### How to get a token

1. Send `POST /api/auths/v1/users/login` with `email` and `password`
2. Copy the `X-Access-Token` header from the response (it lives 15 minutes)
3. Send it in every request: `Authorization: Bearer <token>`.
4. When it expires, send `X-Refresh-Token` (lives 1 day) to `/api/auths/v1/token/refesh`.

### Postman

Import the collection: [docs/blog-api.postman_collection.json](docs/blog-api.postman_collection.json)

### Screenshots for HW4
![register](docs/screenshots_hw4/register.png)
![login](docs/screenshots_hw4/login.png)
![token refresh](docs/screenshots_hw4/token_refresh.png)
![Me](docs/screenshots_hw4/me.png)
![Updete me](docs/screenshots_hw4/update_me.png)
![Categories](docs/screenshots_hw4/Categories.png)
![Tags](docs/screenshots_hw4/Tags.png)
![Posts list](docs/screenshots_hw4/post_list.png)
![One post](docs/screenshots_hw4/one_post.png)
![Create post](docs/screenshots_hw4/create_post.png)
![Update post](docs/screenshots_hw4/update_post.png)
![Delete post](docs/screenshots_hw4/delete_post.png)
![Post comments](docs/screenshots_hw4/post_comments.png)
![Add comments](docs/screenshots_hw4/add_comments.png)

![](docs/screenshots_hw4/)

## Redis and Celery

1. Start Redis in Docker:
```bash
docker run -d --name blog-redis -p 6379:6379 redis:7
```
2. Set `BLOG_REDIS_URL=redis://localhost:6379/0` in `settings/.env`.
3. Start the Celery worker (in a second terminal):
```bash
celery -A settings worker --loglevel=info --pool=solo
```

-Redis is used for cache (categories and tags, 10 minutes) and as the Celery broker.
-When somebody comments on a post, Celery sends an email to the post author.
In local mode the email is printed in the Celery terminal (console backend).