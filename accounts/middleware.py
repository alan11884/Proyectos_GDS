class DisableClientCacheMiddleware:
    """
    Middleware que desactiva el almacenamiento en caché del navegador (BFCache / disk cache)
    en páginas dinámicas y sesiones autenticadas.
    
    Garantiza que al pulsar el botón 'Atrás' del navegador tras cerrar sesión,
    el navegador no muestre la pantalla anterior desde memoria caché, sino que
    fuerce una petición al servidor, el cual redirige a /login/ al no haber sesión activa.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        path = request.path_info
        if not path.startswith(('/static/', '/media/')):
            response['Cache-Control'] = 'no-cache, no-store, must-revalidate, private, max-age=0'
            response['Pragma'] = 'no-cache'
            response['Expires'] = '0'
        return response
