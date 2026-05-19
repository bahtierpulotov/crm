from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenVerifyView,
)
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)
from drf_spectacular.utils import extend_schema

TokenObtainPairView = extend_schema(tags=['🔐 Auth'])(TokenObtainPairView)
TokenRefreshView    = extend_schema(tags=['🔐 Auth'])(TokenRefreshView)
TokenVerifyView     = extend_schema(tags=['🔐 Auth'])(TokenVerifyView)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/token/verify/', TokenVerifyView.as_view(), name='token_verify'),
    path('api/', include('apps.users.urls')),
    path('api/', include('apps.courses.urls')),
    path('api/', include('apps.grades.urls')),
    path('api/', include('apps.payments.urls')),
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)





# ## EduTrack CRM — Қисмҳои API

# ---

# ### 🔐 Auth

# Воридшавӣ ва баромадан аз система. Register, Login, Logout, Token refresh.

# ---

# ### 📚 Courses

# Идоракунии курсҳо. Эҷод, дидан, таҳрир ва нест кардан. Масалан: “English A1”, “Python Basic”.

# ---

# ### 📝 Daily Grades

# Баҳои ҳаррӯза. Муаллим ҳар рӯз ба донишҷӯ ҳузур (0/1) ва баҳои вазифаи хонагӣ (0-5) мегузорад.

# ---

# ### 💰 Payments

# Пардохтҳо. Назорати пардохти донишҷӯ барои курс — пардохт шудааст ё не.

# ---

# ### 📈 Reports

# Ҳисоботҳо. 3 намуди ҳисоботи тайёр:

# * Пешрафти донишҷӯ
# * Натиҷаҳои курс
# * Пардохтҳои нопардохташуда

# ---

# ### 🎒 Student Courses

# Сабти донишҷӯ ба курс. Муайян мекунад ки кадом донишҷӯ дар кадом курс таҳсил мекунад — ҷадвали пайвасткунанда.

# ---

# ### 🎓 Students

# Идоракунии донишҷӯён. Эҷод, дидан, таҳрир ва нест кардан.

# ---

# ### 👨‍🏫 Teachers

# Идоракунии муаллимон. Эҷод, дидан, таҳрир ва нест кардан.

# ---

# ### 📊 Weekly Exams

# Баҳои имтиҳонҳои ҳафтаина. Муаллим ҳар ҳафта ба донишҷӯ баҳои имтиҳон (0-70) мегузорад.

# ---

# ### 🏆 Weekly Summaries

# Хулосаи ҳафтаина. Ҳар ҳафта автоматикӣ ҳисоб карда мешавад — баҳои ҳаррӯза + имтиҳон + бонус = натиҷаи ниҳоӣ ва баҳои ҳарфӣ (A/B/C/D/F).

# ---

# ### Мантиқи умумӣ:

# ```text
# Teacher + Student сохта мешавад
#         ↓
#      Course сохта мешавад
#         ↓
#  Student → ба Course сабт мешавад
#         ↓
#  Ҳар рӯз Daily Grade гузошта мешавад
#         ↓
#  Дар охири ҳафта Weekly Exam гузошта мешавад
#         ↓
#  Weekly Summary автоматикӣ ҳисоб мешавад
#         ↓
#  Payment сохта шуда назорат карда мешавад
# ```
