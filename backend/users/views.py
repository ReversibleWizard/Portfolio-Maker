# backend/users/views.py

from rest_framework import generics
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from .models import User
from .serializers import UserSerializer

# Import actual class
from agents.social_media_agent import SocialMediaAgent

# Storage helpers
from .social_storage import (
    save_linkedin, save_github, save_leetcode,
    get_linkedin, get_github, get_leetcode
)


class UserListCreateView(generics.ListCreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer


class UserDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer


class SocialRefreshView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        force = request.query_params.get("force", "false").lower() == "true"
        agent = SocialMediaAgent()
        result = {}

        # ---------------- LINKEDIN ----------------
        if user.linkedin_url:
            cached = get_linkedin(user.id)
            if cached and not force:
                result["linkedin"] = {"cached": True, "last_updated": cached.get("last_updated")}
            else:
                data = agent.parse_linkedin(str(user.id), user.linkedin_url)
                save_linkedin(user.id, user.linkedin_url, data)
                result["linkedin"] = {"cached": False, "data": data}
        else:
            result["linkedin"] = {"skipped": "no_link"}

        # ---------------- GITHUB ----------------
        if user.github_url:
            cached = get_github(user.id)
            if cached and not force:
                result["github"] = {"cached": True, "last_updated": cached.get("last_updated")}
            else:
                data = agent.parse_github(str(user.id), user.github_url)
                save_github(user.id, user.github_url, data)
                result["github"] = {"cached": False, "data": data}
        else:
            result["github"] = {"skipped": "no_link"}

        # ---------------- LEETCODE ----------------
        if user.leetcode_url:
            cached = get_leetcode(user.id)
            if cached and not force:
                result["leetcode"] = {"cached": True, "last_updated": cached.get("last_updated")}
            else:
                username = user.leetcode_url.rstrip("/").split("/")[-1]
                data = agent.parse_leetcode(str(user.id), username)
                save_leetcode(user.id, user.leetcode_url, data)
                result["leetcode"] = {"cached": False, "data": data}
        else:
            result["leetcode"] = {"skipped": "no_link"}

        return Response(result, status=status.HTTP_200_OK)


class SocialDataView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        return Response({
            "linkedin": get_linkedin(user.id),
            "github": get_github(user.id),
            "leetcode": get_leetcode(user.id),
        }, status=status.HTTP_200_OK)
