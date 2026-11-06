from django.db.models import Q
import re
import unicodedata
import logging

from accounts.models import CustomUser
from dashboard.models import Notification


logger = logging.getLogger(__name__)


def _expand_name_values(values):
    expanded = []
    for value in values:
        if not value:
            continue
        if isinstance(value, (list, tuple, set)):
            expanded.extend(value)
            continue
        text = str(value).strip()
        if not text:
            continue
        if text.startswith('['):
            try:
                import json
                decoded = json.loads(text)
                if isinstance(decoded, list):
                    expanded.extend(decoded)
                    continue
            except (TypeError, ValueError):
                pass
        expanded.extend(part.strip() for part in text.split(',') if part.strip())
    return expanded


def _unique_users(users):
    seen = set()
    result = []
    for user in users:
        if not user or not getattr(user, 'pk', None) or user.pk in seen:
            continue
        seen.add(user.pk)
        result.append(user)
    return result


def users_by_role(*roles):
    return list(CustomUser.objects.filter(role__in=roles, is_active=True))


def users_by_names(*names):
    clean_names = _expand_name_values(names)
    if not clean_names:
        return []
    query = Q()
    for name in clean_names:
        query |= Q(name__iexact=name) | Q(username__iexact=name) | Q(email__iexact=name)
    matched = list(CustomUser.objects.filter(query, is_active=True))
    if len(matched) == len(clean_names):
        return matched

    # El selector visual trabaja con nombres, y algunos registros antiguos
    # pueden conservar espacios dobles o diferencias de acentuación. Completa
    # la búsqueda comparando una versión normalizada sin alterar lo guardado.
    def normalized(value):
        value = unicodedata.normalize('NFKD', str(value or ''))
        value = ''.join(char for char in value if not unicodedata.combining(char))
        return re.sub(r'\s+', ' ', value).strip().casefold()

    wanted = {normalized(value) for value in clean_names}
    found_ids = {user.pk for user in matched}
    for user in CustomUser.objects.filter(is_active=True):
        candidates = (user.name, user.username, user.email)
        if any(normalized(candidate) in wanted for candidate in candidates):
            found_ids.add(user.pk)

    return list(CustomUser.objects.filter(pk__in=found_ids, is_active=True))


def survey_people(survey):
    return users_by_names(
        survey.proyectista,
        survey.elaboro_proyectista,
        survey.elaboro_nombre,
        survey.tecnico_nombre,
        survey.cotizador_nombre,
        getattr(survey, 'soporte_nombre', None),
    )


def report_people(report):
    return users_by_names(
        report.tecnicos,
        report.proyectista,
        report.cotizado_por,
        report.validado_por,
    )


def admins_and(users):
    return _unique_users(list(users_by_role('admin', 'admin_ventas')) + list(users))


def all_active_users():
    return list(CustomUser.objects.filter(is_active=True))


def notify_users(users, *, title, body='', link_url='', level=Notification.LEVEL_INFO,
                 category='', target_type='', target_id=None, actor=None, exclude_actor=False):
    recipients = _unique_users(list(users))
    if exclude_actor and getattr(actor, 'is_authenticated', False):
        recipients = [user for user in recipients if user.pk != actor.pk]
    created = []
    for recipient in recipients:
        try:
            created.append(Notification.objects.create(
                recipient=recipient,
                actor=actor if getattr(actor, 'is_authenticated', False) else None,
                title=title,
                body=body,
                link_url=link_url,
                level=level,
                category=category,
                target_type=target_type,
                target_id=target_id,
            ))
        except Exception:
            logger.exception(
                'No se pudo crear la notificación para el usuario %s',
                getattr(recipient, 'pk', None),
            )
    return created


def notify_roles(roles, **kwargs):
    return notify_users(users_by_role(*roles), **kwargs)
