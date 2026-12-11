"""
URL configuration for smartstock project.
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),

    path('', include('accounts.urls')),
    path('', include('products.urls')),
    path('customer/', include('customers.urls')),
    path('purchase/', include('purchases.urls')),
    path('sale/', include('sales.urls')),
    path('supplier/', include('suppliers.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
