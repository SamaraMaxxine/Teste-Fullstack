from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.conf import settings
from django.shortcuts import get_object_or_404
from django.contrib.auth import get_user_model
import logging

from .models import Company, Document, Signer
from .serializers import CompanySerializer, DocumentSerializer, SignerSerializer
from .services.zapsign_client import ZapSignClient
from .services.ai_service import Analyser

User = get_user_model()

logger = logging.getLogger(__name__)

class CompanyViewSet(viewsets.ModelViewSet):
    queryset = Company.objects.all()
    serializer_class = CompanySerializer
    permission_classes = [IsAuthenticated]

class DocumentViewSet(viewsets.ModelViewSet):
    queryset = Document.objects.all().select_related("company").prefetch_related("signers")
    serializer_class = DocumentSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        """Cria documento e integra com ZapSign"""
        try:
            doc = serializer.save(created_by=self.request.user.username)
            
            # Verificar se a empresa tem token da ZapSign
            company_token = doc.company.apiToken
            if not company_token:
                logger.warning(f"Empresa {doc.company.name} não possui token da ZapSign")
                return
            
            # Criar cliente ZapSign
            client = ZapSignClient(
                base_url=settings.ZAPSIGN_BASE_URL, 
                api_token=company_token
            )
            
            # Preparar dados dos signatários
            signers_data = []
            for signer in doc.signers.all():
                signers_data.append({
                    "name": signer.name,
                    "email": signer.email
                })
            
            # Obter base64_pdf enviado (write-only no serializer)
            base64_pdf = self.request.data.get("base64_pdf")

            # Preparar PDF: prioridade para base64_pdf, depois pdf_file, depois pdf_url
            zresp = None
            if base64_pdf:
                zresp = client.create_document(
                    name=doc.name,
                    base64_pdf=base64_pdf,
                    signers=signers_data
                )
            elif doc.pdf_file:
                try:
                    import base64
                    # Ler o arquivo do storage e converter para base64
                    with doc.pdf_file.open('rb') as f:
                        b64 = base64.b64encode(f.read()).decode('utf-8')
                    zresp = client.create_document(
                        name=doc.name,
                        base64_pdf=b64,
                        signers=signers_data
                    )
                except Exception as e:
                    logger.error(f"Falha ao converter pdf_file para base64: {e}")
            elif doc.pdf_url:
                zresp = client.create_document(
                    name=doc.name,
                    pdf_url=doc.pdf_url,
                    signers=signers_data
                )
                
            # Atualizar documento com dados da ZapSign (se houve integração)
            if zresp:
                try:
                    doc.openID = zresp.get("open_id")
                    doc.token = zresp.get("token")
                    doc.status = zresp.get("status", doc.status)
                    doc.externalID = zresp.get("id")
                    doc.save(update_fields=["openID", "token", "status", "externalID", "last_updated_at"])
                except Exception as e:
                    logger.error(f"Resposta ZapSign inesperada: {e} | payload={zresp}")
            else:
                logger.info(f"Documento '{doc.name}' criado sem integração ZapSign (faltou PDF em qualquer formato).")
            
            # Disparar análise de IA automaticamente
            self._trigger_ai_analysis(doc)
            
            logger.info(f"Documento {doc.name} criado com sucesso na ZapSign")
            
        except Exception as e:
            logger.error(f"Erro ao criar documento na ZapSign: {e}")
            # Não falhar a criação do documento local em caso de erro na ZapSign

    def _trigger_ai_analysis(self, document):
        """Dispara análise de IA do documento"""
        try:
            analyser = Analyser()
            analyser.run(document=document)
            logger.info(f"Análise de IA iniciada para documento {document.name}")
        except Exception as e:
            logger.error(f"Erro ao iniciar análise de IA: {e}")

    @action(detail=True, methods=["post"])
    def reanalisar(self, request, pk=None):
        """Reanalisa documento com IA"""
        doc = self.get_object()
        try:
            analyser = Analyser()
            result = analyser.run(document=doc)
            return Response(result, status=status.HTTP_200_OK)
        except Exception as e:
            logger.error(f"Erro na reanálise do documento {doc.name}: {e}")
            return Response(
                {"error": "Erro ao reanalisar documento"}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @action(detail=True, methods=["post"])
    def analyse(self, request, pk=None):
        """Inicia análise de IA do documento (endpoint para n8n)"""
        doc = self.get_object()
        try:
            analyser = Analyser()
            result = analyser.run(document=doc)
            
            # Resposta formatada para n8n
            response_data = {
                "success": True,
                "document_id": doc.id,
                "document_name": doc.name,
                "analysis": {
                    "summary": result.get("summary", ""),
                    "missing_topics": result.get("missing_topics", []),
                    "insights": result.get("insights", []),
                    "completed_at": doc.analysis_completed_at.isoformat() if doc.analysis_completed_at else None
                },
                "message": f"Análise de IA concluída para o documento '{doc.name}'"
            }
            
            logger.info(f"Análise de IA concluída via n8n para documento {doc.name}")
            return Response(response_data, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(f"Erro na análise do documento {doc.name} via n8n: {e}")
            return Response(
                {
                    "success": False,
                    "document_id": doc.id,
                    "document_name": doc.name,
                    "error": "Erro ao analisar documento",
                    "message": f"Falha na análise de IA do documento '{doc.name}'"
                }, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @action(detail=True, methods=["get"])
    def status(self, request, pk=None):
        """Obtém status atual do documento na ZapSign"""
        doc = self.get_object()

        if not doc.openID:
            return Response(
                {"error": "Documento não possui open_id da ZapSign"}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            company_token = doc.company.apiToken
            if not company_token:
                return Response(
                    {"error": "Empresa não possui token da ZapSign"}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            client = ZapSignClient(
                base_url=settings.ZAPSIGN_BASE_URL, 
                api_token=company_token
            )
            
            status_data = client.get_document_status(str(doc.openID))
            
            # Atualizar status local se necessário
            if status_data.get("status") != doc.status:
                doc.status = status_data.get("status", doc.status)
                doc.save(update_fields=["status"])
            
            return Response(status_data, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(f"Erro ao obter status do documento {doc.name}: {e}")
            return Response(
                {"error": "Erro ao obter status do documento"}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class SignerViewSet(viewsets.ModelViewSet):
    queryset = Signer.objects.all()
    serializer_class = SignerSerializer
    permission_classes = [IsAuthenticated]

    # Permitir PUT parcial para simplificar atualização no CRUD e nos testes
    def update(self, request, *args, **kwargs):
        kwargs["partial"] = True
        return super().update(request, *args, **kwargs)

class AnalysisView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request, pk):
        """Obtém análise de IA do documento"""
        doc = get_object_or_404(Document, pk=pk)
        
        return Response({
            "summary": doc.analysis_summary or "Análise não disponível",
            "missing_topics": doc.analysis_missing_topics or [],
            "insights": doc.analysis_insights or [],
            "completed_at": doc.analysis_completed_at,
            "has_analysis": bool(doc.analysis_summary)
        })

class RegisterView(APIView):
    permission_classes = [AllowAny]
    
    def post(self, request):
        """Registra um novo usuário"""
        try:
            username = request.data.get('username')
            password = request.data.get('password')
            email = request.data.get('email')
            
            if not username or not password:
                return Response(
                    {"error": "Username e password são obrigatórios"}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            if User.objects.filter(username=username).exists():
                return Response(
                    {"error": "Username já existe"}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            if email and User.objects.filter(email=email).exists():
                return Response(
                    {"error": "Email já existe"}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            user = User.objects.create_user(
                username=username,
                password=password,
                email=email or ''
            )
            return Response({
                "message": "Usuário criado com sucesso",
                "user_id": user.id,
                "username": user.username
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            logger.error(f"Erro ao registrar usuário: {e}")
            return Response(
                {"error": "Erro interno do servidor"}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class ReportsView(APIView):
    """Relatórios agregados para n8n/monitoramento"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        from django.db.models import Count
        from django.utils import timezone
        from datetime import timedelta

        now = timezone.now()
        last_7 = now - timedelta(days=7)

        docs = Document.objects.all()

        by_status = (
            docs.values("status").annotate(total=Count("id")).order_by("status")
        )

        by_company = (
            docs.values("company__id", "company__name")
            .annotate(total=Count("id"))
            .order_by("-total")[:10]
        )

        last_week = docs.filter(created_at__gte=last_7).count()
        analyzed = docs.filter(analysis_completed_at__isnull=False).count()

        payload = {
            "totals": {
                "documents": docs.count(),
                "signers": Signer.objects.count(),
                "companies": Company.objects.count(),
            },
            "documents_by_status": list(by_status),
            "documents_by_company": list(by_company),
            "documents_last_7_days": last_week,
            "documents_with_analysis": analyzed,
        }

        return Response(payload)

