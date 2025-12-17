from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class Company(models.Model):
    """
    Tabela: Empresa
    Adaptada do schema MySQL para PostgreSQL
    """
    name = models.CharField(max_length=255, verbose_name="Nome")
    apiToken = models.CharField(max_length=255, blank=True, null=True, verbose_name="API Token")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Criado em")
    last_updated_at = models.DateTimeField(auto_now=True, verbose_name="Última atualização")

    class Meta:
        verbose_name = "Empresa"
        verbose_name_plural = "Empresas"
        db_table = "signatures_empresa"

    def __str__(self):
        return self.name

class Document(models.Model):
    """
    Tabela: Documento
    Adaptada do schema MySQL para PostgreSQL
    """
    openID = models.CharField(max_length=255, blank=True, null=True, verbose_name="Open ID")
    token = models.CharField(max_length=255, default="", verbose_name="Token")
    name = models.CharField(max_length=255, verbose_name="Nome")
    status = models.CharField(max_length=100, default="created", verbose_name="Status")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Criado em")
    last_updated_at = models.DateTimeField(auto_now=True, verbose_name="Última atualização")
    created_by = models.CharField(max_length=255, blank=True, null=True, verbose_name="Criado por")
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name="documents", verbose_name="Empresa")
    externalID = models.CharField(max_length=255, blank=True, null=True, verbose_name="External ID")
    
    # Campos adicionais para funcionalidade do sistema
    pdf_url = models.URLField(blank=True, null=True, verbose_name="URL do PDF")
    pdf_file = models.FileField(upload_to='documents/', blank=True, null=True, verbose_name="Arquivo PDF")

    # IA results (campos adicionais para análise)
    analysis_summary = models.TextField(blank=True, null=True, verbose_name="Resumo da Análise")
    analysis_missing_topics = models.JSONField(blank=True, null=True, verbose_name="Tópicos Faltantes")
    analysis_insights = models.JSONField(blank=True, null=True, verbose_name="Insights")
    analysis_completed_at = models.DateTimeField(blank=True, null=True, verbose_name="Análise Concluída em")

    class Meta:
        verbose_name = "Documento"
        verbose_name_plural = "Documentos"
        db_table = "signatures_documento"

    def __str__(self):
        return f"{self.name} ({self.company})"

class Signer(models.Model):
    """
    Tabela: Signatario
    Adaptada do schema MySQL para PostgreSQL
    """
    token = models.CharField(max_length=255, default="", verbose_name="Token")
    status = models.CharField(max_length=100, default="pending", verbose_name="Status")
    name = models.CharField(max_length=255, verbose_name="Nome")
    email = models.EmailField(verbose_name="Email")
    externalID = models.CharField(max_length=255, blank=True, null=True, verbose_name="External ID")
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name="signers", verbose_name="Documento")

    class Meta:
        verbose_name = "Signatário"
        verbose_name_plural = "Signatários"
        db_table = "signatures_signatario"

    def __str__(self):
        return f"{self.name} <{self.email}>"
