# Third party modules
from celery import shared_task

# Django modules
from django.core.mail import send_mail

# Project modules
from apps.blog.constants import NEW_COMMENT_MESSAGE, NEW_COMMENT_SUBJECT
from apps.blog.models import Comment


@shared_task
def send_new_comment_email(comment_id: int) -> None:
    """Send an email to the author of the post about a new comment."""
    comment: Comment | None = (
        Comment.objects.select_related("post__author", "author").filter(pk=comment_id).first()
    )
    if comment is None:
        return

    send_mail(
        subject=NEW_COMMENT_SUBJECT.format(title=comment.post.title),
        message=NEW_COMMENT_MESSAGE.format(
            first_name=comment.author.first_name,
            last_name=comment.author.last_name,
            body=comment.body,
        ),
        from_email=None,
        recipient_list=[comment.post.author.email],
    )
