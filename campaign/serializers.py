from rest_framework import serializers
from .models import Campaign
from cloudinary.utils import cloudinary_url

class CampaignSerializer(serializers.ModelSerializer):
    # Keep image as normal field
    image = serializers.ImageField(required=False, allow_null=True)

    class Meta:
        model = Campaign
        fields = ['id', 'title', 'description', 'goal_amount', 'start_date', 'end_date', 'image', 'created_by']
        read_only_fields = ['created_by']

    def to_representation(self, instance):
        """Return full Cloudinary URL in the API response"""
        ret = super().to_representation(instance)
        if instance.image:
            url, options = cloudinary_url(instance.image.public_id)
            ret['image'] = url
        return ret

    def validate(self, attrs):
        from datetime import date
        start_date = attrs.get('start_date')
        end_date = attrs.get('end_date')
        goal_amount = attrs.get('goal_amount')

        if start_date and start_date < date.today():
            raise serializers.ValidationError("Start date cannot be in the past.")
        if end_date and start_date and end_date < start_date:
            raise serializers.ValidationError("End date cannot be before start date.")
        if goal_amount and goal_amount <= 0:
            raise serializers.ValidationError("Goal amount must be greater than zero.")

        return attrs
