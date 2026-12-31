from django.urls import path

from apps.analytics.views import DashboardOverviewView, PublicPlatformStatsView

urlpatterns = [
    path("overview/", DashboardOverviewView.as_view(), name="analytics-overview"),
    path("public-stats/", PublicPlatformStatsView.as_view(), name="analytics-public-stats"),
]
