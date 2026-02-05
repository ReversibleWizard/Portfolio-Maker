from rest_framework import serializers

class AgentTaskSerializer(serializers.Serializer):
    id = serializers.CharField(read_only=True)
    agent_type = serializers.CharField()
    input_data = serializers.DictField()
    status = serializers.CharField(read_only=True)
    output_data = serializers.DictField(required=False)
