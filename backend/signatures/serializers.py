from rest_framework import serializers
from .models import Company, Document, Signer

class CompanySerializer(serializers.ModelSerializer):
    # Mapear campo do modelo (apiToken) para a API externa (api_token)
    api_token = serializers.CharField(
        source="apiToken", allow_blank=True, allow_null=True, required=False
    )

    class Meta:
        model = Company
        fields = ("id", "name", "api_token", "created_at", "last_updated_at")

class SignerSerializer(serializers.ModelSerializer):
    # Expor snake_case mantendo nomes no banco
    external_id = serializers.CharField(source="externalID", required=False, allow_null=True, allow_blank=True)

    class Meta:
        model = Signer
        fields = ("id", "name", "email", "status", "token", "document", "external_id")
        read_only_fields = ("token", "status")
        extra_kwargs = {
            # Permitir criação aninhada sem exigir o campo document (será setado no create do Document)
            "document": {"required": False, "allow_null": True},
        }

class DocumentSerializer(serializers.ModelSerializer):
    signers = SignerSerializer(many=True, required=False)

    # Campos calculados/IA apenas leitura
    analysis_summary = serializers.CharField(read_only=True)
    analysis_missing_topics = serializers.JSONField(read_only=True)
    analysis_insights = serializers.JSONField(read_only=True)
    analysis_completed_at = serializers.DateTimeField(read_only=True)

    # Expor snake_case para o contrato da API
    open_id = serializers.CharField(source="openID", read_only=True)
    external_id = serializers.CharField(source="externalID", read_only=True)
    # Upload alternativo para ZapSign (não persistido em banco)
    base64_pdf = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = Document
        fields = (
            "id",
            "name",
            "status",
            "created_at",
            "last_updated_at",
            "created_by",
            "company",
            "token",
            "open_id",
            "external_id",
            "pdf_url",
            "pdf_file",
            "base64_pdf",
            "signers",
            "analysis_summary",
            "analysis_missing_topics",
            "analysis_insights",
            "analysis_completed_at",
        )
        read_only_fields = (
            "token",
            "open_id",
            "external_id",
            "status",
            "created_by",
            "created_at",
            "last_updated_at",
            "analysis_summary",
            "analysis_missing_topics",
            "analysis_insights",
            "analysis_completed_at",
        )

    def validate_company(self, value):
        """Validar se a empresa existe"""
        if not Company.objects.filter(id=value.id).exists():
            raise serializers.ValidationError("Empresa não encontrada")
        return value

    def validate_signers(self, value):
        """Validar signatários"""
        if not value:
            raise serializers.ValidationError("Pelo menos um signatário é obrigatório")
        
        for signer in value:
            if not signer.get('name') or not signer.get('email'):
                raise serializers.ValidationError("Todos os signatários devem ter nome e email válidos")
            
            # Validar formato do email
            import re
            email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
            if not re.match(email_pattern, signer.get('email', '')):
                raise serializers.ValidationError(f"Email inválido: {signer.get('email')}")
        
        return value

    def validate(self, data):
        """Validação geral"""
        # Verificar se pelo menos pdf_url, pdf_file ou base64_pdf foi fornecido
        has_url = bool(data.get('pdf_url'))
        has_file = bool(data.get('pdf_file'))
        has_b64 = bool(self.initial_data.get('base64_pdf'))  # write-only, pode não estar em validated_data
        if not (has_url or has_file or has_b64):
            raise serializers.ValidationError("É obrigatório informar pdf_url, pdf_file ou base64_pdf")
        
        return data

    def create(self, validated_data):
        signers = validated_data.pop("signers", [])
        document = super().create(validated_data)
        for signer in signers:
            Signer.objects.create(document=document, **signer)
        return document
