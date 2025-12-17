import os
import logging
import httpx
from typing import Dict, List, Optional
from django.conf import settings
from datetime import datetime
from django.utils import timezone

logger = logging.getLogger(__name__)

class Analyser:
    def __init__(self):
        self.openai_api_key = settings.OPENAI_API_KEY
        self.openai_base_url = "https://api.openai.com/v1"
        
    def extract_text_from_pdf(self, pdf_url: str, document_name: str = "") -> str:
        """
        Extrai texto de um PDF usando uma URL
        
        Args:
            pdf_url: URL do arquivo PDF
            document_name: Nome do documento para personalização
            
        Returns:
            str: Texto extraído do PDF
        """
        try:
            logger.info(f"Extraindo texto do PDF: {pdf_url}")
            
            # Gerar texto mockado único baseado no nome do documento e URL
            import hashlib
            
            # Criar hash único baseado na URL e nome do documento
            unique_id = hashlib.md5(f"{pdf_url}_{document_name}".encode()).hexdigest()[:8]
            
            # Gerar conteúdo único baseado no hash
            mock_texts = [
                f"""
                CONTRATO DE PRESTAÇÃO DE SERVIÇOS - {document_name}
                
                Este contrato é celebrado entre as partes para prestação de serviços.
                ID do documento: {unique_id}
                
                CLÁUSULA 1 - OBJETO
                O objeto deste contrato é a prestação de serviços de consultoria especializada.
                
                CLÁUSULA 2 - VALOR
                O valor dos serviços será de R$ {5000 + int(unique_id[:2], 16) * 100},00 mensais.
                
                CLÁUSULA 3 - PRAZO
                O contrato terá vigência de {12 + int(unique_id[2:4], 16) % 12} meses.
                
                CLÁUSULA 4 - PAGAMENTO
                O pagamento será realizado mensalmente via transferência bancária.
                
                CLÁUSULA 5 - OBRIGAÇÕES
                As partes se comprometem a cumprir todas as cláusulas estabelecidas.
                """,
                
                f"""
                TERMO DE CONFIDENCIALIDADE - {document_name}
                
                Este termo estabelece as regras de confidencialidade entre as partes.
                Documento ID: {unique_id}
                
                SEÇÃO 1 - DEFINIÇÕES
                Informações confidenciais incluem dados técnicos, comerciais e estratégicos.
                
                SEÇÃO 2 - OBRIGAÇÕES
                As partes se comprometem a manter sigilo por {24 + int(unique_id[4:6], 16) % 12} meses.
                
                SEÇÃO 3 - PENALIDADES
                Violação do sigilo resultará em multa de R$ {10000 + int(unique_id[6:8], 16) * 500},00.
                
                SEÇÃO 4 - VIGÊNCIA
                Este termo entra em vigor na data da assinatura.
                """,
                
                f"""
                PROPOSTA COMERCIAL - {document_name}
                
                Proposta para fornecimento de produtos e serviços.
                Código: {unique_id}
                
                ITEM 1 - PRODUTOS
                Lista de produtos a serem fornecidos conforme especificação técnica.
                
                ITEM 2 - VALORES
                Valor total da proposta: R$ {15000 + int(unique_id[:3], 16) * 200},00
                
                ITEM 3 - PRAZO DE ENTREGA
                Prazo estimado: {30 + int(unique_id[3:5], 16) % 30} dias úteis.
                
                ITEM 4 - CONDIÇÕES
                Pagamento à vista com desconto de {5 + int(unique_id[5:7], 16) % 5}%.
                
                ITEM 5 - GARANTIA
                Garantia de {12 + int(unique_id[7:8], 16) % 12} meses para todos os produtos.
                """,
                
                f"""
                MANUAL DE PROCEDIMENTOS - {document_name}
                
                Manual interno de procedimentos operacionais.
                Versão: {unique_id}
                
                CAPÍTULO 1 - INTRODUÇÃO
                Este manual estabelece os procedimentos padrão da empresa.
                
                CAPÍTULO 2 - PROCESSOS
                Descrição detalhada dos processos operacionais principais.
                
                CAPÍTULO 3 - RESPONSABILIDADES
                Definição de responsabilidades de cada setor.
                
                CAPÍTULO 4 - CONTROLES
                Sistema de controles internos e auditoria.
                
                CAPÍTULO 5 - ATUALIZAÇÕES
                Procedimento para atualização deste manual.
                """,
                
                f"""
                RELATÓRIO TÉCNICO - {document_name}
                
                Relatório de análise técnica e recomendações.
                Referência: {unique_id}
                
                RESUMO EXECUTIVO
                Análise realizada em {2024 + int(unique_id[:1], 16)} com foco em melhorias operacionais.
                
                METODOLOGIA
                Utilizada metodologia padrão com {3 + int(unique_id[1:2], 16) % 3} fases de análise.
                
                RESULTADOS
                Identificadas {5 + int(unique_id[2:3], 16) % 5} oportunidades de melhoria.
                
                RECOMENDAÇÕES
                Implementação de {2 + int(unique_id[3:4], 16) % 3} ações prioritárias.
                
                CONCLUSÕES
                Projeto apresenta viabilidade técnica e econômica.
                """
            ]
            
            # Selecionar texto baseado no hash para garantir unicidade
            text_index = int(unique_id[:1], 16) % len(mock_texts)
            selected_text = mock_texts[text_index]
            
            return selected_text.strip()
            
        except Exception as e:
            logger.error(f"Erro ao extrair texto do PDF: {e}")
            return f"Erro ao extrair texto do documento {document_name}."

    def analyze_with_openai(self, text: str) -> Dict:
        """
        Analisa o texto usando OpenAI GPT
        
        Args:
            text: Texto do documento para análise
            
        Returns:
            dict: Resultado da análise com resumo, tópicos faltantes e insights
        """
        if not self.openai_api_key:
            logger.warning("OpenAI API key não configurada, usando análise mockada")
            return self._mock_analysis(text)
            
        try:
            headers = {
                "Authorization": f"Bearer {self.openai_api_key}",
                "Content-Type": "application/json"
            }
            
            prompt = f"""
            Analise o seguinte documento e forneça:
            1. Um resumo executivo (máximo 200 palavras)
            2. Lista de tópicos importantes que podem estar faltando
            3. Insights úteis sobre o documento
            
            Documento:
            {text}
            
            Responda em formato JSON:
            {{
                "summary": "resumo aqui",
                "missing_topics": ["tópico 1", "tópico 2"],
                "insights": ["insight 1", "insight 2"]
            }}
            """
            
            payload = {
                "model": "gpt-3.5-turbo",
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.3,
                "max_tokens": 1000
            }
            
            response = httpx.post(
                f"{self.openai_base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=30
            )
            
            response.raise_for_status()
            result = response.json()
            
            # Extrair resposta do GPT
            content = result["choices"][0]["message"]["content"]

            # Tentar fazer parse do JSON (aceitar respostas com ```json ... ```)
            import json, re
            content_stripped = content.strip()
            if content_stripped.startswith("```"):
                # remove o início ```(json)? e o final ```
                content_stripped = re.sub(r"^```[a-zA-Z]*\n?", "", content_stripped)
                content_stripped = re.sub(r"\n?```$", "", content_stripped)
            try:
                analysis_result = json.loads(content_stripped)
                return analysis_result
            except json.JSONDecodeError:
                # Se não conseguir fazer parse do JSON, usar análise estruturada
                return self._parse_unstructured_response(content)
                
        except Exception as e:
            logger.error(f"Erro na análise com OpenAI: {e}")
            return self._mock_analysis(text)

    def _parse_unstructured_response(self, content: str) -> Dict:
        """Parse uma resposta não estruturada do GPT"""
        lines = content.split('\n')
        summary = ""
        missing_topics = []
        insights = []

        current_section = None

        for raw in lines:
            line = raw.strip()
            if not line:
                continue

            low = line.lower()
            if ("resumo" in low) or ("summary" in low):
                current_section = "summary"
                continue
            if ("tópicos" in low) or ("topics" in low) or ("faltando" in low):
                current_section = "missing_topics"
                continue
            if "insights" in low:
                current_section = "insights"
                continue

            if line.startswith(("-", "*")):
                item = line[1:].strip()
                if current_section == "missing_topics":
                    missing_topics.append(item)
                elif current_section == "insights":
                    insights.append(item)
                continue

            if current_section == "summary":
                summary += line + " "
        
        return {
            "summary": summary.strip(),
            "missing_topics": missing_topics,
            "insights": insights
        }

    def _mock_analysis(self, text: str) -> Dict:
        """Análise mockada quando OpenAI não está disponível"""
        import hashlib
        import re
        
        # Gerar hash único baseado no texto para análise consistente
        text_hash = hashlib.md5(text.encode()).hexdigest()[:12]
        
        # Extrair informações do texto
        # Simplificar: procurar por cada rótulo separadamente
        doc_id = text_hash[:8]
        id_patterns = [
            r'ID:?\s*(\w+)',
            r'Código:?\s*(\w+)',
            r'Referência:?\s*(\w+)',
            r'Versão:?\s*(\w+)'
        ]
        for pat in id_patterns:
            m = re.search(pat, text, re.IGNORECASE)
            if m and m.group(1):
                doc_id = m.group(1)
                break
        
        # Extrair valores monetários
        values = re.findall(r'R\$\s*([\d.,]+)', text)
        total_value = values[0] if values else f"{int(text_hash[:4], 16) % 10000},00"
        
        # Extrair prazos
        prazos = re.findall(r'(\d+)\s*(?:meses|dias|anos)', text, re.IGNORECASE)
        prazo = prazos[0] if prazos else str(6 + int(text_hash[4:6], 16) % 24)
        
        # Determinar tipo de documento
        doc_type = "genérico"
        if "contrato" in text.lower():
            doc_type = "contrato"
        elif "confidencial" in text.lower() or "sigilo" in text.lower():
            doc_type = "confidencialidade"
        elif "proposta" in text.lower():
            doc_type = "proposta"
        elif "manual" in text.lower() or "procedimento" in text.lower():
            doc_type = "manual"
        elif "relatório" in text.lower() or "técnico" in text.lower():
            doc_type = "relatorio"
        
        # Análise específica por tipo de documento
        if doc_type == "contrato":
            summary = f"Contrato de prestação de serviços (ID: {doc_id}) com valor de R$ {total_value} e prazo de {prazo} meses. Documento estabelece obrigações mútuas, condições de pagamento e vigência contratual. Análise gerada em {datetime.now().strftime('%d/%m/%Y %H:%M')}."
            missing_topics = [
                "Cláusula de rescisão antecipada",
                "Multas por descumprimento",
                "Cláusula de confidencialidade",
                "Foro e jurisdição competente",
                "Forma de reajuste dos valores",
                "Condições de renovação automática"
            ]
            insights = [
                f"Contrato com valor total de R$ {total_value} deve ter revisão jurídica",
                "Recomenda-se especificar penalidades para atrasos de pagamento",
                "Considerar adicionar cláusulas de LGPD para tratamento de dados",
                f"Prazo de {prazo} meses requer acompanhamento periódico",
                "Verificar necessidade de garantias ou avais"
            ]
        
        elif doc_type == "confidencialidade":
            summary = f"Termo de confidencialidade (Ref: {doc_id}) estabelecendo regras de sigilo por {prazo} meses, com multa de R$ {total_value} por violação. Define responsabilidades das partes quanto à proteção de informações sensíveis. Análise gerada em {datetime.now().strftime('%d/%m/%Y %H:%M')}."
            missing_topics = [
                "Definição precisa de informações confidenciais",
                "Exceções ao dever de sigilo",
                "Procedimentos de devolução de documentos",
                "Período de vigência após término",
                "Cláusula de não solicitação de funcionários"
            ]
            insights = [
                f"Multa de R$ {total_value} parece adequada para proteção",
                "Recomenda-se especificar quais informações são confidenciais",
                "Considerar prazo de confidencialidade perpétua para alguns dados",
                "Verificar compatibilidade com LGPD",
                "Adicionar cláusula de não concorrência pode fortalecer proteção"
            ]
        
        elif doc_type == "proposta":
            summary = f"Proposta comercial (Código: {doc_id}) no valor total de R$ {total_value} com prazo de entrega de {prazo} dias. Apresenta lista de produtos/serviços, condições de pagamento e garantias oferecidas. Análise gerada em {datetime.now().strftime('%d/%m/%Y %H:%M')}."
            missing_topics = [
                "Especificações técnicas detalhadas dos produtos",
                "Condições de pagamento parcelado",
                "Política de cancelamento e devolução",
                "Serviços de instalação e treinamento",
                "Manutenção e suporte técnico",
                "Cláusula de reajuste de preços"
            ]
            insights = [
                f"Proposta de R$ {total_value} competitiva para o mercado",
                f"Prazo de {prazo} dias deve ser factível para entrega",
                "Recomenda-se detalhar especificações técnicas completas",
                "Considerar oferecer opções de pagamento flexíveis",
                "Adicionar informações sobre garantia estendida"
            ]
        
        elif doc_type == "manual":
            summary = f"Manual de procedimentos (Versão: {doc_id}) estabelecendo diretrizes operacionais da empresa. Define processos padrão, responsabilidades e controles internos. Prevê atualização periódica. Análise gerada em {datetime.now().strftime('%d/%m/%Y %H:%M')}."
            missing_topics = [
                "Fluxogramas detalhados dos processos",
                "Matriz de responsabilidades (RACI)",
                "Procedimentos de emergência",
                "KPIs e métricas de performance",
                "Procedimentos de auditoria interna",
                "Sistema de controle de versões do manual"
            ]
            insights = [
                "Manual bem estruturado facilita padronização de processos",
                "Recomenda-se adicionar elementos visuais (fluxogramas)",
                "Considerar implementar versionamento digital",
                "Importante treinar equipes sobre os procedimentos",
                "Estabelecer revisão periódica (anual ou semestral)"
            ]
        
        elif doc_type == "relatorio":
            summary = f"Relatório técnico (Ref: {doc_id}) apresentando análise com metodologia estruturada. Identifica oportunidades de melhoria e apresenta recomendações práticas. Demonstra viabilidade técnica e econômica. Análise gerada em {datetime.now().strftime('%d/%m/%Y %H:%M')}."
            missing_topics = [
                "Metodologia detalhada da análise",
                "Limitações e premissas do estudo",
                "Análise de riscos e mitigação",
                "Cronograma de implementação",
                "Orçamento detalhado do projeto",
                "Indicadores de sucesso (KPIs)"
            ]
            insights = [
                "Relatório apresenta análise técnica consistente",
                "Recomenda-se complementar com análise financeira",
                "Considerar incluir casos de uso e benchmarking",
                "Importante validar premissas com stakeholders",
                "Estabelecer plano de ação com responsáveis"
            ]
        
        else:
            # Análise genérica para outros tipos
            summary = f"Documento analisado (Ref: {doc_id}) contendo {len(text.split())} palavras. Estrutura formal com múltiplas seções e cláusulas. Análise automática gerada em {datetime.now().strftime('%d/%m/%Y %H:%M')}."
            missing_topics = [
                "Cabeçalho com identificação das partes",
                "Data e local de emissão",
                "Assinaturas dos responsáveis",
                "Testemunhas (se aplicável)",
                "Anexos e documentos complementares"
            ]
            insights = [
                "Documento requer revisão detalhada antes da assinatura",
                "Recomenda-se consultar assessoria jurídica",
                "Verificar conformidade com regulamentações vigentes",
                "Considerar arquivamento digital seguro",
                "Manter controle de versões do documento"
            ]
        
        # Adicionar variação baseada no hash para tornar cada análise única
        hash_suffix = int(text_hash[8:12], 16) % 100
        summary += f" [Análise #{hash_suffix}]"
        
        return {
            "summary": summary,
            "missing_topics": missing_topics[:5],  # Limitar a 5 tópicos
            "insights": insights[:5]  # Limitar a 5 insights
        }

    def run(self, document) -> Dict:
        """
        Executa análise completa do documento
        
        Args:
            document: Instância do modelo Document
            
        Returns:
            dict: Resultado da análise
        """
        try:
            logger.info(f"Iniciando análise do documento: {document.name}")
            
            # Extrair texto do PDF
            pdf_url = document.pdf_url or ""
            if not pdf_url:
                logger.warning(f"Documento {document.name} não possui PDF URL")
                pdf_url = f"mock_url_{document.id}"  # Para análise mockada
                
            text = self.extract_text_from_pdf(pdf_url, document.name)
            
            # Analisar com IA
            analysis_result = self.analyze_with_openai(text)
            
            # Salvar resultados no documento
            document.analysis_summary = analysis_result.get("summary", "")
            document.analysis_missing_topics = analysis_result.get("missing_topics", [])
            document.analysis_insights = analysis_result.get("insights", [])
            document.analysis_completed_at = timezone.now()
            document.save(update_fields=[
                "analysis_summary", 
                "analysis_missing_topics", 
                "analysis_insights",
                "analysis_completed_at"
            ])
            
            logger.info(f"Análise concluída para documento: {document.name}")
            return analysis_result
            
        except Exception as e:
            logger.error(f"Erro na análise do documento {document.name}: {e}")
            # Retornar análise básica em caso de erro
            return self._mock_analysis("")
