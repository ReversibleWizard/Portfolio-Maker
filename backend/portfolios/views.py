from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from .models import Portfolio
from bson import ObjectId


class PortfolioListCreateView(APIView):
    """
    GET → list all portfolios of the logged-in user
    POST → create a new portfolio
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user_id = request.user.id
        portfolios = Portfolio.objects().filter_by_user(user_id)

        # Convert ObjectId to string for JSON
        for p in portfolios:
            p["_id"] = str(p["_id"])

        return Response(portfolios, status=status.HTTP_200_OK)

    def post(self, request):
        user_id = request.user.id
        data = request.data

        portfolio_id = Portfolio.objects().create(user_id, data)

        return Response(
            {"message": "Portfolio created successfully", "id": portfolio_id},
            status=status.HTTP_201_CREATED,
        )


class PortfolioDetailView(APIView):
    """
    GET → retrieve portfolio by id
    PUT → update portfolio
    DELETE → delete portfolio
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, pk):
        portfolio = Portfolio.objects().get(pk)
        if not portfolio:
            return Response({"error": "Not found"}, status=status.HTTP_404_NOT_FOUND)

        portfolio["_id"] = str(portfolio["_id"])
        return Response(portfolio, status=status.HTTP_200_OK)

    def put(self, request, pk):
        data = request.data
        Portfolio.objects().update(pk, data)
        return Response({"message": "Portfolio updated"}, status=status.HTTP_200_OK)

    def delete(self, request, pk):
        Portfolio.objects().delete(pk)
        return Response({"message": "Portfolio deleted"}, status=status.HTTP_204_NO_CONTENT)
