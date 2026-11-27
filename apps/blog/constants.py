"""Constants for the blog app."""

CATEGORY_NAME_MAX_LENGTH: int = 100
TAG_NAME_MAX_LENGTH: int = 50
POST_TITLE_MAX_LENGTH: int = 200
POST_STATUS_MAX_LENGTH: int = 20

# Length of the slug field (SlugField default is 50, titles can be longer).
POST_SLUG_MAX_LENGTH: int = 220

# Suffix pattern for duplicate slugs: my-post, my-post-2, my-post-3 ...
SLUG_SUFFIX_TEMPLATE: str = "{slug}-{number}"
FIRST_SLUG_SUFFIX: int = 2

# How many characters of a comment are shown in __str__.
COMMENT_PREVIEW_LENGTH: int = 30

# API: posts per page.
POST_PAGE_SIZE: int = 10

# API: cache of categories and tags (in seconds) and the cache keys.
CACHE_TIMEOUT: int = 10 * 60
CATEGORIES_CACHE_KEY: str = "categories"
TAGS_CACHES_KEY: str = "tags"

# Email about a new comment.
NEW_COMMENT_SUBJECT: str = 'New comment on "{title}"'
NEW_COMMENT_MESSAGE: str = "{first_name} {last_name} wrote:\n\n{body}"
