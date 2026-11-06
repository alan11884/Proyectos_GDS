from dashboard.models import Notification


def notifications(request):
    if not getattr(request, 'user', None) or not request.user.is_authenticated:
        return {}

    unread = Notification.objects.filter(recipient=request.user, read_at__isnull=True)
    return {
        'gds_unread_notifications_count': unread.count(),
        'gds_recent_notifications': unread[:6],
    }

