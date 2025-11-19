from rest_framework import generics, permissions, status
from rest_framework.response import Response
from .models import Campaign
from .serializers import CampaignSerializer
from rest_framework.parsers import MultiPartParser, FormParser
from django.shortcuts import get_object_or_404

class CampaignListCreateView(generics.GenericAPIView):
    queryset = Campaign.objects.all().order_by("-created_at")
    serializer_class = CampaignSerializer
    parser_classes = [MultiPartParser, FormParser]

    def get_permissions(self):
        if self.request.method in ["POST", "PUT", "PATCH", "DELETE"]:
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]

    # ---------- LIST (GET) ----------
    def get(self, request, *args, **kwargs):
        campaigns = self.get_queryset()
        serializer = self.get_serializer(campaigns, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    # ---------- CREATE (POST) ----------
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(created_by=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

class CampaignDetailView(generics.GenericAPIView):
    queryset = Campaign.objects.all()
    serializer_class = CampaignSerializer
    parser_classes = [MultiPartParser, FormParser]
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_object(self, pk):
        return get_object_or_404(Campaign, pk=pk)

    # ---------- RETRIEVE ----------
    def get(self, request, pk, *args, **kwargs):
        campaign = self.get_object(pk)
        serializer = self.get_serializer(campaign)
        return Response(serializer.data, status=status.HTTP_200_OK)

    # ---------- UPDATE ----------
    def put(self, request, pk, *args, **kwargs):
        campaign = self.get_object(pk)
        if campaign.created_by != request.user:
            return Response({"error": "You cannot update this campaign."}, status=status.HTTP_403_FORBIDDEN)

        serializer = self.get_serializer(campaign, data=request.data, partial=False)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)

    def patch(self, request, pk, *args, **kwargs):
        campaign = self.get_object(pk)
        if campaign.created_by != request.user:
            return Response({"error": "You cannot update this campaign."}, status=status.HTTP_403_FORBIDDEN)

        serializer = self.get_serializer(campaign, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)

    # ---------- DELETE ----------
    def delete(self, request, pk, *args, **kwargs):
        campaign = self.get_object(pk)
        if campaign.created_by != request.user:
            return Response({"error": "You cannot delete this campaign."}, status=status.HTTP_403_FORBIDDEN)
        campaign.delete()
        return Response({"detail": "Campaign deleted successfully."}, status=status.HTTP_204_NO_CONTENT)
