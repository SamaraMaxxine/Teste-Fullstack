# 🔧 Solução para Erro HTTP 400 ao Criar Documento

## 🚨 Problema Identificado

Você está enfrentando um erro **HTTP 400 (Bad Request)** ao tentar criar um documento via API:

```
HttpErrorResponse {headers: HttpHeaders, status: 400, statusText: 'Bad Request', url: 'http://localhost:8000/api/documents/', ok: false, …}
```

## 🔍 Possíveis Causas

### 1. **Campos Obrigatórios Faltando**
O modelo `Document` requer:
- ✅ `name` (obrigatório)
- ✅ `company` (obrigatório - ForeignKey)
- ⚠️ `pdf_url` (opcional, mas pode ser necessário)

### 2. **Empresa Não Existe**
O campo `company` deve referenciar uma empresa válida no banco.

### 3. **Validação de Signatários**
Os signatários devem ter:
- ✅ `name` (obrigatório)
- ✅ `email` (obrigatório e válido)

### 4. **Autenticação**
O token JWT pode estar expirado ou inválido.

## ✅ Soluções

### **Solução 1: Verificar Empresa Existe**

```typescript
// No frontend, antes de criar documento
this.companiesSvc.list().subscribe({
  next: (companies) => {
    if (companies.length === 0) {
      this.snackBar.open('Nenhuma empresa encontrada. Crie uma empresa primeiro.', 'Fechar');
      return;
    }
    // Continuar com criação do documento
  }
});
```

### **Solução 2: Melhorar Validação no Frontend**

```typescript
// Adicionar validação mais robusta
onSubmit() {
  if (this.documentForm.valid) {
    const formData = this.documentForm.value;
    
    // Verificar se empresa foi selecionada
    if (!formData.company) {
      this.snackBar.open('Selecione uma empresa', 'Fechar');
      return;
    }
    
    // Verificar se há pelo menos um signatário
    if (!formData.signers || formData.signers.length === 0) {
      this.snackBar.open('Adicione pelo menos um signatário', 'Fechar');
      return;
    }
    
    // Verificar se todos os signatários têm nome e email
    const invalidSigners = formData.signers.filter(s => !s.name || !s.email);
    if (invalidSigners.length > 0) {
      this.snackBar.open('Todos os signatários devem ter nome e email', 'Fechar');
      return;
    }
    
    const payload: DocumentPayload = {
      name: formData.name.trim(),
      company: parseInt(formData.company),
      pdf_url: formData.pdf_url?.trim() || null,
      signers: formData.signers
    };
    
    this.docsSvc.create(payload).subscribe({
      next: (response) => {
        this.snackBar.open('Documento criado com sucesso!', 'Fechar');
        this.router.navigate(['/documents']);
      },
      error: (error) => {
        console.error('Erro detalhado:', error);
        
        // Mostrar erro específico
        if (error.error && error.error.detail) {
          this.snackBar.open(`Erro: ${error.error.detail}`, 'Fechar');
        } else if (error.error && error.error.non_field_errors) {
          this.snackBar.open(`Erro: ${error.error.non_field_errors[0]}`, 'Fechar');
        } else {
          this.snackBar.open('Erro ao criar documento. Verifique os dados.', 'Fechar');
        }
      }
    });
  }
}
```

### **Solução 3: Melhorar Tratamento de Erro no Backend**

Vou adicionar melhor tratamento de erro no serializer:

```python
# backend/signatures/serializers.py
class DocumentSerializer(serializers.ModelSerializer):
    signers = SignerSerializer(many=True, required=False)
    
    class Meta:
        model = Document
        fields = "__all__"
        read_only_fields = (
            "open_id", "token", "status", "external_id", 
            "analysis_summary", "analysis_missing_topics", 
            "analysis_insights", "analysis_completed_at"
        )

    def validate(self, data):
        # Validar se empresa existe
        company = data.get('company')
        if company and not Company.objects.filter(id=company.id).exists():
            raise serializers.ValidationError("Empresa não encontrada")
        
        # Validar signatários
        signers = data.get('signers', [])
        for signer in signers:
            if not signer.get('name') or not signer.get('email'):
                raise serializers.ValidationError("Todos os signatários devem ter nome e email")
        
        return data

    def create(self, validated_data):
        signers = validated_data.pop("signers", [])
        document = super().create(validated_data)
        for signer in signers:
            Signer.objects.create(document=document, **signer)
        return document
```

### **Solução 4: Verificar Autenticação**

```typescript
// No serviço de autenticação
isTokenValid(): boolean {
  const token = this.getToken();
  if (!token) return false;
  
  try {
    const payload = JSON.parse(atob(token.split('.')[1]));
    const now = Date.now() / 1000;
    return payload.exp > now;
  } catch {
    return false;
  }
}

// Antes de fazer requisições
if (!this.authService.isTokenValid()) {
  this.authService.logout();
  this.router.navigate(['/login']);
  return;
}
```

## 🧪 Como Testar

### **1. Via Browser DevTools**

1. Abra o DevTools (F12)
2. Vá para a aba **Network**
3. Tente criar um documento
4. Clique na requisição que falhou
5. Veja os detalhes do erro na aba **Response**

### **2. Via cURL**

```bash
# 1. Fazer login
curl -X POST http://localhost:8000/api/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}'

# 2. Criar documento (substitua TOKEN pelo token retornado)
curl -X POST http://localhost:8000/api/documents/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer TOKEN" \
  -d '{
    "name": "Teste",
    "company": 1,
    "pdf_url": "https://example.com/test.pdf",
    "signers": [
      {"name": "João", "email": "joao@teste.com"}
    ]
  }'
```

### **3. Verificar Logs do Backend**

```bash
# Ver logs em tempo real
docker compose -f ops/docker-compose.yml logs -f backend
```

## 🔧 Implementação Rápida

Vou implementar as correções necessárias:

### **1. Melhorar Serializer do Backend**

```python
# Adicionar ao DocumentSerializer
def validate_company(self, value):
    if not Company.objects.filter(id=value.id).exists():
        raise serializers.ValidationError("Empresa não encontrada")
    return value

def validate_signers(self, value):
    for signer in value:
        if not signer.get('name') or not signer.get('email'):
            raise serializers.ValidationError("Signatários devem ter nome e email válidos")
    return value
```

### **2. Melhorar Tratamento de Erro no Frontend**

```typescript
// Adicionar ao DocumentsService
create(payload: DocumentPayload): Observable<any> {
  return this.api.post('/documents/', payload).pipe(
    catchError(error => {
      console.error('Erro detalhado:', error);
      throw error;
    })
  );
}
```

## 📋 Checklist de Verificação

- [ ] ✅ Empresa existe no banco de dados
- [ ] ✅ Token JWT é válido
- [ ] ✅ Todos os campos obrigatórios estão preenchidos
- [ ] ✅ Signatários têm nome e email válidos
- [ ] ✅ URL do PDF é válida (se fornecida)
- [ ] ✅ Backend está rodando na porta 8000
- [ ] ✅ Banco de dados está conectado

## 🆘 Se o Problema Persistir

1. **Verificar logs detalhados:**
   ```bash
   docker compose -f ops/docker-compose.yml logs backend
   ```

2. **Testar endpoint diretamente:**
   ```bash
   curl -X GET http://localhost:8000/api/companies/ \
     -H "Authorization: Bearer SEU_TOKEN"
   ```

3. **Verificar se migrações foram aplicadas:**
   ```bash
   docker compose -f ops/docker-compose.yml exec backend python manage.py migrate
   ```

4. **Criar empresa padrão:**
   ```bash
   docker compose -f ops/docker-compose.yml exec backend python manage.py setup_company
   ```

---

**Status**: 🔧 **SOLUÇÕES IDENTIFICADAS - IMPLEMENTE AS CORREÇÕES ACIMA**


