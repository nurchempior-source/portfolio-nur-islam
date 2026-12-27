
from .models import (
    Profile,
    Article,
    Comment,
    Like,
    Follow,
    Notification,
    Message
)

from django.contrib.auth.models import User
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.db.models import Q


def home(request):
    articles = Article.objects.all().order_by('-created_at')

    unread_notifications_count = 0

    if request.user.is_authenticated:
        unread_notifications_count = Notification.objects.filter(
            recipient=request.user,
            is_read=False
        ).count()

    if request.method == 'POST':
        if not request.user.is_authenticated:
            return redirect('login')

        article_id = request.POST.get('article_id')
        comment_text = request.POST.get('comment', '').strip()

        article = get_object_or_404(Article, id=article_id)

        if comment_text:
            Comment.objects.create(
                article=article,
                author=request.user,
                text=comment_text
            )

            if article.author != request.user:
                Notification.objects.create(
                    recipient=article.author,
                    sender=request.user,
                    notification_type='comment',
                    article=article
                )

        return redirect('home')

    for article in articles:
        article.user_liked = (
            request.user.is_authenticated
            and article.likes.filter(user=request.user).exists()
        )

    return render(
        request,
        'blog/home.html',
        {
            'articles': articles,
            'unread_notifications_count': unread_notifications_count
        }
    )


def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()
            Profile.objects.get_or_create(user=user)
            login(request, user)
            return redirect('home')
    else:
        form = UserCreationForm()

    return render(request, 'blog/register.html', {'form': form})


def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            login(request, form.get_user())
            return redirect('home')
    else:
        form = AuthenticationForm()

    return render(request, 'blog/login.html', {'form': form})


def user_logout(request):
    logout(request)
    return redirect('home')


@login_required
def create_article(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        content = request.POST.get('content', '').strip()

        image = request.FILES.get('image')
        video = request.FILES.get('video')

        if title and content:
            Article.objects.create(
                title=title,
                content=content,
                image=image,
                video=video,
                author=request.user
            )
            return redirect('home')

    return render(request, 'blog/create_article.html')


@login_required
def edit_article(request, article_id):
    article = get_object_or_404(
        Article,
        id=article_id,
        author=request.user
    )

    if request.method == 'POST':
        title = request.POST.get('title')
        content = request.POST.get('content')

        if title and content:
            article.title = title
            article.content = content
            article.save()
            return redirect('home')

    return render(
        request,
        'blog/edit_article.html',
        {'article': article}
    )


@login_required
def delete_article(request, article_id):
    article = get_object_or_404(
        Article,
        id=article_id,
        author=request.user
    )

    if request.method == 'POST':
        article.delete()
        return redirect('home')

    return render(
        request,
        'blog/delete_article.html',
        {'article': article}
    )


@login_required
def profile(request):
    articles = Article.objects.filter(
        author=request.user
    ).order_by('-created_at')

    followers_count = Follow.objects.filter(
        following=request.user
    ).count()

    following_count = Follow.objects.filter(
        follower=request.user
    ).count()

    return render(
        request,
        'blog/profile.html',
        {
            'articles': articles,
            'followers_count': followers_count,
            'following_count': following_count,
        }
    )


@login_required
def edit_profile(request):
    profile, created = Profile.objects.get_or_create(
        user=request.user
    )

    error = ''

    if request.method == 'POST':
        new_username = request.POST.get('username', '').strip()
        new_name = request.POST.get('first_name', '').strip()

        if not new_username:
            error = 'Введите логин.'

        elif User.objects.filter(
            username=new_username
        ).exclude(pk=request.user.pk).exists():
            error = 'Такой логин уже занят.'

        else:
            request.user.username = new_username
            request.user.first_name = new_name

            request.user.save(
                update_fields=['username', 'first_name']
            )

            if 'avatar' in request.FILES:
                profile.avatar = request.FILES['avatar']
                profile.save()

            return redirect('profile')

    return render(
        request,
        'blog/edit_profile.html',
        {
            'profile': profile,
            'error': error
        }
    )


@login_required
def like_article(request, article_id):
    article = get_object_or_404(Article, id=article_id)

    if request.method == 'POST':
        like = Like.objects.filter(
            article=article,
            user=request.user
        )

        if like.exists():
            like.delete()
        else:
            Like.objects.create(
                article=article,
                user=request.user
            )

            if article.author != request.user:
                Notification.objects.create(
                    recipient=article.author,
                    sender=request.user,
                    notification_type='like',
                    article=article
                )

    return redirect('home')


@login_required
def follow_user(request, user_id):
    target_user = get_object_or_404(User, id=user_id)

    if request.method == 'POST' and request.user != target_user:
        follow = Follow.objects.filter(
            follower=request.user,
            following=target_user
        )

        if follow.exists():
            follow.delete()
        else:
            Follow.objects.create(
                follower=request.user,
                following=target_user
            )

            Notification.objects.create(
                recipient=target_user,
                sender=request.user,
                notification_type='follow'
            )

    return redirect('user_profile', user_id=target_user.id)


@login_required
def user_profile(request, user_id):
    profile_user = get_object_or_404(User, id=user_id)

    articles = Article.objects.filter(
        author=profile_user
    ).order_by('-created_at')

    followers_count = Follow.objects.filter(
        following=profile_user
    ).count()

    following_count = Follow.objects.filter(
        follower=profile_user
    ).count()

    is_following = Follow.objects.filter(
        follower=request.user,
        following=profile_user
    ).exists()

    return render(
        request,
        'blog/user_profile.html',
        {
            'profile_user': profile_user,
            'articles': articles,
            'followers_count': followers_count,
            'following_count': following_count,
            'is_following': is_following,
        }
    )


@login_required
def followers_list(request, user_id):
    profile_user = get_object_or_404(User, id=user_id)

    follows = Follow.objects.filter(
        following=profile_user
    ).select_related('follower')

    return render(
        request,
        'blog/follow_list.html',
        {
            'profile_user': profile_user,
            'follows': follows,
            'list_title': 'Подписчики'
        }
    )


@login_required
def following_list(request, user_id):
    profile_user = get_object_or_404(User, id=user_id)

    follows = Follow.objects.filter(
        follower=profile_user
    ).select_related('following')

    return render(
        request,
        'blog/follow_list.html',
        {
            'profile_user': profile_user,
            'follows': follows,
            'list_title': 'Подписки'
        }
    )


@login_required
def notifications(request):
    notifications_list = Notification.objects.filter(
        recipient=request.user
    ).select_related('sender', 'article')

    notifications_list.filter(
        is_read=False
    ).update(is_read=True)

    return render(
        request,
        'blog/notifications.html',
        {
            'notifications': notifications_list
        }
    )


@login_required
def messages_list(request):
    all_messages = Message.objects.filter(
        Q(sender=request.user) | Q(recipient=request.user)
    ).select_related(
        'sender',
        'recipient'
    ).order_by('-created_at')

    conversations = []
    seen_users = set()

    for message in all_messages:
        if message.sender == request.user:
            other_user = message.recipient
        else:
            other_user = message.sender

        if other_user.id not in seen_users:
            seen_users.add(other_user.id)

            unread_count = Message.objects.filter(
                sender=other_user,
                recipient=request.user,
                is_read=False
            ).count()

            conversations.append({
                'user': other_user,
                'last_message': message,
                'unread_count': unread_count
            })

    return render(
        request,
        'blog/messages_list.html',
        {'conversations': conversations}
    )


@login_required
def dialog(request, user_id):
    other_user = get_object_or_404(User, id=user_id)

    if other_user == request.user:
        return redirect('messages_list')

    if request.method == 'POST':
        text = request.POST.get('text', '').strip()

        if text:
            Message.objects.create(
                sender=request.user,
                recipient=other_user,
                text=text
            )

        return redirect('dialog', user_id=other_user.id)

    messages = Message.objects.filter(
        Q(sender=request.user, recipient=other_user) |
        Q(sender=other_user, recipient=request.user)
    ).select_related(
        'sender',
        'recipient'
    ).order_by('created_at')

    Message.objects.filter(
        sender=other_user,
        recipient=request.user,
        is_read=False
    ).update(is_read=True)

    return render(
        request,
        'blog/dialog.html',
        {
            'other_user': other_user,
            'messages': messages
        }
    )


@login_required
def search_users(request):
    query = request.GET.get('q', '').strip()

    users = User.objects.none()

    if query:
        users = User.objects.filter(
            Q(username__icontains=query) |
            Q(first_name__icontains=query)
        ).exclude(
            id=request.user.id
        ).select_related('profile').order_by('username')

    return render(
        request,
        'blog/search_users.html',
        {
            'users': users,
            'query': query
        }
    )

