from django.urls import path
from . import views

urlpatterns = [
    # Resume part
    path("process-resume/", views.ResumeProcessView.as_view(), name="process-resume"),

    # Social Agent
    path("fetch-social/", views.SocialMediaFetchView.as_view(), name="fetch-social"),

    # Profile Combiner Agent
    path("combine-profile/", views.ProfileCombineAgentView.as_view(), name="combine-profile"),

    # Designer Agent
    path("design-profile/", views.DesignerAgentView.as_view(), name="design-profile"),

    # Coding Agent
    path("coding/", views.CodingAgentView.as_view(), name="coding-agent"),

    # Chat Review Agent
    path("chat/", views.ChatAgentView.as_view(), name="chat-agent"),

    # Review Agent
    path("review/", views.CorrectionAgentView.as_view(), name="review-agent"),

    # Generic Task System
    path("tasks/", views.AgentTaskCreateView.as_view(), name="agent-task-create"),
    path("tasks/<str:pk>/", views.AgentTaskDetailView.as_view(), name="agent-task-detail"),

    # Overall  Orchestrator
    path("pipeline/", views.PipelineOrchestratorView.as_view(), name="pipeline"),
]